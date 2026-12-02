import subprocess

import pytest

from pathlib import Path
from unittest.mock import patch

from pyvault.downloader import (
    DownloadError,
    DownloadTarget,
    PipDownloader,
)


@pytest.fixture
def target():
    return DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )


@pytest.fixture
def downloader():
    return PipDownloader(
        python_executable="/usr/bin/python3"
    )


def test_download_creates_destination(
    downloader,
    target,
    tmp_path,
):
    destination = tmp_path / "wheelhouse"

    with patch(
        "pyvault.downloader.downloader.subprocess.run"
    ) as mock_run:

        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="Successfully downloaded",
            stderr="",
        )

        downloader.download(
            ["numpy==2.2.6"],
            target,
            str(destination),
        )

    assert destination.exists()
    mock_run.assert_called_once()


def test_download_uses_target_platform(
    downloader,
    target,
    tmp_path,
):
    with patch(
        "pyvault.downloader.downloader.subprocess.run"
    ) as mock_run:

        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="",
            stderr="",
        )

        downloader.download(
            ["numpy==2.2.6"],
            target,
            str(tmp_path),
        )

        command = mock_run.call_args.args[0]

    assert "--platform" in command
    assert "win_amd64" in command
    assert "--python-version" in command
    assert "312" in command
    assert "--implementation" in command
    assert "cp" in command


def test_download_uses_binary_only(
    downloader,
    target,
    tmp_path,
):
    with patch(
        "pyvault.downloader.downloader.subprocess.run"
    ) as mock_run:

        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=0,
            stdout="",
            stderr="",
        )

        downloader.download(
            ["numpy"],
            target,
            str(tmp_path),
        )

        command = mock_run.call_args.args[0]

    assert "--only-binary=:all:" in command


def test_download_rejects_empty_packages(
    downloader,
    target,
    tmp_path,
):
    with pytest.raises(DownloadError):
        downloader.download(
            [],
            target,
            str(tmp_path),
        )


def test_download_handles_pip_failure(
    downloader,
    target,
    tmp_path,
):
    with patch(
        "pyvault.downloader.downloader.subprocess.run"
    ) as mock_run:

        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=1,
            stdout="",
            stderr="No matching distribution found",
        )

        with pytest.raises(
            DownloadError,
            match="No matching distribution found",
        ):
            downloader.download(
                ["some-package"],
                target,
                str(tmp_path),
            )


def test_download_returns_wheel_files(
    downloader,
    target,
    tmp_path,
):
    wheel_name = (
        "numpy-2.2.6-cp312-cp312-win_amd64.whl"
    )

    def fake_run(command, **kwargs):
        destination = Path(
            command[command.index("--dest") + 1]
        )

        (destination / wheel_name).write_bytes(
            b"fake wheel"
        )

        return subprocess.CompletedProcess(
            args=command,
            returncode=0,
            stdout="Successfully downloaded numpy",
            stderr="",
        )

    with patch(
        "pyvault.downloader.downloader.subprocess.run",
        side_effect=fake_run,
    ):
        result = downloader.download(
            ["numpy==2.2.6"],
            target,
            str(tmp_path),
        )

    assert len(result) == 1
    assert result[0].name == wheel_name