from packaging.utils import parse_wheel_filename

def parse_wheel(filename: str) -> dict:

    name, version, build, tags = parse_wheel_filename(
        filename
    )

    return {
        "name": str(name),
        "version": str(version),
        "build": build,
        "tags": sorted(str(tag) for tag in tags)
    }
