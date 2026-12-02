from pathlib import Path

from pyvault.downloader import (
    DownloadTarget,
    WheelSelector,
)


def test_select_windows_x64_wheel():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheel = Path(
        "numpy-2.2.6-cp312-cp312-win_amd64.whl"
    )

    assert WheelSelector.is_compatible(wheel, target)


def test_reject_windows_x86_wheel_for_x64():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheel = Path(
        "numpy-2.2.6-cp312-cp312-win32.whl"
    )

    assert not WheelSelector.is_compatible(wheel, target)


def test_select_pure_python_wheel():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheel = Path(
        "example_package-1.0-py3-none-any.whl"
    )

    assert WheelSelector.is_compatible(wheel, target)


def test_select_abi3_wheel():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheel = Path(
        "example_package-1.0-cp311-abi3-win_amd64.whl"
    )

    assert WheelSelector.is_compatible(wheel, target)


def test_reject_wrong_python_version():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheel = Path(
        "example_package-1.0-cp313-cp313-win_amd64.whl"
    )

    assert not WheelSelector.is_compatible(wheel, target)


def test_select_macos_arm64_wheel():
    target = DownloadTarget.create(
        "macos",
        "arm64",
        "3.12",
    )

    wheel = Path(
        "numpy-2.2.6-cp312-cp312-macosx_11_0_arm64.whl"
    )

    assert WheelSelector.is_compatible(wheel, target)


def test_reject_macos_wrong_architecture():
    target = DownloadTarget.create(
        "macos",
        "arm64",
        "3.12",
    )

    wheel = Path(
        "numpy-2.2.6-cp312-cp312-macosx_10_9_x86_64.whl"
    )

    assert not WheelSelector.is_compatible(wheel, target)


def test_select_multiple_wheels():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheels = [
        Path("numpy-2.2.6-cp312-cp312-win_amd64.whl"),
        Path("numpy-2.2.6-cp312-cp312-win32.whl"),
        Path("example_package-1.0-py3-none-any.whl"),
    ]

    selected = WheelSelector.select(wheels, target)

    assert len(selected) == 2
    assert wheels[0] in selected
    assert wheels[2] in selected


def test_reject_invalid_wheel_filename():
    target = DownloadTarget.create(
        "windows",
        "x86_64",
        "3.12",
    )

    wheel = Path("not-a-valid-wheel.whl")

    assert not WheelSelector.is_compatible(wheel, target)