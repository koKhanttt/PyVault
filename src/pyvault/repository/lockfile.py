
import json
import re

from datetime import datetime, timezone
from pathlib import Path


class LockFileError(Exception):
    """Raised when lock file operations fail."""


class LockFile:
    """Create, load, validate, and save PyVault lock files."""

    LOCK_VERSION = "1.0"

    def __init__(self, lock_path: str):
        self.lock_path = Path(lock_path)
        self.data = None

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    def create(
        self,
        target: dict,
        packages: list[dict],
        requirements: list[str] | None = None,
    ):
        """Create lock file data from resolved wheel packages."""

        self.data = {
            "lock_version": self.LOCK_VERSION,
            "created_at": self._timestamp(),
            "target": target,
            "requirements": requirements or [],
            "packages": packages,
        }

        self._validate(self.data)
        self.save()

        return self

    def save(self):
        """Save lock data atomically as JSON."""

        if self.data is None:
            raise LockFileError("No lock data available to save.")

        self._validate(self.data)

        self.lock_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary_path = self.lock_path.with_suffix(
            self.lock_path.suffix + ".tmp"
        )

        try:
            with temporary_path.open(
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(
                    self.data,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

            temporary_path.replace(self.lock_path)

        except OSError as error:
            temporary_path.unlink(missing_ok=True)

            raise LockFileError(
                f"Unable to save lock file: {error}"
            ) from error

    def load(self):
        """Load an existing lock file."""

        if not self.lock_path.is_file():
            raise LockFileError(
                f"Lock file not found: {self.lock_path}"
            )

        try:
            with self.lock_path.open(
                "r",
                encoding="utf-8",
            ) as file:
                data = json.load(file)

        except (json.JSONDecodeError, OSError) as error:
            raise LockFileError(
                f"Unable to load lock file: {error}"
            ) from error

        self._validate(data)
        self.data = data

        return self

    def _validate(self, data: dict):
        """Validate lock file structure and package metadata."""

        if not isinstance(data, dict):
            raise LockFileError(
                "Lock file must contain a JSON object."
            )

        if data.get("lock_version") != self.LOCK_VERSION:
            raise LockFileError(
                "Unsupported lock file version."
            )

        target = data.get("target")

        if not isinstance(target, dict):
            raise LockFileError(
                "Lock target must be an object."
            )

        required_target_fields = {
            "os",
            "architecture",
            "python_version",
        }

        missing_target_fields = (
            required_target_fields - target.keys()
        )

        if missing_target_fields:
            raise LockFileError(
                f"Missing target fields: "
                f"{sorted(missing_target_fields)}"
            )

        requirements = data.get("requirements")

        if not isinstance(requirements, list):
            raise LockFileError(
                "Lock requirements must be a list."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in requirements
        ):
            raise LockFileError(
                "Lock requirements must contain non-empty strings."
            )

        packages = data.get("packages")

        if not isinstance(packages, list) or not packages:
            raise LockFileError(
                "Lock packages must be a non-empty list."
            )

        required_package_fields = {
            "name",
            "version",
            "filename",
            "sha256",
        }

        filenames = set()

        for index, package in enumerate(packages):
            if not isinstance(package, dict):
                raise LockFileError(
                    f"Package at index {index} must be an object."
                )

            missing = (
                required_package_fields - package.keys()
            )

            if missing:
                raise LockFileError(
                    f"Package at index {index} is missing fields: "
                    f"{sorted(missing)}"
                )

            for field in required_package_fields:
                value = package[field]

                if not isinstance(value, str) or not value.strip():
                    raise LockFileError(
                        f"Invalid {field} at package index {index}."
                    )

            filename = package["filename"]

            if (
                Path(filename).name != filename
                or not filename.endswith(".whl")
            ):
                raise LockFileError(
                    f"Invalid wheel filename: {filename}"
                )

            if filename in filenames:
                raise LockFileError(
                    f"Duplicate wheel filename: {filename}"
                )

            filenames.add(filename)

            if not re.fullmatch(
                r"[a-fA-F0-9]{64}",
                package["sha256"],
            ):
                raise LockFileError(
                    f"Invalid SHA256 checksum: {filename}"
                )
