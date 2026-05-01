from typing import Optional, Dict, Any


class AppException(Exception):
    status_code: int = 500
    message: str = 'An unexpected error occurred'
    
    def __init__(
        self,
        message: Optional[str] = None,
        status_code: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message or self.message
        self.status_code = status_code or self.status_code
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'error': self.__class__.__name__,
            'message': self.message,
            'status_code': self.status_code,
            'details': self.details,
        }
    
    def __str__(self) -> str:
        return f'{self.__class__.__name__}: {self.message} (status_code={self.status_code})'


class ValidationException(AppException):
    status_code: int = 400
    message: str = 'Validation error'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=400, details=details)


class NotFoundException(AppException):
    status_code: int = 404
    message: str = 'Resource not found'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=404, details=details)


class UnauthorizedException(AppException):
    status_code: int = 401
    message: str = 'Unauthorized access'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=401, details=details)


class ForbiddenException(AppException):
    status_code: int = 403
    message: str = 'Forbidden'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=403, details=details)


class DatabaseException(AppException):
    status_code: int = 500
    message: str = 'Database error occurred'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=500, details=details)


class ExternalAPIException(AppException):
    status_code: int = 503
    message: str = 'External API error'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=503, details=details)


class ImageProcessingException(AppException):
    status_code: int = 422
    message: str = 'Image processing error'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=422, details=details)


class FileUploadException(AppException):
    status_code: int = 400
    message: str = 'File upload error'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=400, details=details)


class ConfigurationException(AppException):
    status_code: int = 500
    message: str = 'Configuration error'
    
    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message=message, status_code=500, details=details)


def safe_exceptions() -> Dict[str, type]:
    return {
        'AppException': AppException,
        'ValidationException': ValidationException,
        'NotFoundException': NotFoundException,
        'UnauthorizedException': UnauthorizedException,
        'ForbiddenException': ForbiddenException,
        'DatabaseException': DatabaseException,
        'ExternalAPIException': ExternalAPIException,
        'ImageProcessingException': ImageProcessingException,
        'FileUploadException': FileUploadException,
        'ConfigurationException': ConfigurationException,
    }
