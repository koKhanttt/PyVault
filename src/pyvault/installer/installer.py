
import subprocess
import sys

from pathlib import Path

from pyvault.core.environment import Environment
from pyvault.repository.lockfile import LockFile, LockFileError
from pyvault.repository.lockfile_verifier import LockFileVerifier


class InstallerError(Exception):
    """Raised when offline package installation fails."""


class Installer:
    """Install packages from a verified PyVault lock file."""

    def __init__(
        self,
        repository_path: str,
        python_executable: str | None = None,
    ):
        self.repository_path = Path(repository_path)
        self.lock_path = self.repository_path / "pyvault.lock"
        self.wheels_path = self.repository_path / "wheels"
        self.python_executable = python_executable or sys.executable

    @staticmethod
    def _implementation_tag(implementation: str) -> str:
        if implementation == "cpython":
            return "cp"

        return implementation

    def _validate_target(self, target: dict) -> None:
        """Ensure the lock target matches the current environment."""

        environment = Environment.detect()

        current_python = (
            f"{environment.python_major}.{environment.python_minor}"
        )

        current_implementation = self._implementation_tag(
            environment.implementation
        )

        expected = {
            "os": target.get("os"),
            "architecture": target.get("architecture"),
            "python_version": target.get("python_version"),
            "implementation": target.get("implementation", "cp"),
        }

        actual = {
            "os": environment.os,
            "architecture": environment.architecture,
            "python_version": current_python,
            "implementation": current_implementation,
        }

        mismatches = []

        for field, expected_value in expected.items():
            actual_value = actual[field]

            if expected_value != actual_value:
                mismatches.append(
                    f"{field}: lock={expected_value}, "
                    f"current={actual_value}"
                )

        if mismatches:
            raise InstallerError(
                "Lock target does not match the current environment:\n"
                + "\n".join(mismatches)
            )

    def _get_verified_wheels(self, lock_data: dict) -> list[Path]:
        """Verify lock wheel files and return their paths."""

        verifier = LockFileVerifier(
            repository_path=str(self.repository_path)
        )

        results = verifier.verify()

        failed = [
            result
            for result in results
            if not result.passed
        ]

        if failed:
            details = "\n".join(
                f"{result.filename}: {result.message}"
                for result in failed
            )

            raise InstallerError(
                f"Repository verification failed:\n{details}"
            )

        wheel_paths = [
            self.wheels_path / package["filename"]
            for package in lock_data["packages"]
        ]

        return wheel_paths

    def _run_pip(self, arguments: list[str]) -> None:
        """Run pip without allowing access to package indexes."""

        command = [
            self.python_executable,
            "-m",
            "pip",
            *arguments,
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
            )

        except OSError as error:
            raise InstallerError(
                f"Unable to execute pip: {error}"
            ) from error

        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()

            raise InstallerError(
                f"pip command failed:\n{message}"
            )

        if result.stdout.strip():
            print(result.stdout.strip())

    def install(self) -> int:
        """Verify and install every wheel listed in the lock file."""

        try:
            lock_file = LockFile(str(self.lock_path)).load()

        except LockFileError:
            raise

        self._validate_target(lock_file.data["target"])

        wheel_paths = self._get_verified_wheels(lock_file.data)

        if not wheel_paths:
            raise InstallerError("No wheels found in lock file.")

        print(f"Installing {len(wheel_paths)} locked package(s)...")
        print("Using local wheel files only.\n")

        install_arguments = [
            "install",
            "--no-index",
            "--no-deps",
            *[str(path) for path in wheel_paths],
        ]

        self._run_pip(install_arguments)

        print("\nChecking installed dependencies...")

        self._run_pip(["check"])

        print("\nInstallation completed successfully.")

        return len(wheel_paths)
