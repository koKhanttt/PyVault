from pathlib import Path

from pyvault.repository.wheel_parser import parse_wheel


class RepositoryScanner:

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path)

    def scan(self):

        packages = []

        for wheel in self.repository_path.rglob("*.whl"):

            try:
                metadata = parse_wheel(wheel.name)

                metadata["filename"] = wheel.name
                metadata["path"] = str(wheel)

                packages.append(metadata)

            except Exception as error:
                print(f"Skipping {wheel.name}: {error}")

        return packages
