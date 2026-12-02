
import argparse
from importlib.metadata import PackageNotFoundError, version

from pyvault.repository.manager import RepositoryManager, RepositoryError
from pyvault.repository.manifest import ManifestError

from pyvault.downloader.targets import DownloadTarget, TargetError
from pyvault.downloader.downloader import DownloadError
from pyvault.downloader.download_manager import DownloadManagerError
from pyvault.downloader.repository_service import RepositoryDownloadService
from pyvault.downloader.requirements import load_requirements
from pyvault.repository.lockfile import LockFileError
from pyvault.repository.lockfile_verifier import LockFileVerifier
from pyvault.installer.installer import Installer, InstallerError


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

        # Install packages from a lock file
    install_parser = subparsers.add_parser(
        "install",
        help="Install packages from an offline repository",
    )

    install_parser.add_argument(
        "--lock",
        action="store_true",
        required=True,
        help="Install packages defined in pyvault.lock",
    )

    install_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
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
    verify_parser.add_argument(
        "--lock",
        action="store_true",
        help="Verify wheel files against pyvault.lock",
    )

    # repo download
    download_parser = repo_subparsers.add_parser(
        "download",
        help="Download packages for a target platform",
    )
    download_parser.add_argument(
        "packages",
        nargs="*",
        help="Package specifications, e.g. numpy==2.2.6",
    )

    download_parser.add_argument(
        "--requirements",
        dest="requirements_file",
        help="Path to a requirements file",
    )
    download_parser.add_argument(
        "--os",
        required=True,
        dest="target_os",
        choices=["windows", "macos"],
        help="Target operating system",
    )
    download_parser.add_argument(
        "--arch",
        required=True,
        dest="architecture",
        choices=["x86_64", "x86", "arm64"],
        help="Target architecture",
    )
    download_parser.add_argument(
        "--python",
        required=True,
        dest="python_version",
        choices=["3.12", "3.13", "3.14"],
        help="Target Python version",
    )
    download_parser.add_argument(
        "--path",
        default="repository",
        dest="repository_path",
        help="Repository directory (default: repository)",
    )
    download_parser.add_argument(
        "--lock",
        action="store_true",
        help="Generate pyvault.lock after downloading",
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


def run_download_command(args: argparse.Namespace) -> int:
    packages = list(args.packages)

    # Load packages from requirements file.
    if args.requirements_file:
        file_packages = load_requirements(args.requirements_file)
        packages.extend(file_packages)

    # Remove duplicates while preserving order.
    packages = list(dict.fromkeys(packages))

    if not packages:
        raise ValueError(
            "Provide package specifications or a requirements file."
        )

    target = DownloadTarget.create(
        os_name=args.target_os,
        architecture=args.architecture,
        python_version=args.python_version,
    )

    service = RepositoryDownloadService(
        repository_path=args.repository_path,
    )

    print("Starting package download...")
    print(f"Target OS: {target.os}")
    print(f"Architecture: {target.architecture}")
    print(f"Python: {target.python_version}")
    print(f"Packages requested: {len(packages)}")

    if args.requirements_file:
        print(f"Requirements file: {args.requirements_file}")

    print()

    result = service.download_and_register(
        packages=packages,
        target=target,
        create_lock=args.lock,
    )

    if result.lock_path:
        print(f"Lock file: {result.lock_path}")

    print("Download completed successfully.")
    print(f"Downloaded wheels: {result.count}")
    print(f"Newly registered packages: {result.registered_count}")
    print(f"Repository: {result.repository_path}")

    print("\nDownloaded files:")
    for wheel in result.wheels:
        print(f"  - {wheel.name}")

    print("\nSHA256 checksums:")
    for filename, checksum in result.checksums.items():
        print(f"  {filename}: {checksum}")

    return 0

def run_install_command(args: argparse.Namespace) -> int:
    installer = Installer(
        repository_path=args.repository_path,
    )

    print("Starting offline installation...")
    print(f"Repository: {args.repository_path}")
    print()

    count = installer.install()

    print(f"Installed packages: {count}")

    return 0

def run_command(args: argparse.Namespace) -> int:
    if args.command == "info":
        print("PyVault - Offline Python Package Manager")
        print(f"Version: {get_version()}")
        return 0

    if args.command == "install":
        return run_install_command(args)

    if args.command != "repo":
        return 0

    if args.repo_command == "download":
        return run_download_command(args)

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

        # Verify against lock file.
        if args.lock:
            if args.filename:
                raise ValueError(
                    "Cannot specify a filename when using --lock."
                )

            verifier = LockFileVerifier(
                repository_path=args.repository_path,
            )

            results = verifier.verify()

            print("Lock file: pyvault.lock\n")

            failed_count = 0

            for result in results:
                if result.passed:
                    print(f"OK: {result.filename}")
                else:
                    print(
                        f"FAILED: {result.filename} "
                        f"- {result.message}"
                    )
                    failed_count += 1

            print(
                f"\nVerification completed: "
                f"{len(results) - failed_count} passed, "
                f"{failed_count} failed."
            )

            return 1 if failed_count else 0

        # Existing single-wheel verification.
        if args.filename:
            is_valid = manager.verify_package(args.filename)

            if is_valid:
                print(f"OK: {args.filename}")
                return 0

            print(f"FAILED: {args.filename}")
            return 1

        # Existing repository-wide verification.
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
    except (
        RepositoryError,
        ManifestError,
        LockFileError,
        InstallerError,
        DownloadError,
        DownloadManagerError,
        TargetError,
        ValueError,
        OSError,
    ) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
