# PyVault

**Cross-Platform Offline Python Package Manager**

PyVault is a Python package management tool designed to download, organize, verify, and install Python packages offline.

It allows developers to prepare Python package repositories on a machine with internet access and transfer them to other computers for offline installation.

The primary use case is downloading Windows-compatible Python wheels from macOS and installing them on Windows computers without requiring an internet connection.

---

## 1. Project Goals

PyVault aims to:

- Download Python packages for different operating systems and architectures.
- Support Windows x64 and x86.
- Support macOS ARM64.
- Support Python 3.12, 3.13, and 3.14.
- Download package dependencies automatically.
- Store packages as `.whl` files.
- Generate repository manifests.
- Generate SHA256 checksums.
- Generate and verify lock files.
- Install packages from a local repository without internet access.
- Verify the target environment before installation.

## 2. Supported Environments

| Platform | Architecture | Python Versions |
|---|---|---|
| Windows | x86_64 | 3.12, 3.13, 3.14 |
| Windows | x86 | 3.12, 3.13, 3.14 |
| macOS | ARM64 | 3.12, 3.13, 3.14 |

**Important:** Package availability depends on whether the package publisher provides compatible wheels for the selected platform and Python version.

The current Windows Data Science repository has been prepared for Windows x64 and Python 3.12.

## 3. Project Structure

```text
PyVault/
│
├── src/
│   └── pyvault/
│       ├── core/
│       ├── downloader/
│       ├── installer/
│       ├── repository/
│       ├── utils/
│       ├── cli.py
│       └── __main__.py
│
├── tests/
│   └── unit/
│
├── repository/
│
├── repository-windows-datascience-cp312/
│   ├── wheels/
│   ├── manifest.json
│   ├── SHA256SUMS
│   └── pyvault.lock
│
├── dist/
│   ├── pyvault-0.1.0-py3-none-any.whl
│   └── PyVault-Windows-x64-Python312/
│
├── pyproject.toml
└── README.md
```

## 4. Requirements

### Development machine

- Python 3.12 or newer supported development version
- pip
- Internet connection for downloading packages
- macOS or another supported development environment

### Target Windows machine

- Windows 64-bit
- Python 3.12 64-bit
- pip
- No internet connection required after transferring the deployment files

## 5. Installation for Development

Clone the project:

```bash
git clone <YOUR_REPOSITORY_URL>
cd PyVault
```

Create a virtual environment:

```bash
python3.12 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install the project dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Run PyVault:

```bash
python -m pyvault --help
```

## 6. Download Packages for Windows

PyVault can download Windows-compatible wheels even when running on macOS.

### Example: Download for Windows x64, Python 3.12

```bash
python -m pyvault repo download \
  --os windows \
  --arch x86_64 \
  --python 3.12 \
  --path ./repository-windows-cp312 \
  numpy==2.2.6
```

PyVault downloads compatible wheels and their dependencies.

### Download from requirements.txt

Create a `requirements.txt` file:

```text
numpy==2.2.6
pandas==2.2.3
matplotlib==3.10.3
seaborn==0.13.2
scipy==1.15.3
sympy==1.14.0
scikit-learn==1.7.0
Pillow==11.3.0
```

Download all packages:

```bash
python -m pyvault repo download \
  --requirements requirements.txt \
  --os windows \
  --arch x86_64 \
  --python 3.12 \
  --path ./repository-windows-cp312 \
  --lock
```

The `--lock` option generates a `pyvault.lock` file.

### Other targets

Windows x86:

```bash
python -m pyvault repo download \
  --os windows \
  --arch x86 \
  --python 3.12 \
  --path ./repository-windows-x86-cp312 \
  numpy==2.2.6
```

macOS ARM64:

```bash
python -m pyvault repo download \
  --os macos \
  --arch arm64 \
  --python 3.12 \
  --path ./repository-macos-arm64-cp312 \
  numpy==2.2.6
```

## 7. Repository Management

### Initialize a repository

```bash
python -m pyvault repo init --path ./my-repository
```

### Scan a repository

```bash
python -m pyvault repo scan --path ./my-repository
```

### List packages

```bash
python -m pyvault repo list --path ./my-repository
```

### Search packages

```bash
python -m pyvault repo search numpy --path ./my-repository
```

### Verify repository integrity

```bash
python -m pyvault repo verify --path ./my-repository
```

### Verify lock file

```bash
python -m pyvault repo verify \
  --path ./my-repository \
  --lock
