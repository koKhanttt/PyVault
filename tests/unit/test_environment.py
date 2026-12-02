from pyvault.core.environment import Environment


def test_environment_detection():

    env = Environment.detect()

    assert env.os in ["windows", "macos", "linux"]

    assert env.python_version

    assert env.architecture

    assert env.python_abi
