from pyvault.cli import main


WHEEL_NAME = "numpy-2.2.6-cp312-cp312-macosx_14_0_arm64.whl"


def create_wheel(repository_path):
    wheels_path = repository_path / "wheels"
    wheels_path.mkdir(parents=True, exist_ok=True)

    wheel_path = wheels_path / WHEEL_NAME
    wheel_path.write_bytes(b"fake wheel content")

    return wheel_path


def test_cli_info(capsys):
    result = main(["info"])

    captured = capsys.readouterr()

    assert result == 0
    assert "PyVault" in captured.out


def test_cli_repository_init(tmp_path, capsys):
    repository_path = tmp_path / "repository"

    result = main([
        "repo",
        "init",
        "--path",
        str(repository_path),
    ])

    captured = capsys.readouterr()

    assert result == 0
    assert repository_path.exists()
    assert (repository_path / "manifest.json").exists()
    assert "Repository initialized" in captured.out


def test_cli_repository_scan(tmp_path, capsys):
    repository_path = tmp_path / "repository"
    create_wheel(repository_path)

    result = main([
        "repo",
        "scan",
        "--path",
        str(repository_path),
    ])

    captured = capsys.readouterr()

    assert result == 0
    assert "Registered 1 new package" in captured.out


def test_cli_repository_list(tmp_path, capsys):
    repository_path = tmp_path / "repository"
    create_wheel(repository_path)

    main(["repo", "scan", "--path", str(repository_path)])

    result = main([
        "repo",
        "list",
        "--path",
        str(repository_path),
    ])

    captured = capsys.readouterr()

    assert result == 0
    assert "numpy" in captured.out
    assert "2.2.6" in captured.out


def test_cli_repository_search(tmp_path, capsys):
    repository_path = tmp_path / "repository"
    create_wheel(repository_path)

    main(["repo", "scan", "--path", str(repository_path)])

    result = main([
        "repo",
        "search",
        "numpy",
        "--path",
        str(repository_path),
    ])

    captured = capsys.readouterr()

    assert result == 0
    assert "numpy" in captured.out


def test_cli_repository_verify(tmp_path, capsys):
    repository_path = tmp_path / "repository"
    create_wheel(repository_path)

    main(["repo", "scan", "--path", str(repository_path)])

    result = main([
        "repo",
        "verify",
        "--path",
        str(repository_path),
    ])

    captured = capsys.readouterr()

    assert result == 0
    assert "OK:" in captured.out


def test_cli_repository_verify_modified_wheel(tmp_path, capsys):
    repository_path = tmp_path / "repository"
    wheel_path = create_wheel(repository_path)

    main(["repo", "scan", "--path", str(repository_path)])

    wheel_path.write_bytes(b"modified content")

    result = main([
        "repo",
        "verify",
        "--path",
        str(repository_path),
    ])

    captured = capsys.readouterr()

    assert result == 1
    assert "FAILED:" in captured.out