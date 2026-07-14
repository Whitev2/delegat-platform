from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import EmailStr

from app.auth.current_user import user_data
from app.auth.crud import Auth
from app.auth.exceptions import UserAlreadyExist, UserVerifyError, UserNotFoundError, IncorrectPassword
from app.auth.oauth2 import JwtHandler, create_tokens
from app.auth.schemas import BaseAuthMessageSchema, CreateUserSchema, TokenSchema, ResetPasswordSchema, \
    RefreshTokenSchema, LoginSchema, ValidateUserSchema
from app.users.crud import UserCrud

router = APIRouter(
    tags=["User Authentication"]
)


@router.post("/{site_role}/signup", status_code=201, responses={201: {"model": BaseAuthMessageSchema,
                                                                      "description": "Successfully registered"},
                                                                409: {"model": BaseAuthMessageSchema,
                                                                      "description": "User already exist"}
                                                                })
async def signup(site_role: str, create_data: CreateUserSchema):
    auth = Auth(site_role)
    try:
        await auth.create(create_data)
        return JSONResponse(content="User successfully registered", status_code=201)
    except UserAlreadyExist as e:
        raise HTTPException(detail=e.detail, status_code=409)


@router.post("/{site_role}/signin", status_code=200, responses={200: {"model": TokenSchema,
                                                                      "description": "Successfully login"},
                                                                404: {"model": BaseAuthMessageSchema,
                                                                      "description": "User not found"},
                                                                401: {"model": BaseAuthMessageSchema,
                                                                      "description": "Incorrect password"},
                                                                403: {"model": BaseAuthMessageSchema,
                                                                      "description": "Bad email verification"}
                                                                })
async def signin(site_role: str, login_data: LoginSchema):
    auth = Auth(site_role)
    try:
        user_id = await auth.check_password(login=login_data.login, password=login_data.password)
        return await create_tokens(user_id=user_id, site_role=site_role)

    except UserNotFoundError as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except UserVerifyError as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_403_FORBIDDEN)
    except IncorrectPassword as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_401_UNAUTHORIZED)


@router.get("/{site_role}/reset-password/send-code/{email}", responses={200: {"model": BaseAuthMessageSchema,
                                                                              "description": "Successfully login"},
                                                                        404: {"model": BaseAuthMessageSchema,
                                                                              "description": "User not found"}})
async def send_reset_token_on_email(site_role: str, email: EmailStr):
    auth = Auth(site_role)
    try:
        await auth.send_reset_password_code(email=email)
    except UserNotFoundError as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    return 'OK'


@router.get("/{site_role}/verify-email/send-code/{email}")
async def send_verify_token_on_email(site_role: str, email: EmailStr):
    auth = Auth(site_role)
    await auth.send_verify_code_email(email=email)
    return 'OK'


@router.post("/{site_role}/verify-email")
async def verify_email(site_role: str, token: str):
    auth = Auth(site_role)
    await auth.verify_email(token)
    return 'OK'


@router.post("/{site_role}/reset-password", responses={200: {"model": BaseAuthMessageSchema,
                                                             "description": "Successfully login"},
                                                       404: {"model": BaseAuthMessageSchema,
                                                             "description": "User not found"}})
async def reset_password(site_role: str, reset_data: ResetPasswordSchema):
    auth = Auth(site_role)
    try:
        await auth.reset_password(token=reset_data.token, new_password=reset_data.new_password)
    except UserNotFoundError as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    return 'OK'


@router.post('/{site_role}/refresh', response_model=TokenSchema)
async def refresh_token(site_role: str, refresh: RefreshTokenSchema, user: ValidateUserSchema = Depends(user_data)):
    jwt = JwtHandler()
    user_crud = UserCrud(site_role)
    user_info = await user_crud.get_user(user.user_id)
    if user_info is None:
        raise HTTPException(detail=f"User <{user.user_id}> not found", status_code=status.HTTP_404_NOT_FOUND)

    return await jwt.refresh(refresh_data=refresh)


@router.post('/logout', status_code=status.HTTP_200_OK)
async def logout(refresh: RefreshTokenSchema, user: ValidateUserSchema = Depends(user_data)):
    return 'OK'
