from pyvault.repository.integrity import (
    calculate_sha256,
    verify_sha256,
)


def test_calculate_sha256(tmp_path):

    file_path = tmp_path / "test.txt"
    file_path.write_text("hello world")

    result = calculate_sha256(str(file_path))

    expected = (
        "b94d27b9934d3e08a52e52d7da7dabfac484efe"
        "37a5380ee9088f7ace2efcde9"
    )

    assert result == expected


def test_verify_sha256_success(tmp_path):

    file_path = tmp_path / "test.txt"
    file_path.write_text("hello world")

    expected_hash = calculate_sha256(str(file_path))

    assert verify_sha256(str(file_path), expected_hash) is True


def test_verify_sha256_failure(tmp_path):

    file_path = tmp_path / "test.txt"
    file_path.write_text("hello world")

    wrong_hash = "00000000000000000000000000000000"

    assert verify_sha256(str(file_path), wrong_hash) is False


def test_verify_sha256_case_insensitive(tmp_path):

    file_path = tmp_path / "test.txt"
    file_path.write_text("hello world")

    expected_hash = calculate_sha256(str(file_path)).upper()

    assert verify_sha256(str(file_path), expected_hash) is True