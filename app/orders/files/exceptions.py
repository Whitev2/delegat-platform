from typing import Any, Optional


class BaseExc(Exception):
    def __init__(self, detail: Optional[str] = None):
        self.detail = detail

    def __repr__(self) -> str:
        class_name = self.__class__.__name__
        return f"{class_name}(detail={self.detail!r})"

class FileNotFound(BaseExc):
    def __init__(self, detail: Any | None = None):
        super().__init__(detail=detail)


class FileDownloadError(BaseExc):
    def __init__(self, detail: Any | None = None):
        super().__init__(detail=detail)


class FileUploadError(BaseExc):
    def __init__(self, detail: Any | None = None):
        super().__init__(detail=detail)


class AccessDenied(BaseExc):
    def __init__(self, detail: Any | None = None):
        super().__init__(detail=detail)

