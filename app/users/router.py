from fastapi import APIRouter, status, Depends, HTTPException, UploadFile, File
from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.users.crud import UserCrud
from app.users.exceptions import UserNotFoundError, BadUpdateData, UserAlreadyExist, AvatarNotFound
from app.users.schemas import UserResponseSchema, BaseUserMessageSchema, UpdateUserSchema
from app.utils.role_from_uid import site_role_from_uid

router = APIRouter(
    tags=["user api"]
)


@router.get("/user", response_model=UserResponseSchema, responses={200: {"model": UserResponseSchema,
                                                                         "description": "success"},
                                                                   404: {"model": BaseUserMessageSchema,
                                                                         "description": "not found"}
                                                                   })
async def get_user(user: ValidateUserSchema = Depends(user_data)):
    """
    получение информации о пользователе
    """
    user_service = UserCrud(user.site_role)
    try:
        return await user_service.get_user(login=user.user_id)
    except UserNotFoundError as e:
        raise HTTPException(detail=e.detail, status_code=status.http_404_not_found)


@router.get("/user-active")
async def get_user_active(email: str, phone: str, site_role: str = "provider"):
    """
    вернет true если пользователь существует
    """
    user_service = UserCrud(site_role)
    return await user_service.check_active_user(email, phone)


@router.put("/user/update", response_model=UserResponseSchema, responses={200: {"model": UserResponseSchema,
                                                                                "description": "success"},
                                                                          404: {"model": BaseUserMessageSchema,
                                                                                "description": "not found"},
                                                                          409: {"model": BaseUserMessageSchema,
                                                                                "description": "user already exist"}
                                                                          })
async def update_user(update_data: UpdateUserSchema, user: ValidateUserSchema = Depends(user_data)):
    """
    обновление пользователя
    """
    user_service = UserCrud(user.site_role)

    try:
        response = await user_service.update(user.user_id, update_data)
        return response
    except UserNotFoundError as e:
        raise HTTPException(detail=e.detail, status_code=status.http_404_not_found)
    except BadUpdateData as e:
        raise HTTPException(detail=e.detail, status_code=status.http_204_no_content)
    except UserAlreadyExist as e:
        raise HTTPException(detail=e.detail, status_code=status.http_409_conflict)


@router.get("/user/{user_id}", response_model=UserResponseSchema, responses={200: {"model": UserResponseSchema,
                                                                                   "description": "success"},
                                                                             404: {"model": BaseUserMessageSchema,
                                                                                   "description": "not found"},
                                                                             500: {"model": BaseUserMessageSchema,
                                                                                   "description": "server error"}
                                                                             })
async def get_user_by_id(user_id: str):
    """
    получить информацию о пользователе по id
    """
    role = await site_role_from_uid(user_id)
    user_service = UserCrud(role)
    try:
        response = await user_service.get_user(login=user_id)
        return response
    except UserNotFoundError as e:
        raise HTTPException(detail=e.detail, status_code=status.http_404_not_found)


@router.post("/user/upload-user-pic")
async def upload_user_picture(file: UploadFile = File(...), user: ValidateUserSchema = Depends(user_data)):
    """
    загрузить изображение профиля пользователя
    """
    user_service = UserCrud(user.site_role)
    await user_service.upload_avatar(file=file, user_id=user.user_id)
    return 'ok'


@router.get("/me/picture", responses={200: {
    "description": "successfully"},
    404: {"model": BaseUserMessageSchema,
          "description": "avatar not found"},
    500: {"model": BaseUserMessageSchema,
          "description": "server error"}
})
async def get_user_picture(size: int = 40, user: ValidateUserSchema = Depends(user_data)):
    """
    получить изображение пользователя

    sizes - [40, 160, 640]
    """
    if size not in [40, 160, 640]:
        raise Exception()

    user_crud: UserCrud = UserCrud(user.site_role)
    try:
        user_img = await user_crud.get_user_pic(user.user_id)
    except (AvatarNotFound, UserNotFoundError) as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)

    user_img = user_img.format(size=str(size))
    return user_img


@router.get("/user/{user_id}/picture", responses={200: {
    "description": "successfully"},
    404: {"model": BaseUserMessageSchema,
          "description": "avatar not found"},
    500: {"model": BaseUserMessageSchema,
          "description": "server error"}
})
async def get_user_pic_by_id(user_id: str, size: int = 40):
    """
    получить изображение пользователя по user_id

    sizes - [40, 160, 640]


    """

    if size not in [40, 160, 640]:
        raise Exception()

    role = await site_role_from_uid(user_id)

    user_crud: UserCrud = UserCrud(role)
    try:
        user_img = await user_crud.get_user_pic(user_id)
    except (AvatarNotFound, UserNotFoundError) as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)

    user_img = user_img.format(size=str(size))
    return user_img
