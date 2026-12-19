# File Protection Utility

A small Python program that locks a file with a password and unlocks it again later.
It uses the `cryptography` library (I did not invent my own encryption).

## How it works

- **Password to key:** the password is turned into a key with PBKDF2 (SHA-256, 600,000
  iterations). The many repeats make password guessing slow for attackers.
- **Salt:** 16 random bytes are mixed in, so the same password gives a different key for every
  file. The salt is not secret, so it is saved at the start of the encrypted file.
- **Encryption:** Fernet encrypts the file and adds a signature, so a wrong password or a
  changed file is detected.
- **File layout:** `[16 bytes salt][encrypted data]`
- **Wrong password:** the program prints a clear message and creates **no** output file.
- **No secrets in the code:** the password is typed at a hidden prompt and never saved. The
  original file is never overwritten.

## How to run

```
pip install cryptography

python protect.py encrypt <file>        # creates <file>.enc
python protect.py decrypt <file>.enc    # creates <file> with ".dec" before the extension
python protect.py hash <file>           # prints the SHA-256 hash
```

Example:

```
python protect.py encrypt test_files/sample_image.png
python protect.py decrypt test_files/sample_image.png.enc
python protect.py hash test_files/sample_image.dec.png
```

## Hash comparison

A SHA-256 hash is a fingerprint of a file. If the original and the decrypted file have the
same hash, they are identical.

| File | Hash before | Hash after decrypting | Same? |
|------|-------------|-----------------------|-------|
| sample_note.txt | `951e6ff89c3a788cf72dd4903096b336c884f0ffe18d76a80f904ea455c920b1` | `951e6ff89c3a788cf72dd4903096b336c884f0ffe18d76a80f904ea455c920b1` | Yes |
| sample_image.png | `cbaa544c1a4a8c1d98b076bbe3b93249f78d235f04bbf9fc965ad2f86351f241` | `cbaa544c1a4a8c1d98b076bbe3b93249f78d235f04bbf9fc965ad2f86351f241` | Yes |
| sample_table.csv | `e574ed4048df9c03d0c07c92b5169f1e92a640650dc61965fdfeea1a408f79b1` | `e574ed4048df9c03d0c07c92b5169f1e92a640650dc61965fdfeea1a408f79b1` | Yes |

The image and CSV also match `test_files/SHA256SUMS.txt`.

**Note:** `SHA256SUMS.txt` lists `38e9a28d...` for `sample_note.txt`, but the note in the same
download hashes to `951e6ff8...` (checked with Windows `Get-FileHash` too). The supplied
checksum seems to be wrong, so I compared the decrypted note with the original file's hash.

## Wrong password test

I encrypted a file with one password and tried to decrypt it with another:

```
Wrong password, or the file is damaged or was not made by this tool. Nothing was written.
```

No output file was created.

## Good to know

- Fernet loads the whole file into memory, so it is not meant for very large files.
- If you forget the password, the file cannot be recovered.
- Only the sample files in `test_files/` are included. No private files or real passwords.