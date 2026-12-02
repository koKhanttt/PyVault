
import json

import pytest

from pyvault.repository.lockfile import (
    LockFile,
    LockFileError,
)


@pytest.fixture
def target():
    return {
        "os": "windows",
        "architecture": "x86_64",
        "python_version": "3.12",
        "platform_tag": "win_amd64",
        "implementation": "cp",
    }


@pytest.fixture
def packages():
    return [
        {
            "name": "numpy",
            "version": "2.2.6",
            "filename": "numpy-2.2.6-cp312-cp312-win_amd64.whl",
            "sha256": "a" * 64,
        },
        {
            "name": "pandas",
            "version": "2.2.3",
            "filename": "pandas-2.2.3-cp312-cp312-win_amd64.whl",
            "sha256": "b" * 64,
        },
    ]


def test_create_lock_file(tmp_path, target, packages):
    lock_path = tmp_path / "pyvault.lock"

    lock = LockFile(str(lock_path))

    lock.create(
        target=target,
        packages=packages,
        requirements=["numpy==2.2.6", "pandas==2.2.3"],
    )

    assert lock_path.exists()

    data = json.loads(lock_path.read_text())

    assert data["lock_version"] == "1.0"
    assert data["target"]["os"] == "windows"
    assert len(data["packages"]) == 2


def test_load_lock_file(tmp_path, target, packages):
    lock_path = tmp_path / "pyvault.lock"

    LockFile(str(lock_path)).create(
        target=target,
        packages=packages,
    )

    loaded = LockFile(str(lock_path)).load()

    assert loaded.data["packages"] == packages


def test_missing_lock_file_raises_error(tmp_path):
    lock = LockFile(str(tmp_path / "missing.lock"))

    with pytest.raises(LockFileError):
        lock.load()


def test_invalid_sha256_raises_error(tmp_path, target):
    lock = LockFile(str(tmp_path / "pyvault.lock"))

    invalid_packages = [
        {
            "name": "numpy",
            "version": "2.2.6",
            "filename": "numpy-2.2.6-cp312-cp312-win_amd64.whl",
            "sha256": "invalid",
        }
    ]

    with pytest.raises(LockFileError):
        lock.create(
            target=target,
            packages=invalid_packages,
        )


def test_empty_packages_raises_error(tmp_path, target):
    lock = LockFile(str(tmp_path / "pyvault.lock"))

    with pytest.raises(LockFileError):
        lock.create(
            target=target,
            packages=[],
        )


def test_duplicate_wheel_raises_error(tmp_path, target, packages):
    lock = LockFile(str(tmp_path / "pyvault.lock"))

    duplicate_packages = packages + [packages[0]]

    with pytest.raises(LockFileError):
        lock.create(
            target=target,
            packages=duplicate_packages,
        )


def test_unsupported_lock_version_raises_error(tmp_path):
    lock_path = tmp_path / "pyvault.lock"

    lock_path.write_text(
        json.dumps({
            "lock_version": "99.0",
        })
    )

    with pytest.raises(LockFileError):
        LockFile(str(lock_path)).load()