```

## 8. Understanding Repository Files

Each repository contains:

### wheels/

Contains downloaded Python wheel files.

Example:

```text
wheels/
├── numpy-2.2.6-cp312-cp312-win_amd64.whl
├── pandas-2.2.3-cp312-cp312-win_amd64.whl
└── ...
```

### manifest.json

Stores repository package metadata, including package information and wheel details.

### SHA256SUMS

Contains SHA256 checksums used to verify package integrity.

### pyvault.lock

Records the target environment, requirements, and selected wheel files with their checksums.

The lock file allows PyVault to verify that the required package files are available and have not been modified.

## 9. Build PyVault

Install build tools:

```bash
python -m pip install --upgrade build setuptools
```

Build the wheel:

```bash
python -m build --wheel
```

Expected output:

```text
dist/
└── pyvault-0.1.0-py3-none-any.whl
```

This wheel contains the PyVault application itself.

It is separate from the Data Science package repository.

## 10. Prepare the Windows Deployment Folder

The deployment folder should contain:

```text
PyVault-Windows-x64-Python312/
│
├── pyvault-0.1.0-py3-none-any.whl
│
└── repository/
    ├── wheels/
    ├── manifest.json
    ├── SHA256SUMS
    └── pyvault.lock
```

Copy the PyVault wheel:

```bash
cp dist/pyvault-0.1.0-py3-none-any.whl \
  ./dist/PyVault-Windows-x64-Python312/
```

The repository already contains the `packaging` dependency wheel.

Make sure the final deployment folder contains both the PyVault wheel and the complete repository.

## 11. Transfer to Windows

Copy the deployment folder to a USB drive.

For example:

```text
USB/
└── PyVault-Windows-x64-Python312/
```

Transfer the folder to the Windows computer.

No internet connection is needed for the installation steps below.

## 12. Install PyVault on Windows Offline

Open PowerShell inside the deployment folder.

Check Python:

```powershell
py -3.12 --version
```

Install PyVault from the local wheel repository:

```powershell
py -3.12 -m pip install `
  --no-index `
  --find-links .\repository\wheels `
  .\pyvault-0.1.0-py3-none-any.whl
```

This command:

- Installs PyVault from the local wheel.
- Finds its `packaging` dependency in the local repository.
- Does not access PyPI or the internet.

Verify PyVault:

```powershell
py -3.12 -m pyvault --help
```

## 13. Install Python Packages Offline

Run:

```powershell
py -3.12 -m pyvault install `
  --lock `
  --path .\repository
```

PyVault will:

1. Detect the current Windows environment.
2. Compare it with the lock file target.
3. Verify the required wheel files.
4. Verify SHA256 checksums.
5. Install packages using local wheel files.
6. Run `pip check`.
7. Report the installation result.

The installation uses pip's `--no-index` option, so it does not download packages from the internet.

## 14. Verify Installed Packages

Check installed packages:

```powershell
py -3.12 -m pip list
```

Check package dependencies:

```powershell
py -3.12 -m pip check
```

Test Python imports:

```powershell
py -3.12 -c "import numpy, pandas, scipy, sklearn, matplotlib, seaborn, sympy; print('All imports successful')"
```

Expected output:

```text
All imports successful
```

## 15. Automated Tests

Run the complete test suite:

```bash
pytest -v
```

Run a specific test:

```bash
pytest tests/unit/test_installer.py -v
```

The project has passed 102 unit tests in the current development state.

## 16. Current Project Status

| Component | Status |
|---|---|
| Project foundation | Completed |
| Environment detection | Completed |
| Repository management | Completed |
| Cross-platform wheel downloading | Implemented |
| Wheel compatibility selection | Implemented |
| SHA256 verification | Completed |
| Manifest management | Completed |
| Requirements parsing | Completed |
| Lock file generation | Completed |
| Lock file verification | Completed |
| Offline installer | Implemented |
| CLI integration | Completed |
| PyVault wheel build | Successful |
| Windows offline integration test | Pending |

### Current Windows Data Science Repository

Target: Windows x64, Python 3.12

Direct requirements: 8

Total wheel files: 21

Repository size: Approximately 98 MB

All 21 wheel files passed the current SHA256 verification.

**Note:** Unit tests and macOS-based compatibility checks do not replace testing on a real Windows computer. Actual Windows offline installation and import verification are still pending.

## 17. Important Notes

- A wheel must be compatible with the target operating system, architecture, and Python ABI.
- A macOS wheel cannot generally be installed on Windows.
- Windows x64 and Windows x86 repositories must be prepared separately.
- A successful download does not guarantee that every package will work on the target machine.
- PyVault's lock file verifies the selected files and their checksums; it does not independently prove that all package code works.
- Keep the repository files together when transferring them.
- Do not modify wheel files after generating the lock file unless the repository and lock file are regenerated.
- Use the same Python version and architecture specified by the lock file.

---

## License

MIT License

## Author

**Kuron Lab**

*Exploring Intelligence. Engineering the Future.*