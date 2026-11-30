import base64
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization, hashes

class RSACipher:
    def __init__(self):
        self.private_key = None
        self.public_key = None

    def load_private_key(self, private_key_pem: bytes):
        """加载私钥"""
        self.private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None
        )

    def load_public_key(self, public_key_pem: bytes):
        """加载公钥"""
        self.public_key = serialization.load_pem_public_key(public_key_pem)

    def encrypt(self, message: str) -> bytes:
        """加密消息"""
        if not self.public_key:
            raise ValueError("Public key is not loaded or generated.")
        encrypted = self.public_key.encrypt(
            message.encode(),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        # 使用 Base64 编码加密后的数据
        return base64.b64encode(encrypted).decode()

    def decrypt(self, message: bytes) -> str:
        """解密消息"""
        if not self.private_key:
            raise ValueError("Private key is not loaded or generated.")
        # 使用 Base64 解码
        encrypted_message = base64.b64decode(message)
        decrypted = self.private_key.decrypt(
            encrypted_message,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted.decode()
