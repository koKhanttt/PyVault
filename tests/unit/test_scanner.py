from pyvault.repository.scanner import RepositoryScanner


def test_scanner_finds_wheel_files(tmp_path):

    wheel_name = "numpy-2.2.6-cp312-cp312-macosx_14_0_arm64.whl"

    wheel_path = tmp_path / wheel_name
    wheel_path.touch()

    scanner = RepositoryScanner(str(tmp_path))

    result = scanner.scan()

    assert len(result) == 1
    assert result[0]["name"] == "numpy"
    assert result[0]["version"] == "2.2.6"
    assert result[0]["filename"] == wheel_name


def test_scanner_finds_nested_wheel_files(tmp_path):

    nested_dir = tmp_path / "python312" / "macos" / "arm64"
    nested_dir.mkdir(parents=True)

    wheel_name = "pandas-2.2.3-cp312-cp312-macosx_14_0_arm64.whl"

    (nested_dir / wheel_name).touch()

    scanner = RepositoryScanner(str(tmp_path))

    result = scanner.scan()

    assert len(result) == 1
    assert result[0]["name"] == "pandas"


def test_scanner_skips_invalid_wheel(tmp_path):

    (tmp_path / "invalid_package.whl").touch()

    scanner = RepositoryScanner(str(tmp_path))

    result = scanner.scan()

    assert len(result) == 0