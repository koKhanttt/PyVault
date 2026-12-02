
import platform
import sys
import sysconfig

from dataclasses import dataclass


@dataclass(frozen=True)
class Environment:
    os: str
    python_version: str
    python_major: int
    python_minor: int
    architecture: str
    python_abi: str
    implementation: str

    @classmethod
    def detect(cls):

        system = platform.system().lower()

        if system == "darwin":
            os_name = "macos"
        elif system == "windows":
            os_name = "windows"
        elif system == "linux":
            os_name = "linux"
        else:
            os_name = "unknown"

        machine = platform.machine().lower()

        architecture_map = {
            "arm64": "arm64",
            "aarch64": "arm64",
            "x86_64": "x86_64",
            "amd64": "x86_64",
            "i386": "x86",
            "i686": "x86",
            "x86": "x86",
        }

        architecture = architecture_map.get(
            machine,
            machine
        )

        version = sys.version_info

        implementation = sys.implementation.name

        abi = sysconfig.get_config_var("SOABI")

        if implementation == "cpython":
            python_abi = f"cp{version.major}{version.minor}"
        else:
            python_abi = abi or implementation

        return cls(
            os=os_name,
            python_version=platform.python_version(),
            python_major=version.major,
            python_minor=version.minor,
            architecture=architecture,
            python_abi=python_abi,
            implementation=implementation
        )
