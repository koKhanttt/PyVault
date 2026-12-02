from dataclasses import dataclass


SUPPORTED_PYTHON_VERSIONS = {
    "3.12",
    "3.13",
    "3.14",
}


class TargetError(ValueError):
    """Raised when a download target is invalid."""


@dataclass(frozen=True)
class DownloadTarget:
    os: str
    architecture: str
    python_version: str
    platform_tag: str
    implementation: str = "cp"

    @property
    def python_version_tag(self) -> str:
        """Convert 3.12 into 312 for pip."""
        return self.python_version.replace(".", "")

    @property
    def abi_tags(self) -> tuple[str, ...]:
        """Return compatible CPython ABI tags."""
        return (
            f"cp{self.python_version_tag}",
            "abi3",
            "none",
        )

    @classmethod
    def create(
        cls,
        os_name: str,
        architecture: str,
        python_version: str,
    ) -> "DownloadTarget":

        normalized_os = os_name.lower().strip()
        normalized_arch = architecture.lower().strip()
        normalized_python = python_version.strip()

        if normalized_python not in SUPPORTED_PYTHON_VERSIONS:
            raise TargetError(
                f"Unsupported Python version: {normalized_python}"
            )

        if normalized_os in {"windows", "win"}:
            if normalized_arch in {"x86_64", "amd64", "x64"}:
                platform_tag = "win_amd64"
                architecture = "x86_64"

            elif normalized_arch in {"x86", "i386", "i686", "win32"}:
                platform_tag = "win32"
                architecture = "x86"

            else:
                raise TargetError(
                    f"Unsupported Windows architecture: {normalized_arch}"
                )

            normalized_os = "windows"

        elif normalized_os in {"macos", "darwin"}:
            if normalized_arch in {"arm64", "aarch64"}:
                platform_tag = "macosx_11_0_arm64"
                architecture = "arm64"

            elif normalized_arch in {"x86_64", "amd64"}:
                platform_tag = "macosx_10_9_x86_64"
                architecture = "x86_64"

            else:
                raise TargetError(
                    f"Unsupported macOS architecture: {normalized_arch}"
                )

            normalized_os = "macos"

        else:
            raise TargetError(
                f"Unsupported operating system: {normalized_os}"
            )

        return cls(
            os=normalized_os,
            architecture=architecture,
            python_version=normalized_python,
            platform_tag=platform_tag,
        )