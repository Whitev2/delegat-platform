from cryptography.fernet import Fernet
from passlib.context import CryptContext
from pydantic import BaseModel

from app.config import config

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class VerifyOut(BaseModel):
    email: str
    user_id: str
    site_role: str


class Security:

    @classmethod
    async def hash_password(cls, password: str) -> str:
        return pwd_context.hash(password)

    @classmethod
    async def verify_password(cls, password: str, hash_str: str) -> bool:
        return pwd_context.verify(password, hash_str)

    @classmethod
    async def encrypt_verification_code(cls, user_id: str, email: str, site_role: str):
        cipher = Fernet(str.encode(config.SECRET_VERIFICATION_EMAIL))
        encrypted_email = cipher.encrypt(str.encode(user_id + "|" + email + "|" + site_role))
        return encrypted_email.decode("UTF-8")

    @classmethod
    async def decrypt_verification_code(cls, encrypted_data: str) -> VerifyOut:
        cipher = Fernet(str.encode(config.SECRET_VERIFICATION_EMAIL))
        decrypted_email = cipher.decrypt(str.encode(encrypted_data))
        data = decrypted_email.decode("UTF-8")
        data_list = data.split("|")
        if len(data_list) != 3:
            raise ValueError
        return VerifyOut(user_id=data_list[0], email=data_list[1], site_role=data_list[2])


security = Security()
