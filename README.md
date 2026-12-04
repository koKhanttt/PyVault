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
- Generate and verify SHA256 checksums.
- Generate and verify lock files.
- Install packages from a local repository without internet access.
- Verify the target environment before installation.
- Support USB-based offline deployment.

---

## 2. Supported Environments

| Platform | Architecture | Python Versions |
|---|---|---|
| Windows | x86_64 | 3.12, 3.13, 3.14 |
| Windows | x86 | 3.12, 3.13, 3.14 |
| macOS | ARM64 | 3.12, 3.13, 3.14 |

**Important:** Package availability depends on whether the package publisher provides compatible wheels for the selected platform, architecture, and Python version.

The current Windows Data Science repository has been prepared for:

- Operating System: Windows
- Architecture: x86_64
- Python: 3.12
- Python Implementation: CPython

---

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
│   └── pyvault.lock
│
├── dist/
│   ├── pyvault-0.1.0-py3-none-any.whl
│   │
│   ├── PyVault-Windows-x64-Python312/
│   │   ├── wheels/
│   │   ├── manifest.json
│   │   ├── pyvault.lock
│   │   ├── pyvault-0.1.0-py3-none-any.whl
│   │   └── run-pyvault.bat
│   │
│   └── PyVault-Windows-x64-Python312.zip
│
├── pyproject.toml
└── README.md
```

The deployment folder contains the PyVault application wheel, package repository, lock file, manifest, and Windows launcher.

---

## 4. Requirements

### Development machine

- Python 3.12 or another supported development version.
- pip.
- Internet connection for downloading packages.
- macOS or another supported development environment.
- `build` and `setuptools` for building the PyVault wheel.

### Target Windows machine

- Windows 64-bit.
- Python 3.12 64-bit.
- pip.
- Python Launcher (`py` command), as used by the supplied Windows launcher.

An internet connection is not required for the offline installation after all required files have been transferred.

**Important:** Python itself must already be installed on the Windows computer. The current deployment bundle does not include a Python runtime.

---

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

Install project dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Run PyVault:

```bash
python -m pyvault --help
```

Build dependencies:

```bash
python -m pip install --upgrade build setuptools
```

---

## 6. Download Packages for Windows

PyVault can download Windows-compatible wheels even when running on macOS.

### Windows x64, Python 3.12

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

---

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

### Verify lock file and its wheel checksums

```bash
python -m pyvault repo verify \
  --path ./my-repository \
  --lock
```

The lock verification checks the existence and SHA256 integrity of the wheel files recorded in `pyvault.lock`.

---

## 8. Understanding Repository Files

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

Stores repository package metadata, including package and wheel information.

### pyvault.lock

Records:

- Target operating system.
- Target architecture.
- Python version.
- Python implementation.
- Direct requirements.
- Selected wheel files.
- SHA256 checksums.

The lock file allows PyVault to verify that the required wheel files are available and have not been modified.

**Note:** The current deployment folder uses `pyvault.lock` for its verified wheel checksums. A separate `SHA256SUMS` file is not currently included in the generated deployment bundle.

---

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

It is a pure Python wheel and is platform-independent.

It is separate from the Data Science package repository.

---

## 10. Prepare the Windows Deployment Folder

The current deployment folder has this structure:

```text
PyVault-Windows-x64-Python312/
│
├── pyvault-0.1.0-py3-none-any.whl
├── manifest.json
├── pyvault.lock
├── run-pyvault.bat
│
└── wheels/
    ├── numpy-...
    ├── pandas-...
    ├── packaging-...
    └── ...
```

Copy the PyVault application wheel:

```bash
cp dist/pyvault-0.1.0-py3-none-any.whl \
  dist/PyVault-Windows-x64-Python312/
```

The `wheels/` directory contains the package dependencies required by PyVault and the selected Data Science packages.

Verify the deployment repository:

```bash
python -m pyvault repo verify \
  --path ./dist/PyVault-Windows-x64-Python312
```

Verify the lock file:

```bash
python -m pyvault repo verify \
  --path ./dist/PyVault-Windows-x64-Python312 \
  --lock
```

---

## 11. Create a USB Deployment ZIP

Create a ZIP archive:

```bash
zip -r -X \
  dist/PyVault-Windows-x64-Python312.zip \
  dist/PyVault-Windows-x64-Python312
