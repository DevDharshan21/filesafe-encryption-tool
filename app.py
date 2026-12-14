"""Local web interface for the file encryption project."""

import io
import sqlite3
import secrets
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

from flask import Flask, flash, redirect, render_template, request, send_file, url_for
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from crypto_utils import InvalidEncryptedFile, decrypt_bytes, encrypt_bytes


MAX_FILE_BYTES = 16 * 1024 * 1024
app = Flask(__name__)
app.secret_key = secrets.token_bytes(32)  # Ephemeral key for one-run flash messages.
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_BYTES + 1024 * 1024  # allow multipart form overhead
Path(app.instance_path).mkdir(parents=True, exist_ok=True)
DATABASE_PATH = Path(app.instance_path) / "filesafe.sqlite3"


@contextmanager
def database_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def ensure_database():
    if getattr(app, "_database_initialized", False):
        return
    with database_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username VARCHAR(100) NOT NULL UNIQUE,
                email VARCHAR(150),
                password_hash VARCHAR(255),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS file_operations (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                original_filename VARCHAR(255) NOT NULL,
                encrypted_filename VARCHAR(255) NOT NULL,
                operation_type VARCHAR(20) NOT NULL,
                file_size BIGINT NOT NULL,
                operation_status VARCHAR(30) NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS application_settings (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
                default_output_path TEXT,
                theme VARCHAR(20) NOT NULL DEFAULT 'dark',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        connection.execute(
            "INSERT OR IGNORE INTO users (id, username, created_at) VALUES (1, ?, ?)",
            ("Local user", now),
        )
        connection.execute(
            """INSERT OR IGNORE INTO application_settings
               (id, user_id, theme, created_at, updated_at) VALUES (1, 1, 'dark', ?, ?)""",
            (now, now),
        )
    app._database_initialized = True


@app.before_request
def initialize_database():
    ensure_database()


def record_operation(original_filename, output_filename, operation, size, status):
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with database_connection() as connection:
        connection.execute(
            """INSERT INTO file_operations
               (user_id, original_filename, encrypted_filename, operation_type,
                file_size, operation_status, created_at)
               VALUES (1, ?, ?, ?, ?, ?, ?)""",
            (original_filename, output_filename, operation.title(), size, status, now),
        )


def dashboard_data():
    with database_connection() as connection:
        totals = connection.execute(
            """SELECT
                 COUNT(*) AS total,
                 SUM(CASE WHEN operation_type = 'Encrypt' THEN 1 ELSE 0 END) AS encrypted,
                 SUM(CASE WHEN operation_type = 'Decrypt' THEN 1 ELSE 0 END) AS decrypted
               FROM file_operations WHERE operation_status = 'Success'"""
        ).fetchone()
        recent = connection.execute(
            "SELECT * FROM file_operations ORDER BY id DESC LIMIT 5"
        ).fetchall()
    return {
        "total": totals["total"] or 0,
        "encrypted": totals["encrypted"] or 0,
        "decrypted": totals["decrypted"] or 0,
        "recent": [dict(row) for row in recent],
    }


def output_name(upload_name: str, operation: str) -> str:
    safe_name = secure_filename(Path(upload_name).name) or "file"
    if operation == "encrypt":
        return f"{safe_name}.enc"
    if safe_name.lower().endswith(".enc"):
        safe_name = safe_name[:-4]
    return f"{safe_name or 'file'}.decrypted"


@app.get("/")
def index():
    return render_template(
        "index.html",
        max_file_mb=MAX_FILE_BYTES // (1024 * 1024),
        dashboard=dashboard_data(),
    )


@app.get("/history")
def history():
    with database_connection() as connection:
        rows = connection.execute("SELECT * FROM file_operations ORDER BY id DESC LIMIT 100").fetchall()
    return render_template("history.html", operations=[dict(row) for row in rows])


@app.post("/process")
def process_file():
    upload = request.files.get("file")
    operation = request.form.get("operation", "")
    password = request.form.get("password", "")

    if operation not in {"encrypt", "decrypt"}:
        flash("Choose Encrypt or Decrypt first.", "error")
        return redirect(url_for("index"))
    if upload is None or not upload.filename:
        flash("Choose a file to continue.", "error")
        return redirect(url_for("index"))
    if not password:
        flash("Enter the password you want to use.", "error")
        return redirect(url_for("index"))

    file_bytes = upload.read(MAX_FILE_BYTES + 1)
    if not file_bytes:
        record_operation(secure_filename(Path(upload.filename).name) or "file", "—", operation, 0, "Failed")
        flash("The selected file is empty.", "error")
        return redirect(url_for("index"))
    if len(file_bytes) > MAX_FILE_BYTES:
        flash(f"Files must be {MAX_FILE_BYTES // (1024 * 1024)} MB or smaller.", "error")
        return redirect(url_for("index"))

    try:
        if operation == "encrypt":
            result = encrypt_bytes(file_bytes, password)
        else:
            result = decrypt_bytes(file_bytes, password)
    except InvalidEncryptedFile as exc:
        record_operation(
            secure_filename(Path(upload.filename).name) or "file",
            "—",
            operation,
            len(file_bytes),
            "Failed",
        )
        flash(str(exc), "error")
        return redirect(url_for("index"))

    filename = output_name(upload.filename, operation)
    record_operation(
        secure_filename(Path(upload.filename).name) or "file",
        filename,
        operation,
        len(file_bytes),
        "Success",
    )
    return send_file(
        io.BytesIO(result),
        as_attachment=True,
        download_name=filename,
        mimetype="application/octet-stream",
    )


@app.errorhandler(RequestEntityTooLarge)
def too_large(_error):
    flash(f"The upload is too large. Files must be {MAX_FILE_BYTES // (1024 * 1024)} MB or smaller.", "error")
    return redirect(url_for("index")), 413


if __name__ == "__main__":
    # Keep the demo bound to this computer. Do not expose Flask's dev server publicly.
    app.run(host="127.0.0.1", port=5000, debug=False)

