from pydantic import BaseSettings

DEBUG_MODE = True


class Config(BaseSettings):
    # --- Datastores ---
    RedisUrl: str
    PostgresUrl: str

    api_max_workers: int = 4

    # --- JWT / auth ---
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    REFRESH_TOKEN_EXPIRE_MINUTES: int

    JWT_ALGORITHM: str
    SECRET_ACCESS_KEY: str
    SECRET_REFRESH_KEY: str

    SECRET_RESET_PASSWORD: str
    SECRET_VERIFICATION_EMAIL: str
    RESET_PASSWORD_EXPIRE_MINUTES: int
    VERIFY_EMAIL_EXPIRE_MINUTES: int

    # --- Frontend links (used in transactional emails) ---
    FRONTEND_URL: str
    FRONTEND_VERIFY_EMAIL_URL: str
    FRONTEND_RESET_PASSWORD_URL: str

    # --- Centrifugo (real-time) ---
    SOCKET_URL: str
    SOCKET_KEY: str

    # --- Bootstrap admin account ---
    ADMIN_LOGIN: str
    ADMIN_PASSWORD: str

    # --- Transactional email (SMTP) ---
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int
    MAIL_SERVER: str

    # --- Object storage (S3) ---
    S3_ACCESS_KEY: str
    S3_ACCESS_SECRET: str
    S3_BUCKET_NAME: str = "delegat-bucket"
    S3_REGION: str = "us-east-1"

    # --- DaData (company/bank lookup by INN/BIC) ---
    DADATA_TOKEN: str
    DADATA_SECRET: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


config = Config()
