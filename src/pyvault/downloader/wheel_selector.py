from pathlib import Path

from packaging.tags import cpython_tags, compatible_tags
from packaging.utils import InvalidWheelFilename, parse_wheel_filename

from pyvault.downloader.targets import DownloadTarget


class WheelSelector:
    """Select wheels compatible with a download target."""

    @staticmethod
    def get_supported_tags(target: DownloadTarget) -> set:
        major, minor = map(int, target.python_version.split("."))

        interpreter = f"cp{major}{minor}"

        supported = set(
            cpython_tags(
                python_version=(major, minor),
                abis=list(target.abi_tags),
                platforms=[target.platform_tag],
            )
        )

        supported.update(
            compatible_tags(
                python_version=(major, minor),
                interpreter=interpreter,
                platforms=[target.platform_tag],
            )
        )

        return supported

    @classmethod
    def is_compatible(
        cls,
        wheel_path: str | Path,
        target: DownloadTarget,
    ) -> bool:
        filename = Path(wheel_path).name

        try:
            _, _, _, wheel_tags = parse_wheel_filename(filename)
        except InvalidWheelFilename:
            return False

        supported_tags = cls.get_supported_tags(target)

        return bool(wheel_tags.intersection(supported_tags))

    @classmethod
    def select(
        cls,
        wheel_paths: list[str | Path],
        target: DownloadTarget,
    ) -> list[Path]:
        selected = []

        for wheel_path in wheel_paths:
            path = Path(wheel_path)

            if cls.is_compatible(path, target):
                selected.append(path)

        return selected