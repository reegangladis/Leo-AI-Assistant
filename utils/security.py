import os
from cryptography.fernet import Fernet

class TokenSecurity:
    """Secures sensitive OAuth tokens stored on disk using Fernet encryption."""
    
    KEY_FILE = os.path.join("credentials", "secret.key")

    @classmethod
    def _get_or_create_key(cls) -> bytes:
        """Retrieves key from disk or creates a new one if not present."""
        if not os.path.exists(cls.KEY_FILE):
            os.makedirs(os.path.dirname(cls.KEY_FILE), exist_ok=True)
            key = Fernet.generate_key()
            with open(cls.KEY_FILE, "wb") as f:
                f.write(key)
        else:
            with open(cls.KEY_FILE, "rb") as f:
                key = f.read()
        return key

    @classmethod
    def encrypt_data(cls, raw_data: str) -> bytes:
        """Encrypts raw text strings."""
        if not raw_data:
            return b""
        key = cls._get_or_create_key()
        fernet = Fernet(key)
        return fernet.encrypt(raw_data.encode("utf-8"))

    @classmethod
    def decrypt_data(cls, encrypted_bytes: bytes) -> str:
        """Decrypts encrypted bytes back to string."""
        if not encrypted_bytes:
            return ""
        key = cls._get_or_create_key()
        fernet = Fernet(key)
        try:
            return fernet.decrypt(encrypted_bytes).decode("utf-8")
        except Exception:
            # Return raw decode if not encrypted/mismatched
            return encrypted_bytes.decode("utf-8")

    @classmethod
    def secure_token_file(cls, filepath: str):
        """Encrypts a token file on disk in place."""
        if not os.path.exists(filepath):
            return
        with open(filepath, "r", encoding="utf-8") as f:
            data = f.read()
        # If already starts with Fernet signature, skip
        if data.startswith("gAAAAA"):
            return
        encrypted = cls.encrypt_data(data)
        with open(filepath, "wb") as f:
            f.write(encrypted)

    @classmethod
    def read_secure_token_file(cls, filepath: str) -> str:
        """Decrypts and returns token file contents from disk."""
        if not os.path.exists(filepath):
            return ""
        with open(filepath, "rb") as f:
            content = f.read()
        # Check if contents look like Fernet encrypted data
        if content.startswith(b"gAAAAA"):
            return cls.decrypt_data(content)
        return content.decode("utf-8")
