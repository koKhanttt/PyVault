import shutil
import tempfile

from dataclasses import dataclass
from pathlib import Path

from pyvault.downloader.downloader import (
    DownloadError,
    PipDownloader,
)
from pyvault.downloader.targets import DownloadTarget
from pyvault.downloader.wheel_selector import WheelSelector
from pyvault.repository.integrity import calculate_sha256


class DownloadManagerError(Exception):
    """Raised when download management fails."""


@dataclass(frozen=True)
class DownloadResult:
    wheels: list[Path]
    checksums: dict[str, str]

    @property
    def count(self) -> int:
        return len(self.wheels)


class DownloadManager:
    """Coordinate package downloading and wheel validation."""

    def __init__(self, downloader: PipDownloader | None = None):
        self.downloader = downloader or PipDownloader()

    def download(
        self,
        packages: list[str],
        target: DownloadTarget,
        destination: str,
    ) -> DownloadResult:

        if not packages:
            raise DownloadManagerError(
                "At least one package is required."
            )

        destination_path = Path(destination).resolve()
        destination_path.mkdir(parents=True, exist_ok=True)

        try:
            with tempfile.TemporaryDirectory(
                prefix=".pyvault-",
                dir=destination_path,
            ) as temporary_directory:

                staging_path = Path(temporary_directory)

                downloaded = self.downloader.download(
                    packages=packages,
                    target=target,
                    destination=str(staging_path),
                )

                compatible = WheelSelector.select(
                    downloaded,
                    target,
                )

                if not compatible:
                    raise DownloadManagerError(
                        "No compatible wheels were downloaded."
                    )

                checksums = {
                    wheel.name: calculate_sha256(str(wheel))
                    for wheel in compatible
                }

                # Check existing files before moving anything.
                for wheel in compatible:
                    existing = destination_path / wheel.name

                    if existing.exists():
                        existing_hash = calculate_sha256(
                            str(existing)
                        )

                        if existing_hash != checksums[wheel.name]:
                            raise DownloadManagerError(
                                f"Conflicting wheel already exists: "
                                f"{wheel.name}"
                            )

                final_wheels = []

                for wheel in compatible:
                    destination_file = destination_path / wheel.name

                    if not destination_file.exists():
                        shutil.move(
                            str(wheel),
                            str(destination_file),
                        )

                    final_wheels.append(destination_file)

                return DownloadResult(
                    wheels=final_wheels,
                    checksums=checksums,
                )

        except DownloadError:
            raise

        except OSError as error:
            raise DownloadManagerError(
                f"Download management failed: {error}"
            ) from error