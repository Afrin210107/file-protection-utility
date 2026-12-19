# How the file protection works

## File layout
    [16 random bytes: salt][Fernet token]
- The salt is not secret. It makes the same password give a different key for every file.
- A Fernet token contains a version byte, a timestamp, a random IV, the AES-128-CBC ciphertext and an HMAC-SHA256
  tag. The tag means any change to the file, or a wrong key, is detected.

## From password to key
PBKDF2HMAC(algorithm=SHA256, length=32, salt=salt, iterations=600_000), then base64.urlsafe_b64encode(...) gives a
Fernet key. 600,000 iterations make every password guess slow for an attacker (this is the level OWASP recommends
for PBKDF2-HMAC-SHA256). The cryptography documentation has an official example of exactly this (link in README.txt).

## Decrypting
1. Read the file; the first 16 bytes are the salt, the rest is the token.
2. Derive the key from the typed password and that salt.
3. Fernet(key).decrypt(token). A wrong password raises cryptography.fernet.InvalidToken: catch it, print a clear
   message, and write NOTHING. Only open the output file after decryption has succeeded.

## Checking that files are identical
- Windows PowerShell: Get-FileHash .\sample_image.png -Algorithm SHA256
- Windows Command Prompt: certutil -hashfile sample_image.png SHA256
- macOS: shasum -a 256 sample_image.png
- Linux: sha256sum sample_image.png
- Python: hashlib.sha256(Path(p).read_bytes()).hexdigest()

## Rules
- Do not invent your own encryption, do not store the password or the key anywhere, and do not overwrite the
  original file until you have checked that decryption gives it back.
- Fernet reads the whole file into memory: fine for documents and images, not for very large videos.
