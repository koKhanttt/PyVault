from pathlib import Path


class RequirementsFileError(ValueError):
    """Raised when a requirements file cannot be loaded."""


def load_requirements(file_path: str) -> list[str]:
    path = Path(file_path)

    if not path.exists():
        raise RequirementsFileError(
            f"Requirements file not found: {path}"
        )

    if not path.is_file():
        raise RequirementsFileError(
            f"Requirements path is not a file: {path}"
        )

    try:
        content = path.read_text(encoding="utf-8")
    except OSError as error:
        raise RequirementsFileError(
            f"Unable to read requirements file: {error}"
        ) from error

    packages = []

    for line_number, line in enumerate(content.splitlines(), start=1):
        line = line.strip()

        # Ignore blank lines and full-line comments.
        if not line or line.startswith("#"):
            continue

        # Initial version supports package specifications only.
        if line.startswith("-"):
            raise RequirementsFileError(
                f"Unsupported requirements directive "
                f"at line {line_number}: {line}"
            )

        # Remove inline comments.
        if " #" in line:
            line = line.split(" #", 1)[0].strip()

        if line:
            packages.append(line)

    if not packages:
        raise RequirementsFileError(
            f"No package specifications found in: {path}"
        )

    return packages