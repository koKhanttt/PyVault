import argparse
from importlib.metadata import PackageNotFoundError, version

from pyvault.repository.manager import RepositoryManager, RepositoryError
from pyvault.repository.manifest import ManifestError


def get_version() -> str:
    try:
        return version("pyvault")
    except PackageNotFoundError:
        return "development"


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pyvault",
        description="PyVault - Offline Python Package Manager",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {get_version()}",
    )

    subparsers = parser.add_subparsers(dest="command")

    # General information
    subparsers.add_parser(
        "info",
        help="Show PyVault information",
    )

    # Repository commands
    repo_parser = subparsers.add_parser(
        "repo",
        help="Manage the local package repository",
    )

    repo_subparsers = repo_parser.add_subparsers(
        dest="repo_command",
        required=True,
    )

    # repo init
    init_parser = repo_subparsers.add_parser(
        "init",
        help="Initialize a repository",
    )
    init_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
    )

    # repo scan
    scan_parser = repo_subparsers.add_parser(
        "scan",
        help="Scan wheels and register them in the manifest",
    )
    scan_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
    )

    # repo list
    list_parser = repo_subparsers.add_parser(
        "list",
        help="List registered packages",
    )
    list_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
    )

    # repo search
    search_parser = repo_subparsers.add_parser(
        "search",
        help="Search for packages",
    )
    search_parser.add_argument(
        "name",
        help="Package name to search for",
    )
    search_parser.add_argument(
        "--version",
        dest="package_version",
        help="Filter by package version",
    )
    search_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
    )

    # repo verify
    verify_parser = repo_subparsers.add_parser(
        "verify",
        help="Verify package SHA256 integrity",
    )
    verify_parser.add_argument(
        "filename",
        nargs="?",
        help="Verify one wheel file (omit to verify all packages)",
    )
    verify_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
    )

    return parser


def print_packages(packages: list[dict]) -> None:
    if not packages:
        print("No packages found.")
        return

    print(f"{'PACKAGE':<25} {'VERSION':<15} FILENAME")
    print("-" * 85)

    for package in packages:
        print(
            f"{package['name']:<25} "
            f"{package['version']:<15} "
            f"{package['filename']}"
        )

    print(f"\nTotal: {len(packages)} package(s)")


def run_command(args: argparse.Namespace) -> int:
    if args.command == "info":
        print("PyVault - Offline Python Package Manager")
        print(f"Version: {get_version()}")
        return 0

    if args.command != "repo":
        return 0

    manager = RepositoryManager(args.repository_path)

    if args.repo_command == "init":
        print(f"Repository initialized: {manager.repository_path}")
        print(f"Manifest: {manager.manifest_path}")
        print(f"Wheels directory: {manager.wheels_path}")
        return 0

    if args.repo_command == "scan":
        count = manager.register_wheels()
        print(f"Scan completed. Registered {count} new package(s).")
        print(f"Total packages: {len(manager.list_packages())}")
        return 0

    if args.repo_command == "list":
        print_packages(manager.list_packages())
        return 0

    if args.repo_command == "search":
        packages = manager.search_packages(
            name=args.name,
            version=args.package_version,
        )
        print_packages(packages)
        return 0

    if args.repo_command == "verify":
        if args.filename:
            is_valid = manager.verify_package(args.filename)

            if is_valid:
                print(f"OK: {args.filename}")
                return 0

            print(f"FAILED: {args.filename}")
            return 1

        results = manager.verify_all()

        if not results:
            print("No packages to verify.")
            return 0

        failed_count = 0

        for filename, is_valid in results.items():
            if is_valid:
                print(f"OK: {filename}")
            else:
                print(f"FAILED: {filename}")
                failed_count += 1

        print(
            f"\nVerification completed: "
            f"{len(results) - failed_count} passed, "
            f"{failed_count} failed."
        )

        return 1 if failed_count else 0

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    try:
        return run_command(args)
    except (RepositoryError, ManifestError, OSError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())