"""Модели предметной области."""
from dataclasses import dataclass, field
from datetime import date, datetime
from math import isfinite

from .exceptions import ValidationError


@dataclass
class Student:
    student_id: str
    full_name: str
    group: str
    registered_at: date = field(default_factory=date.today)
    active: bool = True

    def __post_init__(self):
        if not isinstance(self.student_id, str) or not self.student_id or any(c.isspace() for c in self.student_id):
            raise ValidationError("Некорректный ID студента")
        if not isinstance(self.full_name, str) or not isinstance(self.group, str) or not self.group.strip():
            raise ValidationError("Имя и группа обязательны")
        self.full_name = self.full_name.strip()
        if not self.full_name:
            raise ValidationError("Имя не может быть пустым")


@dataclass
class Laboratory:
    laboratory_id: str
    title: str
    max_score: float
    deadline: date
    tags: set[str] = field(default_factory=set)
    description: str = ""

    def __post_init__(self):
        self.title = self.title.strip()
        if not self.laboratory_id.strip() or not self.title:
            raise ValidationError("ID и название обязательны")
        if not isfinite(self.max_score) or self.max_score <= 0:
            raise ValidationError("Максимальный балл должен быть положительным")
        self.tags = {tag.strip().casefold() for tag in self.tags if tag.strip()}


@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    submitted_at: datetime = field(default_factory=datetime.now)
    comment: str = ""
    status: str = "submitted"

    def __post_init__(self):
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValidationError("ID обязательны")
        if self.attempt < 1:
            raise ValidationError("Номер попытки должен быть положительным")
        if not isfinite(self.score) or self.score < 0:
            raise ValidationError("Некорректный балл")
        if self.status not in {"submitted", "accepted", "rejected"}:
            raise ValidationError("Некорректный статус")

    def validate_score(self, maximum: float) -> None:
        """Проверить балл относительно максимума конкретной работы."""
        if self.score > maximum:
            raise ValidationError(f"Балл должен быть от 0 до {maximum}")
