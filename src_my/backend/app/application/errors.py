class ApplicationError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundError(ApplicationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=404)


class ForbiddenError(ApplicationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=403)


class ConflictError(ApplicationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409)


class ServiceUnavailableError(ApplicationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=503)
