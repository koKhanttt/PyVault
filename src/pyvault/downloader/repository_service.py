
from dataclasses import dataclass
from pathlib import Path
from dataclasses import asdict

from pyvault.downloader.download_manager import (
    DownloadManager,
    DownloadResult,
)
from pyvault.downloader.targets import DownloadTarget
from pyvault.repository.manager import RepositoryManager
from pyvault.repository.wheel_parser import parse_wheel
from pyvault.repository.lockfile import LockFile


@dataclass(frozen=True)
class RepositoryDownloadResult:
    download_result: DownloadResult
    registered_count: int
    repository_path: Path
    lock_path: Path | None = None

    @property
    def count(self) -> int:
        return self.download_result.count

    @property
    def wheels(self) -> list[Path]:
        return self.download_result.wheels

    @property
    def checksums(self) -> dict[str, str]:
        return self.download_result.checksums


class RepositoryDownloadService:
    """Download packages and register them in a PyVault repository."""

    def __init__(
        self,
        repository_path: str,
        download_manager: DownloadManager | None = None,
    ):
        self.repository_path = Path(repository_path).resolve()
        self.wheels_path = self.repository_path / "wheels"

        self.repository_manager = RepositoryManager(
            str(self.repository_path)
        )

        self.download_manager = (
            download_manager
            if download_manager is not None
            else DownloadManager()
        )

    def download_and_register(
        self,
        packages: list[str],
        target: DownloadTarget,
        create_lock: bool = False,
    ) -> RepositoryDownloadResult:

        if not packages:
            raise ValueError("At least one package is required.")

        self.wheels_path.mkdir(parents=True, exist_ok=True)

        existing_filenames = {
            package["filename"]
            for package in self.repository_manager.list_packages()
        }

        download_result = self.download_manager.download(
            packages=packages,
            target=target,
            destination=str(self.wheels_path),
        )

        self.repository_manager.register_wheels()

        registered_packages = self.repository_manager.list_packages()

        new_filenames = {
            package["filename"]
            for package in registered_packages
        } - existing_filenames

        lock_path = None

        if create_lock:
            lock_packages = []

            for wheel in download_result.wheels:
                metadata = parse_wheel(wheel.name)

                lock_packages.append({
                    "name": metadata["name"],
                    "version": metadata["version"],
                    "filename": wheel.name,
                    "sha256": download_result.checksums[wheel.name],
                })

            lock_path = self.repository_path / "pyvault.lock"

            LockFile(str(lock_path)).create(
                target=asdict(target),
                packages=lock_packages,
                requirements=packages,
            )

        return RepositoryDownloadResult(
            download_result=download_result,
            registered_count=len(new_filenames),
            repository_path=self.repository_path,
            lock_path=lock_path,
        )
