import pytest

from pyvault.downloader.requirements import (
    load_requirements,
    RequirementsFileError,
)


def test_load_requirements(tmp_path):
    file_path = tmp_path / "requirements.txt"

    file_path.write_text(
        """
numpy==2.2.6
pandas==2.2.3
""",
        encoding="utf-8",
    )

    packages = load_requirements(str(file_path))

    assert packages == [
        "numpy==2.2.6",
        "pandas==2.2.3",
    ]


def test_ignore_comments_and_blank_lines(tmp_path):
    file_path = tmp_path / "requirements.txt"

    file_path.write_text(
        """
# Data Science packages

numpy==2.2.6
pandas==2.2.3  # DataFrame library

""",
        encoding="utf-8",
    )

    packages = load_requirements(str(file_path))

    assert packages == [
        "numpy==2.2.6",
        "pandas==2.2.3",
    ]


def test_missing_file(tmp_path):
    file_path = tmp_path / "missing.txt"

    with pytest.raises(RequirementsFileError):
        load_requirements(str(file_path))


def test_empty_file(tmp_path):
    file_path = tmp_path / "requirements.txt"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(RequirementsFileError):
        load_requirements(str(file_path))


def test_unsupported_directive(tmp_path):
    file_path = tmp_path / "requirements.txt"

    file_path.write_text(
        "-r other-requirements.txt\n",
        encoding="utf-8",
    )

    with pytest.raises(RequirementsFileError):
        load_requirements(str(file_path))