
import hashlib

import pytest

from pyvault.repository.lockfile import LockFile
from pyvault.repository.lockfile_verifier import LockFileVerifier


def create_test_repository(tmp_path):
    repository = tmp_path / "repository"
    wheels = repository / "wheels"

    wheels.mkdir(parents=True)

    wheel_content = b"fake wheel content"
    filename = "example-1.0-py3-none-any.whl"

    wheel_path = wheels / filename
    wheel_path.write_bytes(wheel_content)

    checksum = hashlib.sha256(wheel_content).hexdigest()

    lock = LockFile(str(repository / "pyvault.lock"))

    lock.create(
        target={
            "os": "windows",
            "architecture": "x86_64",
            "python_version": "3.12",
        },
        packages=[
            {
                "name": "example",
                "version": "1.0",
                "filename": filename,
                "sha256": checksum,
            }
        ],
    )

    return repository, wheel_path


def test_verify_success(tmp_path):
    repository, _ = create_test_repository(tmp_path)

    verifier = LockFileVerifier(str(repository))
    results = verifier.verify()

    assert len(results) == 1
    assert results[0].passed is True


def test_verify_missing_wheel(tmp_path):
    repository, wheel_path = create_test_repository(tmp_path)

    wheel_path.unlink()

    verifier = LockFileVerifier(str(repository))
    results = verifier.verify()

    assert results[0].passed is False
    assert results[0].message == "Wheel file not found."


def test_verify_checksum_mismatch(tmp_path):
    repository, wheel_path = create_test_repository(tmp_path)

    wheel_path.write_bytes(b"modified wheel content")

    verifier = LockFileVerifier(str(repository))
    results = verifier.verify()

    assert results[0].passed is False
    assert results[0].message == "SHA256 checksum mismatch."


def test_verify_missing_lock_file(tmp_path):
    repository = tmp_path / "repository"
    repository.mkdir()

    verifier = LockFileVerifier(str(repository))

    with pytest.raises(Exception):
        verifier.verify()
