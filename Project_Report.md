# File Encryption and Decryption Tool

**Student:** N.Dev Dharshan 
**Course / class:** Cybersecurity
**Submission date:** 24-12-26
**Project type:** Individual 

## 1. Introduction

The File Encryption and Decryption Tool is a beginner-friendly cybersecurity project. It demonstrates how a password can be used to encrypt a file so that the file contents cannot be read without the matching password. The prototype is a local Flask web application written in Python.

## 2. Problem statement

Files can contain private or valuable information. A person may want to protect a file before storing or sharing it. This project provides a simple demonstration of password-based file encryption and decryption.

## 3. Objectives

- Encrypt a selected file using a password.
- Decrypt a supported encrypted file with the same password.
- Detect a wrong password or modified encrypted data and show a safe error.
- Provide a simple browser interface that runs on the local computer.
- Explain the encryption format and the limitations of the prototype.

## 4. Use case

1. A user opens the local application and selects **Encrypt**.
2. The user chooses a file, enters a strong password, and submits the form.
3. The application returns an encrypted `.enc` download.
4. Later, the user selects **Decrypt**, chooses that `.enc` file, and enters the same password.
5. The application returns the decrypted content as a `.decrypted` download.

## 5. Functional requirements

- The interface must offer encryption and decryption choices.
- The user must select a file and enter a password.
- The application must reject missing or empty files and requests larger than the 16 MB input limit.
- The application must return a downloadable output file.
- The application must reject unsupported encrypted files and failed authentication without returning partial plaintext.

## 5.1 Proposed application architecture

The HTML/CSS frontend provides file selection, password entry, encryption/decryption choices, and a dashboard. Flask receives and validates requests. The cryptography module performs the encryption or decryption. SQLite stores operation metadata and application settings. Authentication is optional and is not enabled in this single-user version.

## 5.2 Recommended technology stack

| Component | Technology used |
|---|---|
| Language | Python 3.14 |
| Backend | Flask |
| Frontend | HTML and custom CSS (the brief's Bootstrap recommendation was not needed for this interface) |
| Encryption | AES-256-GCM |
| Key derivation | PBKDF2-HMAC-SHA256 |
| Cryptography library | Python Cryptography |
| Database | SQLite using Python's built-in `sqlite3` module |

## 6. Database tables

The local database contains the three tables proposed in the brief. It uses a single local profile for relationships; the app does not provide login.

### 6.1 `users`

The table contains a local profile. Username, email, and password-hash fields are included for the optional account feature, but no account password is set or used in this version.

### 6.2 `file_operations`

This table records the input and output file names, operation type, file size, success/failure status, user relationship, and UTC timestamp. It never contains file contents, encryption passwords, or cryptographic keys.

### 6.3 `application_settings`

This table stores the local profile's theme and an optional default output path. The browser handles downloads, so this version leaves the output path unset.

### 6.4 Database relationship and security

One local profile is related to operation-history and settings rows. A fresh salt and nonce are generated for every encryption. The database contains only file metadata and activity history, not the contents of confidential files.

## 7. Impact on a student's resume

### 7.1 Technical impact

The project demonstrates Python web development, file handling, database-backed activity history, password-based key derivation, authenticated encryption, and security-focused error handling.

### 7.2 Related career areas

The experience is relevant to beginner projects in software development, application security, and cybersecurity. This project alone does not qualify someone for a professional security role.

### 7.3 Example resume description

“Built a local Flask application for password-based file encryption and decryption using AES-256-GCM and PBKDF2-HMAC-SHA256, with SQLite activity history and input validation.”

## 8. Skills learned

The project practices Python, Flask routes, HTML/CSS, multipart file uploads, SQLite, error handling, and documenting a small application.

### 8.1 Cybersecurity concepts covered

- Symmetric encryption and AES.
- Authenticated encryption and integrity checking with GCM.
- Password-based key derivation with PBKDF2-HMAC-SHA256.
- Salts and nonces, and why fresh random values are generated for each encryption.
- Secure handling of passwords and encrypted-file metadata.

## 9. Resources to complete the project

- [Flask Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [Flask file uploads](https://flask.palletsprojects.com/en/stable/patterns/fileuploads/)
- [Cryptography: authenticated encryption](https://cryptography.io/en/latest/hazmat/primitives/aead/)
- [Cryptography: key derivation functions](https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/)
- [Python `sqlite3` documentation](https://docs.python.org/3/library/sqlite3.html)

## 10. Step-by-step implementation and verification

1. Set up Python, VS Code, a virtual environment, and the required packages.
2. Learn the basics of AES-GCM, PBKDF2, keys, salts, and nonces.
3. Create the project modules, templates, and styles.
4. Implement file encryption with a new salt and nonce for every operation.
5. Implement authenticated decryption and safe errors.
6. Build the file-selection and password interface.
7. Add SQLite operation history and dashboard counts.
8. Connect Flask routes to the interface and cryptography functions.
9. Run security checks for supported files, wrong passwords, changed files, empty input, and file size limits.
10. Prepare the GitHub README, screenshots, and a short demonstration video.

## 11. Recommended development schedule

The project was completed in four phases: environment and cryptography fundamentals; encryption/decryption; frontend and database integration; then verification and documentation. The final publishing phase remains: capture screenshots, record the demo, and create the GitHub repository.

## 12. Future enhancements

- RSA-based key exchange.
- Optional account login and multiple user support.
- Cloud storage or file sharing for encrypted files.
- QR-based secure key sharing.
- Carefully designed chunked encryption for files larger than the current 16 MB limit.

## 13. Conclusion

The project now provides a local web workflow that encrypts and decrypts files, rejects incorrect or altered input, and displays a SQLite activity dashboard. The database does not store file contents or secrets. The application is an educational prototype limited to local use and files up to 16 MB.

## Verification results

The application was checked with a Flask smoke-check workflow after implementing the dashboard and SQLite history. TXT, PDF, and image samples completed round trips; checks also covered incorrect passwords, modified ciphertext, unsupported and empty files, empty passwords, repeated encryption, oversized files, and the dashboard/history pages. The student also ran a browser demonstration and opened the resulting decrypted README file.

| Check | Result |
|---|---|
| Encrypt/decrypt TXT, PDF, and image samples | Passed in smoke checks |
| Wrong password and modified ciphertext | Correctly rejected in smoke checks |
| Unsupported file, empty file, and empty password | Correctly handled in smoke checks |
| Re-encrypt same content | Produced different encrypted outputs |
| File larger than 16 MB | Rejected safely |
| Dashboard and SQLite history | Rendered and recorded success/failure events |
| Browser demonstration on README | Encrypted file downloaded; decrypted file downloaded and opened |
