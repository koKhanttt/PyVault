import json
import pytest

from pyvault.repository.manifest import (
    Manifest,
    ManifestError
)


@pytest.fixture
def manifest(tmp_path):
    path = tmp_path / "manifest.json"

    instance = Manifest(str(path))
    instance.create()

    return instance


def sample_package():
    return {
        "name": "numpy",
        "version": "2.2.6",
        "filename": "numpy-2.2.6-cp312-cp312-macosx_14_0_arm64.whl",
        "sha256": "a" * 64,
        "python_version": "3.12",
        "os": "macos",
        "architecture": "arm64"
    }


def test_create_manifest(manifest):
    assert manifest.manifest_path.exists()

    data = json.loads(
        manifest.manifest_path.read_text()
    )

    assert data["schema_version"] == "1.0"
    assert data["packages"] == []


def test_add_package(manifest):
    package = sample_package()

    manifest.add_package(package)

    assert len(manifest.list_packages()) == 1
    assert manifest.list_packages()[0]["name"] == "numpy"


def test_find_package(manifest):
    manifest.add_package(sample_package())

    result = manifest.find_package(
        "numpy",
        version="2.2.6"
    )

    assert len(result) == 1


def test_remove_package(manifest):
    package = sample_package()
    manifest.add_package(package)

    result = manifest.remove_package(
        package["filename"]
    )

    assert result is True
    assert manifest.list_packages() == []


def test_remove_nonexistent_package(manifest):
    result = manifest.remove_package("missing.whl")

    assert result is False


def test_load_manifest(tmp_path):
    path = tmp_path / "manifest.json"

    original = Manifest(str(path))
    original.create()
    original.add_package(sample_package())

    loaded = Manifest(str(path)).load()

    assert len(loaded.list_packages()) == 1


def test_load_invalid_json(tmp_path):
    path = tmp_path / "manifest.json"
    path.write_text("{invalid json")

    instance = Manifest(str(path))

    with pytest.raises(ManifestError):
        instance.load()


def test_add_duplicate_package(manifest):
    package = sample_package()

    manifest.add_package(package)

    with pytest.raises(ManifestError):
        manifest.add_package(package)
