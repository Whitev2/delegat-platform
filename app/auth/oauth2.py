import time
from datetime import timedelta, datetime

from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt
from jose.exceptions import JWTError
from starlette import status

from app.config import config
from app.auth.schemas import RefreshTokenSchema, TokenSchema


class JwtHandler:
    @classmethod
    def create_access_token(cls, uid: str, site_role: str,  exp_time: int = 0) -> str:
        """
        This function allows you to create a jwt token based on data
        uid: user_id
        data: data dictionary
        """

        now = datetime.utcnow()

        payload = {
            'iat': now,
            'nbf': now,
            'exp': now + timedelta(minutes=exp_time),
            'sub': uid,
            'type': 'access',
            'site_role': site_role
        }
        token = jwt.encode(payload, config.SECRET_ACCESS_KEY, algorithm=config.JWT_ALGORITHM)
        return token

    @classmethod
    def create_refresh_token(cls, uid: str, site_role: str, exp_time: int = 0) -> str:
        """
        This function allows you to create a jwt token based on data
        uid: user_id
        data: data dictionary
        """

        now = datetime.utcnow()

        payload = {
            'iat': now,
            'nbf': now,
            'exp': now + timedelta(minutes=exp_time),
            'sub': uid,
            'type': 'refresh',
            'site_role': site_role
        }
        token = jwt.encode(payload, config.SECRET_REFRESH_KEY, algorithm=config.JWT_ALGORITHM)
        return token

    @classmethod
    def decode_access_token(cls, token: str):
        """
        This function decrypts a jwt token
        token: jwt
        """
        try:
            encoded_jwt = jwt.decode(token, config.SECRET_ACCESS_KEY, config.JWT_ALGORITHM)
        except JWTError:
            return None
        return encoded_jwt

    @classmethod
    def decode_refresh_token(cls, token: str):
        """
        This function decrypts a jwt token
        token: jwt
        """
        try:
            encoded_jwt = jwt.decode(token, config.SECRET_REFRESH_KEY, config.JWT_ALGORITHM)
        except JWTError as e:
            return None
        return encoded_jwt

    @staticmethod
    async def create_centrifugo_access_token(user_id) -> str:
        """Токен для подключения юзера"""

        date = int(round(datetime.now().timestamp()))
        token = jwt.encode(
            {
                "sub": f"{user_id}",
                "user": user_id,
                "exp": date + 10000,
                "iat": date,
                "jti": f"{user_id}_unique-string-must-be-here_{int(time.time())}",
                "meta": {"roles": ["user"]},
            },
            key=config.SECRET_ACCESS_KEY,
        )

        return token

    @staticmethod
    async def create_centrifugo_sub_token(user_id, channel):
        date = int(round(datetime.now().timestamp()))
        token = jwt.encode({"sub": f"{user_id}",
                            "channel": f"private_chat:{channel}",
                            "exp": date + 10000,
                            "iat": date,
                            },
                           key=config.SECRET_ACCESS_KEY)

        return token

    @classmethod
    async def refresh(cls, refresh_data: RefreshTokenSchema):
        token_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        if refresh_data.refresh_token is None:
            raise token_error

        token_data = cls.decode_refresh_token(refresh_data.refresh_token)

        if token_data is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        if token_data.get('sub') is None:
            raise token_error

        site_role = token_data.get('site_role')
        if site_role is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        return await create_tokens(user_id=token_data.get('sub'), site_role=site_role, only_access=True)


async def create_tokens(user_id: str, site_role: str, only_access: bool = False) -> TokenSchema:
    authorize = JwtHandler()
    access_token = authorize.create_access_token(user_id, site_role, exp_time=config.ACCESS_TOKEN_EXPIRE_MINUTES)

    data = {'access_token': access_token,
            'access_time': config.ACCESS_TOKEN_EXPIRE_MINUTES,
            'refresh_token': '',
            'site_role': site_role}

    if not only_access:
        refresh_token = authorize.create_refresh_token(user_id, site_role, exp_time=config.REFRESH_TOKEN_EXPIRE_MINUTES)
        data.update({'refresh_token': refresh_token})
    return TokenSchema(**data)


class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBearer, self).__init__(auto_error=auto_error)

    async def __call__(self, request: Request):
        credentials: HTTPAuthorizationCredentials = await super(JWTBearer, self).__call__(request)

        if credentials:
            token = JwtHandler().decode_access_token(credentials.credentials)
            if token is None:
                return
            return credentials.credentials
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth token")
