import pytest

from pathlib import Path

from pyvault.downloader import (
    DownloadManager,
    DownloadManagerError,
    DownloadTarget,
)


WHEEL_NAME = "numpy-2.2.6-cp312-cp312-win_amd64.whl"


class FakeDownloader:

    def __init__(self, wheel_names=None):
        self.wheel_names = wheel_names or [WHEEL_NAME]

    def download(self, packages, target, destination):
        destination_path = Path(destination)

        wheels = []

        for name in self.wheel_names:
            wheel = destination_path / name
            wheel.write_bytes(b"fake wheel content")
            wheels.append(wheel)

        return wheels


@pytest.fixture
def target():
    return DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )


@pytest.fixture
def manager():
    return DownloadManager(
        downloader=FakeDownloader()
    )


def test_download_manager_saves_wheels(
    manager,
    target,
    tmp_path,
):
    destination = tmp_path / "wheelhouse"

    result = manager.download(
        ["numpy==2.2.6"],
        target,
        str(destination),
    )

    assert result.count == 1
    assert (destination / WHEEL_NAME).exists()


def test_download_manager_calculates_sha256(
    manager,
    target,
    tmp_path,
):
    result = manager.download(
        ["numpy==2.2.6"],
        target,
        str(tmp_path),
    )

    assert WHEEL_NAME in result.checksums
    assert len(result.checksums[WHEEL_NAME]) == 64


def test_download_manager_rejects_empty_packages(
    manager,
    target,
    tmp_path,
):
    with pytest.raises(DownloadManagerError):
        manager.download(
            [],
            target,
            str(tmp_path),
        )


def test_download_manager_rejects_incompatible_wheels(
    target,
    tmp_path,
):
    fake_downloader = FakeDownloader(
        wheel_names=[
            "numpy-2.2.6-cp312-cp312-win32.whl"
        ]
    )

    manager = DownloadManager(fake_downloader)

    with pytest.raises(
        DownloadManagerError,
        match="No compatible wheels",
    ):
        manager.download(
            ["numpy"],
            target,
            str(tmp_path),
        )


def test_download_manager_reuses_identical_wheel(
    manager,
    target,
    tmp_path,
):
    destination = tmp_path / "wheelhouse"

    first = manager.download(
        ["numpy"],
        target,
        str(destination),
    )

    original_hash = first.checksums[WHEEL_NAME]

    second = manager.download(
        ["numpy"],
        target,
        str(destination),
    )

    assert second.count == 1
    assert second.checksums[WHEEL_NAME] == original_hash


def test_download_manager_rejects_conflicting_wheel(
    manager,
    target,
    tmp_path,
):
    destination = tmp_path / "wheelhouse"
    destination.mkdir()

    existing = destination / WHEEL_NAME
    existing.write_bytes(b"different wheel content")

    with pytest.raises(
        DownloadManagerError,
        match="Conflicting wheel",
    ):
        manager.download(
            ["numpy"],
            target,
            str(destination),
        )


def test_download_manager_cleans_staging_directory(
    manager,
    target,
    tmp_path,
):
    manager.download(
        ["numpy"],
        target,
        str(tmp_path),
    )

    remaining = list(
        tmp_path.glob(".pyvault-*")
    )

    assert remaining == []