import hashlib
from types import SimpleNamespace

import pytest

from pyvault.core.environment import Environment
from pyvault.repository.lockfile import LockFile
from pyvault.installer.installer import Installer, InstallerError


def create_repository(tmp_path):
    repository = tmp_path / "repository"
    wheels = repository / "wheels"
    wheels.mkdir(parents=True)

    content = b"example wheel content"
    filename = "example-1.0-py3-none-any.whl"

    (wheels / filename).write_bytes(content)

    lock = LockFile(str(repository / "pyvault.lock"))

    lock.create(
        target={
            "os": "windows",
            "architecture": "x86_64",
            "python_version": "3.12",
            "implementation": "cp",
        },
        packages=[
            {
                "name": "example",
                "version": "1.0",
                "filename": filename,
                "sha256": hashlib.sha256(content).hexdigest(),
            }
        ],
    )

    return repository


def mock_windows_environment(monkeypatch):
    environment = Environment(
        os="windows",
        python_version="3.12.13",
        python_major=3,
        python_minor=12,
        architecture="x86_64",
        python_abi="cp312",
        implementation="cpython",
    )

    monkeypatch.setattr(
        "pyvault.installer.installer.Environment.detect",
        lambda: environment,
    )


def test_validate_matching_target(tmp_path, monkeypatch):
    repository = create_repository(tmp_path)
    mock_windows_environment(monkeypatch)

    installer = Installer(str(repository))

    lock = LockFile(str(repository / "pyvault.lock")).load()

    installer._validate_target(lock.data["target"])


def test_reject_os_mismatch(tmp_path, monkeypatch):
    repository = create_repository(tmp_path)

    installer = Installer(str(repository))

    lock = LockFile(str(repository / "pyvault.lock")).load()

    with pytest.raises(InstallerError, match="os:"):
        installer._validate_target(lock.data["target"])


def test_reject_architecture_mismatch(tmp_path, monkeypatch):
    repository = create_repository(tmp_path)
    mock_windows_environment(monkeypatch)

    installer = Installer(str(repository))

    lock = LockFile(str(repository / "pyvault.lock")).load()
    lock.data["target"]["architecture"] = "x86"

    with pytest.raises(InstallerError, match="architecture:"):
        installer._validate_target(lock.data["target"])


def test_reject_python_version_mismatch(tmp_path, monkeypatch):
    repository = create_repository(tmp_path)
    mock_windows_environment(monkeypatch)

    installer = Installer(str(repository))

    lock = LockFile(str(repository / "pyvault.lock")).load()
    lock.data["target"]["python_version"] = "3.13"

    with pytest.raises(InstallerError, match="python_version:"):
        installer._validate_target(lock.data["target"])


def test_install_rejects_invalid_environment(tmp_path, monkeypatch):
    repository = create_repository(tmp_path)

    installer = Installer(str(repository))

    monkeypatch.setattr(
        "pyvault.installer.installer.Environment.detect",
        lambda: Environment(
            os="macos",
            python_version="3.12.13",
            python_major=3,
            python_minor=12,
            architecture="arm64",
            python_abi="cp312",
            implementation="cpython",
        ),
    )

    with pytest.raises(InstallerError, match="does not match"):
        installer.install()


def test_install_rejects_modified_wheel(tmp_path, monkeypatch):
    repository = create_repository(tmp_path)
    mock_windows_environment(monkeypatch)

    wheel = repository / "wheels" / "example-1.0-py3-none-any.whl"
    wheel.write_bytes(b"modified content")

    installer = Installer(str(repository))

    with pytest.raises(InstallerError, match="verification failed"):
        installer.install()


def test_install_uses_offline_pip_arguments(
    tmp_path,
    monkeypatch,
):
    repository = create_repository(tmp_path)
    mock_windows_environment(monkeypatch)

    commands = []

    def fake_run(command, **kwargs):
        commands.append(command)

        return SimpleNamespace(
            returncode=0,
            stdout="Success",
            stderr="",
        )

    monkeypatch.setattr(
        "pyvault.installer.installer.subprocess.run",
        fake_run,
    )

    installer = Installer(
        str(repository),
        python_executable="python-test",
    )

    count = installer.install()

    assert count == 1
    assert len(commands) == 2

    install_command = commands[0]

    assert "--no-index" in install_command
    assert "--no-deps" in install_command
    assert "install" in install_command

    assert commands[1][-1] == "check"


def test_install_does_not_run_pip_when_verification_fails(
    tmp_path,
    monkeypatch,
):
    repository = create_repository(tmp_path)
    mock_windows_environment(monkeypatch)

    wheel = repository / "wheels" / "example-1.0-py3-none-any.whl"
    wheel.write_bytes(b"tampered")

    pip_called = False

    def fake_run(command, **kwargs):
        nonlocal pip_called
        pip_called = True

        return SimpleNamespace(
            returncode=0,
            stdout="",
            stderr="",
        )

    monkeypatch.setattr(
        "pyvault.installer.installer.subprocess.run",
        fake_run,
    )

    installer = Installer(str(repository))

    with pytest.raises(InstallerError):
        installer.install()

    assert pip_called is False
