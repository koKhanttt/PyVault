import json
from pathlib import Path
from datetime import datetime, timezone


class ManifestError(Exception):
    """Raised when manifest operations fail."""


class Manifest:

    SCHEMA_VERSION = "1.0"

    def __init__(self, manifest_path: str):
        self.manifest_path = Path(manifest_path)
        self.data = {
            "schema_version": self.SCHEMA_VERSION,
            "created_at": self._timestamp(),
            "updated_at": self._timestamp(),
            "packages": []
        }

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    def create(self):
        """Create an empty manifest."""
        self.manifest_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )
        self.save()

    def load(self):
        """Load an existing manifest."""
        if not self.manifest_path.exists():
            raise ManifestError(
                f"Manifest not found: {self.manifest_path}"
            )

        try:
            with self.manifest_path.open(
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

        except (json.JSONDecodeError, OSError) as error:
            raise ManifestError(
                f"Unable to load manifest: {error}"
            ) from error

        self._validate(data)
        self.data = data

        return self

    def save(self):
        """Save manifest to JSON."""
        self.manifest_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.data["updated_at"] = self._timestamp()

        temporary_path = self.manifest_path.with_suffix(
            self.manifest_path.suffix + ".tmp"
        )

        try:
            with temporary_path.open(
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    self.data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            temporary_path.replace(self.manifest_path)

        except OSError as error:
            temporary_path.unlink(missing_ok=True)
            raise ManifestError(
                f"Unable to save manifest: {error}"
            ) from error

    def add_package(self, package: dict):
        """Add a package to the manifest."""
        required_fields = {
            "name",
            "version",
            "filename",
            "sha256"
        }

        missing_fields = required_fields - package.keys()

        if missing_fields:
            raise ManifestError(
                f"Missing package fields: {sorted(missing_fields)}"
            )

        existing = self.find_package(
            package["name"],
            package["version"],
            package["filename"]
        )

        if existing:
            raise ManifestError(
                f"Package already exists: {package['filename']}"
            )

        self.data["packages"].append(package)
        self.save()

    def remove_package(self, filename: str):
        """Remove a package by filename."""
        original_count = len(self.data["packages"])

        self.data["packages"] = [
            package
            for package in self.data["packages"]
            if package["filename"] != filename
        ]

        if len(self.data["packages"]) == original_count:
            return False

        self.save()
        return True

    def find_package(
        self,
        name: str,
        version: str = None,
        filename: str = None
    ):
        """Find packages by name, version, or filename."""
        results = []

        for package in self.data["packages"]:
            if package["name"].lower() != name.lower():
                continue

            if version and package["version"] != version:
                continue

            if filename and package["filename"] != filename:
                continue

            results.append(package)

        return results

    def list_packages(self):
        """Return all registered packages."""
        return list(self.data["packages"])

    def _validate(self, data: dict):
        """Validate manifest structure."""
        if not isinstance(data, dict):
            raise ManifestError("Manifest must be a JSON object")

        if data.get("schema_version") != self.SCHEMA_VERSION:
            raise ManifestError("Unsupported manifest schema version")

        if not isinstance(data.get("packages"), list):
            raise ManifestError("Manifest packages must be a list")

        required_fields = {
            "name",
            "version",
            "filename",
            "sha256"
        }

        for index, package in enumerate(data["packages"]):
            if not isinstance(package, dict):
                raise ManifestError(
                    f"Package at index {index} must be an object"
                )

            missing = required_fields - package.keys()

            if missing:
                raise ManifestError(
                    f"Package at index {index} is missing fields: "
                    f"{sorted(missing)}"
                )
