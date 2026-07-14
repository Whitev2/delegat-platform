import os
from typing import List, Union

from pydantic import BaseSettings, validator

# Read debug flag from the environment (default: disabled). Any of the common
# truthy strings enable it, everything else (including unset) keeps it off.
DEBUG_MODE = os.getenv("DEBUG_MODE", "false").strip().lower() in {"1", "true", "yes", "on"}


class Config(BaseSettings):
    # --- Datastores ---
    RedisUrl: str
    PostgresUrl: str

    api_max_workers: int = 4

    # --- Runtime ---
    DEBUG_MODE: bool = DEBUG_MODE

    # --- CORS ---
    # Comma-separated list of allowed origins. Defaults to a safe localhost
    # list instead of the "*" wildcard.
    CORS_ALLOW_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8080",
    ]

    @validator("CORS_ALLOW_ORIGINS", pre=True)
    def _split_origins(cls, value: Union[str, List[str]]) -> List[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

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

        @classmethod
        def parse_env_var(cls, field_name: str, raw_val: str):
            # pydantic v1 tries to JSON-decode env vars for complex types
            # (like List[str]) before validators run. Keep the raw string for
            # CORS_ALLOW_ORIGINS so the comma-separated form is supported.
            if field_name == "CORS_ALLOW_ORIGINS":
                return raw_val
            return cls.json_loads(raw_val)


config = Config()
