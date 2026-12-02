from dataclasses import dataclass
from pathlib import Path

from pyvault.repository.integrity import verify_sha256
from pyvault.repository.lockfile import LockFile, LockFileError


@dataclass
class LockVerificationResult:
    filename: str
    passed: bool
    message: str


class LockFileVerifier:
    """Verify wheel files against a PyVault lock file."""

    def __init__(
        self,
        repository_path: str,
        lock_filename: str = "pyvault.lock",
        wheels_directory: str = "wheels",
    ):
        self.repository_path = Path(repository_path)
        self.lock_path = self.repository_path / lock_filename
        self.wheels_path = self.repository_path / wheels_directory

    def verify(self) -> list[LockVerificationResult]:
        """Verify all wheel files listed in the lock file."""

        lock_file = LockFile(str(self.lock_path))

        # Load and validate lock file.
        lock_file.load()

        results = []

        for package in lock_file.data["packages"]:
            filename = package["filename"]
            expected_hash = package["sha256"]

            wheel_path = self.wheels_path / filename

            if not wheel_path.is_file():
                results.append(
                    LockVerificationResult(
                        filename=filename,
                        passed=False,
                        message="Wheel file not found.",
                    )
                )
                continue

            try:
                is_valid = verify_sha256(
                    str(wheel_path),
                    expected_hash,
                )

            except OSError as error:
                results.append(
                    LockVerificationResult(
                        filename=filename,
                        passed=False,
                        message=f"Unable to read wheel: {error}",
                    )
                )
                continue

            if is_valid:
                results.append(
                    LockVerificationResult(
                        filename=filename,
                        passed=True,
                        message="SHA256 checksum verified.",
                    )
                )
            else:
                results.append(
                    LockVerificationResult(
                        filename=filename,
                        passed=False,
                        message="SHA256 checksum mismatch.",
                    )
                )

        return results
