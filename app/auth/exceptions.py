from typing import Any, Optional


class BaseExc(Exception):
    def __init__(self, detail: Optional[str] = None, code: Optional[int] = None):
        self.detail = detail
        self.code = code

    def __repr__(self) -> str:
        class_name = self.__class__.__name__
        return f"{class_name}(detail={self.detail!r}"


class UserAlreadyExist(BaseExc):
    def __init__(self, detail: Any | None = None, code: Any | None = None):
        super().__init__(detail=detail, code=code)


class IncorrectPassword(BaseExc):
    def __init__(self, detail: Any | None = None, code: Any | None = None):
        super().__init__(detail=detail, code=code)


class UserVerifyError(BaseExc):
    def __init__(self, detail: Any | None = None, code: Any | None = None):
        super().__init__(detail=detail, code=code)


class UserNotFoundError(BaseExc):
    def __init__(self, detail: Any | None = None, code: Any | None = None):
        super().__init__(detail=detail, code=code)
