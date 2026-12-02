import pytest

from pyvault.downloader.targets import (
    DownloadTarget,
    TargetError,
)


def test_windows_x64_target():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    assert target.os == "windows"
    assert target.architecture == "x86_64"
    assert target.platform_tag == "win_amd64"


def test_windows_x86_target():
    target = DownloadTarget.create(
        "windows",
        "x86",
        "3.13",
    )

    assert target.platform_tag == "win32"
    assert target.architecture == "x86"


def test_macos_arm64_target():
    target = DownloadTarget.create(
        "macos",
        "arm64",
        "3.12",
    )

    assert target.os == "macos"
    assert target.platform_tag == "macosx_11_0_arm64"


def test_macos_x86_64_target():
    target = DownloadTarget.create(
        "macos",
        "x86_64",
        "3.14",
    )

    assert target.platform_tag == "macosx_10_9_x86_64"


def test_python_version_tag():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    assert target.python_version_tag == "312"


def test_abi_tags():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.13",
    )

    assert target.abi_tags == (
        "cp313",
        "abi3",
        "none",
    )


def test_unsupported_python_version():
    with pytest.raises(TargetError):
        DownloadTarget.create(
            "windows",
            "x86_64",
            "3.11",
        )


def test_unsupported_os():
    with pytest.raises(TargetError):
        DownloadTarget.create(
            "linux",
            "x86_64",
            "3.12",
        )


def test_unsupported_architecture():
    with pytest.raises(TargetError):
        DownloadTarget.create(
            "macos",
            "x86",
            "3.12",
        )