"""Small, versioned file format for the File Encryption and Decryption Tool."""

import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


MAGIC = b"FET1"
SALT_LENGTH = 16
NONCE_LENGTH = 12
KEY_LENGTH = 32  # 256-bit AES key
PBKDF2_ITERATIONS = 1_200_000


class InvalidEncryptedFile(ValueError):
    """Raised when a file is not a supported encrypted project file."""


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LENGTH,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_bytes(plaintext: bytes, password: str) -> bytes:
    """Return MAGIC + salt + nonce + authenticated ciphertext."""
    salt = os.urandom(SALT_LENGTH)
    nonce = os.urandom(NONCE_LENGTH)
    key = _derive_key(password, salt)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, MAGIC)
    return MAGIC + salt + nonce + ciphertext


def decrypt_bytes(encrypted: bytes, password: str) -> bytes:
    """Decrypt a file created by encrypt_bytes or raise a safe error."""
    header_length = len(MAGIC) + SALT_LENGTH + NONCE_LENGTH
    if len(encrypted) < header_length + 16 or not encrypted.startswith(MAGIC):
        raise InvalidEncryptedFile("This file is not a supported encrypted file.")

    salt_start = len(MAGIC)
    nonce_start = salt_start + SALT_LENGTH
    ciphertext_start = nonce_start + NONCE_LENGTH
    salt = encrypted[salt_start:nonce_start]
    nonce = encrypted[nonce_start:ciphertext_start]
    ciphertext = encrypted[ciphertext_start:]

    try:
        key = _derive_key(password, salt)
        return AESGCM(key).decrypt(nonce, ciphertext, MAGIC)
    except InvalidTag as exc:
        raise InvalidEncryptedFile(
            "Decryption failed. Check the password and make sure the file was not changed."
        ) from exc

