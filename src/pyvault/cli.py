import argparse
from pyvault import __version__

def main():
    parser = argparse.ArgumentParser(
        prog="pyvault",
        description="Offline Python Package Manager"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"PyVault {__version__}"
    )

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("info")

    args = parser.parse_args()

    if args.command == "info":
        print("PyVault Offline Package Manager")
        print(f"Version: {__version__}")
        print("Status: Development")


if __name__ == "__main__":
    main()