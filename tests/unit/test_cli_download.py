
from pathlib import Path
from types import SimpleNamespace

from pyvault import cli


def test_download_command_parser():
    parser = cli.create_parser()

    args = parser.parse_args([
        "repo",
        "download",
        "numpy==2.2.6",
        "pandas==2.2.3",
        "--os",
        "windows",
        "--arch",
        "x86_64",
        "--python",
        "3.12",
    ])

    assert args.command == "repo"
    assert args.repo_command == "download"
    assert args.packages == [
        "numpy==2.2.6",
        "pandas==2.2.3",
    ]
    assert args.target_os == "windows"
    assert args.architecture == "x86_64"
    assert args.python_version == "3.12"
    assert args.repository_path == "repository"

def test_download_command_uses_repository_service(monkeypatch, tmp_path):
    captured = {}

    class FakeRepositoryDownloadService:
        def __init__(self, repository_path):
            captured["repository_path"] = repository_path

        def download_and_register(
            self,
            packages,
            target,
            create_lock=False,
        ):
            captured["packages"] = packages
            captured["target"] = target
            captured["create_lock"] = create_lock

            return SimpleNamespace(
                count=2,
                registered_count=2,
                repository_path=Path(captured["repository_path"]),
                wheels=[
                    Path("numpy-2.2.6-cp312-cp312-win_amd64.whl"),
                    Path("pandas-2.2.3-cp312-cp312-win_amd64.whl"),
                ],
                checksums={
                    "numpy-2.2.6-cp312-cp312-win_amd64.whl": "a" * 64,
                    "pandas-2.2.3-cp312-cp312-win_amd64.whl": "b" * 64,
                },
                lock_path=None,
            )

    monkeypatch.setattr(
        cli,
        "RepositoryDownloadService",
        FakeRepositoryDownloadService,
    )

    result = cli.main([
        "repo",
        "download",
        "numpy==2.2.6",
        "pandas==2.2.3",
        "--os",
        "windows",
        "--arch",
        "x86_64",
        "--python",
        "3.12",
        "--path",
        str(tmp_path),
    ])

    assert result == 0
    assert captured["repository_path"] == str(tmp_path)
    assert captured["packages"] == [
        "numpy==2.2.6",
        "pandas==2.2.3",
    ]
    assert captured["target"].os == "windows"
    assert captured["target"].architecture == "x86_64"
    assert captured["target"].python_version == "3.12"
    assert captured["target"].os == "windows"


def test_download_command_rejects_invalid_target():
    result = cli.main([
        "repo",
        "download",
        "numpy",
        "--os",
        "windows",
        "--arch",
        "arm64",
        "--python",
        "3.12",
    ])

    assert result == 1