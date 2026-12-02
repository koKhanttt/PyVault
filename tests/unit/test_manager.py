import pytest

from pyvault.repository.manager import (
    RepositoryManager,
    RepositoryError,
)


WHEEL_NAME = "numpy-2.2.6-cp312-cp312-macosx_14_0_arm64.whl"


@pytest.fixture
def repository(tmp_path):
    manager = RepositoryManager(str(tmp_path))
    return manager


def create_wheel(manager, filename=WHEEL_NAME, content=b"fake wheel content"):
    wheel_path = manager.wheels_path / filename
    wheel_path.write_bytes(content)
    return wheel_path


def test_repository_initialization(repository):
    assert repository.repository_path.exists()
    assert repository.wheels_path.exists()
    assert repository.manifest_path.exists()


def test_register_wheels(repository):
    create_wheel(repository)

    count = repository.register_wheels()

    assert count == 1

    packages = repository.list_packages()

    assert len(packages) == 1
    assert packages[0]["name"] == "numpy"
    assert packages[0]["version"] == "2.2.6"
    assert packages[0]["path"].startswith("wheels/")
    assert len(packages[0]["sha256"]) == 64


def test_register_wheels_is_idempotent(repository):
    create_wheel(repository)

    first_count = repository.register_wheels()
    second_count = repository.register_wheels()

    assert first_count == 1
    assert second_count == 0
    assert len(repository.list_packages()) == 1


def test_search_packages(repository):
    create_wheel(repository)
    repository.register_wheels()

    results = repository.search_packages(name="numpy")

    assert len(results) == 1
    assert results[0]["name"] == "numpy"


def test_verify_package_success(repository):
    create_wheel(repository)
    repository.register_wheels()

    assert repository.verify_package(WHEEL_NAME) is True


def test_verify_package_detects_modified_file(repository):
    wheel_path = create_wheel(repository)
    repository.register_wheels()

    wheel_path.write_bytes(b"modified content")

    assert repository.verify_package(WHEEL_NAME) is False


def test_verify_all(repository):
    create_wheel(repository)
    repository.register_wheels()

    results = repository.verify_all()

    assert results[WHEEL_NAME] is True


def test_verify_unknown_package(repository):
    with pytest.raises(RepositoryError):
        repository.verify_package("unknown.whl")


def test_remove_package_metadata(repository):
    create_wheel(repository)
    repository.register_wheels()

    result = repository.remove_package(WHEEL_NAME)

    assert result is True
    assert repository.list_packages() == []

    # Removing metadata must not delete the actual wheel.
    assert (repository.wheels_path / WHEEL_NAME).exists()