```

Test archive integrity:

```bash
unzip -t dist/PyVault-Windows-x64-Python312.zip
```

Check archive size:

```bash
ls -lh dist/PyVault-Windows-x64-Python312.zip
```

The current deployment ZIP is approximately 97 MB.

---

## 12. Transfer to Windows

Copy the ZIP file to a USB drive.

Example:

```text
USB/
└── PyVault-Windows-x64-Python312.zip
```

Transfer the ZIP to the Windows computer and extract it.

The extracted folder should contain:

```text
PyVault-Windows-x64-Python312/
├── pyvault-0.1.0-py3-none-any.whl
├── manifest.json
├── pyvault.lock
├── run-pyvault.bat
└── wheels/
```

Keep all files and directories together.

---

## 13. Install PyVault on Windows Offline

### Step 1: Check Python

Open PowerShell:

```powershell
py -3.12 --version
```

Expected:

```text
Python 3.12.x
```

The target must be Windows x64 with Python 3.12 64-bit.

### Step 2: Install PyVault manually

If you want to install PyVault manually:

```powershell
py -3.12 -m pip install `
  --no-index `
  --find-links .\wheels `
  .\pyvault-0.1.0-py3-none-any.whl
```

This command:

- Installs PyVault from the local wheel.
- Finds its `packaging>=24.0` dependency in the local wheels directory.
- Does not access PyPI or the internet.

Verify the installation:

```powershell
py -3.12 -m pyvault --help
```

### Step 3: Install packages offline

```powershell
py -3.12 -m pyvault install `
  --lock `
  --path .
```

PyVault will:

1. Detect the current Windows environment.
2. Compare it with the lock file target.
3. Verify the required wheel files.
4. Verify SHA256 checksums.
5. Install packages using local wheel files.
6. Run `pip check`.
7. Report the installation result.

The installer uses pip's `--no-index` option, so it does not download packages from the internet.

---

## 14. Automatic Installation with run-pyvault.bat

The deployment folder includes:

```text
run-pyvault.bat
```

This launcher automates the offline installation process.

### How to use it

1. Extract the deployment ZIP.
2. Open the extracted folder.
3. Double-click `run-pyvault.bat`.
4. The launcher checks whether Python 3.12 is available.
5. It installs or updates PyVault using the local wheel repository.
6. It runs the PyVault offline installer.
7. It displays the installation result.

The launcher uses the local repository and does not require internet access.

**Important:**

- Python 3.12 must already be installed.
- The Python Launcher (`py`) must be available.
- The current launcher uses `pip install --user` to install PyVault.
- Windows execution has not yet been tested on a real Windows machine.

---

## 15. Verify Installed Packages

Check installed packages:

```powershell
py -3.12 -m pip list
```

Check package dependencies:

```powershell
py -3.12 -m pip check
```

Test imports:

```powershell
py -3.12 -c "import numpy, pandas, scipy, sklearn, matplotlib, seaborn, sympy; print('All imports successful')"
```

Expected output:

```text
All imports successful
```

---

## 16. Automated Tests

Run the complete test suite:

```bash
pytest -v
```

Run a specific test:

```bash
pytest tests/unit/test_installer.py -v
```

The current project has passed 102 unit tests.

These tests cover the implemented repository, downloader, lock file, verification, installer, and CLI functionality.

---

## 17. Current Project Status

| Component | Status |
|---|---|
| Project foundation | Completed |
| Environment detection | Completed |
| Repository management | Completed |
| Cross-platform wheel downloading | Implemented |
| Wheel compatibility selection | Implemented |
| Requirements parsing | Completed |
| Manifest management | Completed |
| Lock file generation | Completed |
| Lock file verification | Completed |
| SHA256 verification | Completed |
| Offline installer | Implemented |
| CLI integration | Completed |
| PyVault wheel build | Successful |
| Windows deployment folder | Prepared |
| Windows launcher | Created |
| ZIP archive integrity | Verified |
| Windows offline integration test | Pending |

### Current Windows Data Science Repository

| Item | Value |
|---|---|
| Target OS | Windows |
| Architecture | x86_64 |
| Python | 3.12 |
| Direct requirements | 8 |
| Total wheel files | 21 |
| Repository size | Approximately 98 MB |
| Deployment ZIP | Approximately 97 MB |
| Lock verification | 21 passed, 0 failed |
| Repository verification | 21 passed, 0 failed |

**Testing limitation:** The current repository has been downloaded, inspected, and checksum-verified on macOS. These checks do not replace an actual Windows installation test.

The Windows offline installation, package imports, and `.bat` launcher execution must still be tested on a real Windows x64 computer.

---

## 18. Important Notes

- A wheel must be compatible with the target operating system, architecture, and Python ABI.
- A macOS wheel cannot generally be installed on Windows.
- Windows x64 and Windows x86 repositories must be prepared separately.
- A successful download does not guarantee that every package will work on the target machine.
- PyVault's lock file verifies the selected files and their checksums; it does not independently prove that all package code works.
- Keep the repository files together when transferring them.
- Do not modify wheel files after generating the lock file unless the repository and lock file are regenerated.
- Use the same Python version and architecture specified by the lock file.
- Python itself is not bundled with the current deployment ZIP.
- The current deployment is designed for Windows x64 and Python 3.12.

---

## License

MIT License

## Author

**Kuron Lab**

*Exploring Intelligence. Engineering the Future.*