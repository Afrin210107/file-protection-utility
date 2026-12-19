"""File protection utility (skeleton). Complete the TODOs.
Usage:
    python protect.py encrypt <file>      -> writes <file>.enc
    python protect.py decrypt <file.enc>  -> writes <file> with ".dec" added before the extension
Requires: pip install cryptography
"""
import argparse
import hashlib
import sys
import base64
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from getpass import getpass
from pathlib import Path


SALT_SIZE = 16
ITERATIONS = 600_000


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def derive_key(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode()))

def encrypt_file(path):
    password = getpass("Enter password: ")
    if getpass("Confirm password: ") != password:
        sys.exit("Passwords do not match. Nothing was written.")
    if not password:
        sys.exit("Password cannot be empty. Nothing was written.")

    data = Path(path).read_bytes()
    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    token = Fernet(key).encrypt(data)

    out_path = Path(str(path) + ".enc")
    out_path.write_bytes(salt + token)
    print(f"Encrypted {path} -> {out_path}")

def decrypt_file(path):
    raw = Path(path).read_bytes()
    if len(raw) <= SALT_SIZE:
        sys.exit("This file is too short to be one made by this tool. Nothing was written.")
    salt, token = raw[:SALT_SIZE], raw[SALT_SIZE:]

    password = getpass("Enter password: ")
    key = derive_key(password, salt)

    try:
        data = Fernet(key).decrypt(token)
    except InvalidToken:
        sys.exit("Wrong password, or the file is damaged or was not made by this tool. Nothing was written.")

    original = Path(path)
    if original.suffix == ".enc":
        original = original.with_suffix("")  # sample_note.txt.enc -> sample_note.txt
    out_path = original.with_name(original.stem + ".dec" + original.suffix)
    out_path.write_bytes(data)
    print(f"Decrypted {path} -> {out_path}")

def main():
    parser = argparse.ArgumentParser(description="Encrypt or decrypt a file with a password.")
    parser.add_argument("command", choices=["encrypt", "decrypt", "hash"])
    parser.add_argument("file")
    args = parser.parse_args()
    if not Path(args.file).is_file():
        sys.exit(f"File not found: {args.file}")
    if args.command == "hash":
        print(sha256_of(args.file), args.file)
    elif args.command == "encrypt":
        encrypt_file(args.file)
    else:
        decrypt_file(args.file)


if __name__ == "__main__":
    main()
