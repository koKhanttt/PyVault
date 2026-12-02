
from dataclasses import dataclass
from pathlib import Path

from pyvault.downloader.download_manager import (
    DownloadManager,
    DownloadResult,
)
from pyvault.downloader.targets import DownloadTarget
from pyvault.repository.manager import RepositoryManager


@dataclass(frozen=True)
class RepositoryDownloadResult:
    download_result: DownloadResult
    registered_count: int
    repository_path: Path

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
    ) -> RepositoryDownloadResult:

        if not packages:
            raise ValueError("At least one package is required.")

        self.wheels_path.mkdir(parents=True, exist_ok=True)

        # Record existing package filenames.
        existing_filenames = {
            package["filename"]
            for package in self.repository_manager.list_packages()
        }

        # Download compatible wheels into repository/wheels.
        download_result = self.download_manager.download(
            packages=packages,
            target=target,
            destination=str(self.wheels_path),
        )

        # Register downloaded wheels in manifest.json.
        self.repository_manager.register_wheels()

        # Calculate how many packages were newly registered.
        registered_packages = self.repository_manager.list_packages()

        new_filenames = {
            package["filename"]
            for package in registered_packages
        } - existing_filenames

        return RepositoryDownloadResult(
            download_result=download_result,
            registered_count=len(new_filenames),
            repository_path=self.repository_path,
        )
