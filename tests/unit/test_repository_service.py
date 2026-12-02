from pathlib import Path

import pytest

from pyvault.downloader import (
    DownloadManager,
    DownloadTarget,
    RepositoryDownloadService,
)
from pyvault.repository.manager import RepositoryManager


WHEEL_NAME = "numpy-2.2.6-cp312-cp312-win_amd64.whl"


class FakeDownloader:
    def download(self, packages, target, destination):
        destination_path = Path(destination)
        wheel = destination_path / WHEEL_NAME
        wheel.write_bytes(b"fake wheel content")
        return [wheel]


@pytest.fixture
def target():
    return DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )


@pytest.fixture
def service(tmp_path):
    manager = DownloadManager(
        downloader=FakeDownloader()
    )

    return RepositoryDownloadService(
        repository_path=str(tmp_path / "repository"),
        download_manager=manager,
    )


def test_download_and_register_packages(service, target):
    result = service.download_and_register(
        ["numpy==2.2.6"],
        target,
    )

    assert result.count == 1
    assert result.registered_count == 1

    wheel_path = (
        result.repository_path / "wheels" / WHEEL_NAME
    )

    assert wheel_path.exists()


def test_download_creates_manifest(service, target):
    service.download_and_register(
        ["numpy==2.2.6"],
        target,
    )

    manifest_path = (
        service.repository_path / "manifest.json"
    )

    assert manifest_path.exists()


def test_download_registers_sha256(service, target):
    service.download_and_register(
        ["numpy==2.2.6"],
        target,
    )

    repository = RepositoryManager(
        str(service.repository_path)
    )

    packages = repository.list_packages()

    assert len(packages) == 1
    assert packages[0]["filename"] == WHEEL_NAME
    assert len(packages[0]["sha256"]) == 64


def test_download_is_idempotent(service, target):
    first = service.download_and_register(
        ["numpy==2.2.6"],
        target,
    )

    second = service.download_and_register(
        ["numpy==2.2.6"],
        target,
    )

    assert first.registered_count == 1
    assert second.registered_count == 0

    repository = RepositoryManager(
        str(service.repository_path)
    )

    assert len(repository.list_packages()) == 1


def test_download_rejects_empty_packages(service, target):
    with pytest.raises(ValueError):
        service.download_and_register([], target)

def test_download_creates_lock_file(service, target):
    result = service.download_and_register(
        ["numpy==2.2.6"],
        target,
        create_lock=True,
    )

    assert result.lock_path is not None
    assert result.lock_path.exists()

    from pyvault.repository.lockfile import LockFile

    lock = LockFile(str(result.lock_path)).load()

    assert lock.data["target"]["os"] == "windows"
    assert len(lock.data["packages"]) == 1
    assert lock.data["packages"][0]["name"] == "numpy"


def test_download_without_lock_does_not_create_lock_file(
    service,
    target,
):
    result = service.download_and_register(
        ["numpy==2.2.6"],
        target,
    )

    assert result.lock_path is None
    assert not (service.repository_path / "pyvault.lock").exists()
