import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import base64

class AESCipher:
    def __init__(self):
        self.backend = default_backend()
        self.salt_size = 16
        self.iv_size = 12 # GCM recommended IV size
        self.key_size = 32 # 256 bits
        self.iterations = 100000

    def _derive_key(self, passphrase: str, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.key_size,
            salt=salt,
            iterations=self.iterations,
            backend=self.backend
        )
        return kdf.derive(passphrase.encode())

    def encrypt(self, data: bytes, passphrase: str) -> bytes:
        salt = os.urandom(self.salt_size)
        key = self._derive_key(passphrase, salt)
        iv = os.urandom(self.iv_size)
        
        cipher = Cipher(algorithms.AES(key), modes.GCM(iv), backend=self.backend)
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data) + encryptor.finalize()
        
        # Structure: Salt (16) + IV (12) + Tag (16) + Ciphertext
        return salt + iv + encryptor.tag + ciphertext

    def decrypt(self, data: bytes, passphrase: str) -> bytes:
        if len(data) < self.salt_size + self.iv_size + 16:
            raise ValueError("Data too short to contain valid encrypted payload")
            
        salt = data[:self.salt_size]
        iv = data[self.salt_size : self.salt_size + self.iv_size]
        tag = data[self.salt_size + self.iv_size : self.salt_size + self.iv_size + 16]
        ciphertext = data[self.salt_size + self.iv_size + 16:]
        
        key = self._derive_key(passphrase, salt)
        
        cipher = Cipher(algorithms.AES(key), modes.GCM(iv, tag), backend=self.backend)
        decryptor = cipher.decryptor()
        return decryptor.update(ciphertext) + decryptor.finalize()
