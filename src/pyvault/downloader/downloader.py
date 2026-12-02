import subprocess
import sys

from pathlib import Path

from pyvault.downloader.targets import DownloadTarget


class DownloadError(Exception):
    """Raised when package downloading fails."""


class PipDownloader:
    """Download compatible Python wheels using pip."""

    def __init__(self, python_executable: str = sys.executable):
        self.python_executable = python_executable

    def download(
        self,
        packages: list[str],
        target: DownloadTarget,
        destination: str,
    ) -> list[Path]:
        if not packages:
            raise DownloadError("At least one package is required.")

        destination_path = Path(destination).resolve()
        destination_path.mkdir(parents=True, exist_ok=True)

        command = [
            self.python_executable,
            "-m",
            "pip",
            "download",
            "--dest",
            str(destination_path),
            "--only-binary=:all:",
            "--platform",
            target.platform_tag,
            "--python-version",
            target.python_version_tag,
            "--implementation",
            target.implementation,
        ]

        for abi in target.abi_tags:
            command.extend(["--abi", abi])

        command.extend(packages)

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as error:
            raise DownloadError(
                f"Unable to execute pip: {error}"
            ) from error

        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()

            raise DownloadError(
                f"Package download failed:\n{message}"
            )

        wheels = sorted(destination_path.glob("*.whl"))

        return wheels