from pathlib import Path

from pyvault.repository.manifest import Manifest, ManifestError
from pyvault.repository.scanner import RepositoryScanner
from pyvault.repository.integrity import (
    calculate_sha256,
    verify_sha256,
)


class RepositoryError(Exception):
    """Raised when repository operations fail."""


class RepositoryManager:
    """Manage a local PyVault wheel repository."""

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path).resolve()
        self.wheels_path = self.repository_path / "wheels"
        self.manifest_path = self.repository_path / "manifest.json"

        self.repository_path.mkdir(parents=True, exist_ok=True)
        self.wheels_path.mkdir(parents=True, exist_ok=True)

        self.manifest = Manifest(str(self.manifest_path))

        # Create a manifest if it does not exist or is empty.
        if not self.manifest_path.exists() or self.manifest_path.stat().st_size == 0:
            self.manifest.create()
        else:
            self.manifest.load()

    def scan(self) -> list[dict]:
        """Discover valid wheel files in the wheels directory."""
        scanner = RepositoryScanner(str(self.wheels_path))
        return scanner.scan()

    def register_wheels(self) -> int:
        """Scan wheels, calculate hashes, and register them in the manifest."""
        discovered = self.scan()
        registered_count = 0

        for wheel in discovered:
            wheel_path = Path(wheel["path"]).resolve()

            try:
                relative_path = wheel_path.relative_to(
                    self.repository_path
                ).as_posix()
            except ValueError as error:
                raise RepositoryError(
                    f"Wheel is outside repository: {wheel_path}"
                ) from error

            sha256 = calculate_sha256(str(wheel_path))

            package = {
                "name": wheel["name"],
                "version": wheel["version"],
                "filename": wheel["filename"],
                "path": relative_path,
                "sha256": sha256,
                "build": list(wheel["build"]) if wheel["build"] else None,
                "tags": wheel["tags"],
            }

            existing = next(
                (
                    item
                    for item in self.manifest.list_packages()
                    if item["filename"] == wheel["filename"]
                ),
                None,
            )

            if existing:
                if existing["sha256"] == sha256 and existing.get("path") == relative_path:
                    continue

                # Refresh stale metadata if the wheel changed.
                self.manifest.remove_package(wheel["filename"])

            self.manifest.add_package(package)
            registered_count += 1

        return registered_count

    def list_packages(self) -> list[dict]:
        """Return all packages registered in the manifest."""
        return self.manifest.list_packages()

    def search_packages(
        self,
        name: str = "",
        version: str = None,
    ) -> list[dict]:
        """Search packages by name and optionally by version."""
        results = self.list_packages()

        if name:
            results = [
                package
                for package in results
                if name.lower() in package["name"].lower()
            ]

        if version:
            results = [
                package
                for package in results
                if package["version"] == version
            ]

        return results

    def verify_package(self, filename: str) -> bool:
        """Verify one registered wheel against its manifest SHA256."""
        package = next(
            (
                item
                for item in self.list_packages()
                if item["filename"] == filename
            ),
            None,
        )

        if package is None:
            raise RepositoryError(
                f"Package not found in manifest: {filename}"
            )

        wheel_path = (self.repository_path / package["path"]).resolve()

        try:
            wheel_path.relative_to(self.repository_path)
        except ValueError as error:
            raise RepositoryError(
                f"Invalid package path: {package['path']}"
            ) from error

        if not wheel_path.is_file():
            return False

        return verify_sha256(
            str(wheel_path),
            package["sha256"],
        )

    def verify_all(self) -> dict:
        """Verify all registered wheel files."""
        results = {}

        for package in self.list_packages():
            filename = package["filename"]
            results[filename] = self.verify_package(filename)

        return results

    def remove_package(self, filename: str) -> bool:
        """Remove package metadata from the manifest.

        This does not delete the actual wheel file.
        """
        return self.manifest.remove_package(filename)
