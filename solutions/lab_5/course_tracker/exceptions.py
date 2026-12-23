"""Ошибки предметной области."""


class CourseError(Exception):
    """Базовая ошибка приложения."""


class ValidationError(CourseError):
    """Некорректные данные."""


class DuplicateError(ValidationError):
    """Повторный идентификатор."""


class NotFoundError(CourseError):
    """Объект не найден."""


class StorageError(CourseError):
    """Ошибка хранения."""
