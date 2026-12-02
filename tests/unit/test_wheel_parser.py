from pyvault.repository.wheel_parser import parse_wheel


def test_parse_wheel_filename():
    filename = "numpy-2.2.6-cp312-cp312-macosx_14_0_arm64.whl"

    result = parse_wheel(filename)

    assert result["name"] == "numpy"
    assert result["version"] == "2.2.6"
    assert "cp312-cp312-macosx_14_0_arm64" in result["tags"]


def test_parse_wheel_with_normalized_name():
    filename = "scikit_learn-1.7.0-cp312-cp312-macosx_14_0_arm64.whl"

    result = parse_wheel(filename)

    assert result["name"] == "scikit-learn"
    assert result["version"] == "1.7.0"


def test_parse_wheel_contains_build_information():
    filename = "example_package-1.0-2-cp312-cp312-macosx_14_0_arm64.whl"

    result = parse_wheel(filename)

    assert result["build"] == (2, "")