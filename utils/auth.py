
import hashlib
import hmac
import secrets

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()

    return password_hash, salt

def verify_password(password, stored_hash, salt):
    new_hash, _ = hash_password(password, salt)

    return hmac.compare_digest(new_hash, stored_hash)
