# File Encryption and Decryption Tool

A beginner-friendly, local Flask project for encrypting and decrypting files with a password.

## Problem statement

Files stored or shared without encryption may be read by unintended people. This project demonstrates how password-based encryption can protect the confidentiality and integrity of a file.

## Features

- AES-256-GCM authenticated encryption.
- PBKDF2-HMAC-SHA256 password-based key derivation with a fresh random salt for every file.
- Random 12-byte nonce and a versioned `FET1` file header.
- Wrong passwords and modified ciphertext fail authentication.
- Files are not saved to a persistent upload folder; the app processes each request and returns a download.
- 16 MB input limit; no login is needed for this single-user version.
- Dashboard cards and a recent-activity list backed by a local SQLite database.
- Flask binds to `127.0.0.1` so the demo is available on this computer only.

## Technology stack

- Python 3.10 or later
- Flask
- HTML and custom CSS
- AES-256-GCM from Python Cryptography
- PBKDF2-HMAC-SHA256 password-based key derivation
- SQLite using Python's built-in `sqlite3` module

## Project structure

```text
file-encryption-tool/
├── app.py                 # Flask routes, database, dashboard
├── crypto_utils.py        # AES-GCM encryption and decryption
├── requirements.txt       # Python packages
├── templates/
│   ├── index.html         # Main page and dashboard
│   └── history.html       # Full operation history
├── static/style.css       # Page styles
└── Project_Report.md      # Project write-up
```

## Run on Windows

Open PowerShell in this folder and run:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks environment activation, use the environment's Python directly:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open <http://127.0.0.1:5000> in your browser. Stop the local server with Ctrl+C.

## Use it

1. Select **Encrypt**, choose a small non-sensitive test file, enter a strong password, and process it.
2. Keep the downloaded `.enc` file and remember the password. The app cannot recover a forgotten password.
3. Select **Decrypt**, choose that `.enc` file, enter the same password, and process it.
4. Compare the recovered file with the original.

## Screenshots and demonstration

Before submitting the repository, add a screenshot of the dashboard and a short screen recording showing one encryption and decryption round trip. Do not show or record the password you type.

## Future enhancements

- Optional account login and multiple-user support.
- RSA-based key exchange, encrypted cloud storage, or secure file sharing.
- Carefully designed chunked encryption for files larger than the current 16 MB limit.

## Format and design

The encrypted output is `FET1 || 16-byte salt || 12-byte nonce || AES-GCM ciphertext and tag`. PBKDF2 derives a 32-byte AES key from the entered password and salt. The header marker is authenticated as associated data. The salt and nonce are not secret; the password is never stored in a database or log. Flask may temporarily spool large multipart request bodies while handling an upload, but this app does not keep a persistent upload copy.

SQLite (using Python's built-in `sqlite3`) stores operation type, input/output file names, file size, status, and timestamp. It also creates an application-settings row and a single local profile for relationships. It does not store file contents, encryption passwords, or keys. The `.gitignore` file excludes the local virtual environment, generated database, and Python cache files from GitHub.

The app is an educational local demo, not a reviewed production security product. The Flask development server is not intended for public deployment. Do not expose it to the internet or use this demo for high-risk data.

## Suggested project report sections

1. Introduction and problem statement
2. Objectives and use cases
3. Functional requirements and architecture
4. Technology stack
5. Encryption format and database decision
6. Implementation steps
7. Security considerations and limitations
8. Demonstration and results
9. Skills learned and future enhancements
10. Conclusion and references

## Official references

- [Flask Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [Flask file uploads](https://flask.palletsprojects.com/en/stable/patterns/fileuploads/)
- [Cryptography: authenticated encryption](https://cryptography.io/en/latest/hazmat/primitives/aead/)
- [Cryptography: key derivation functions](https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/)

