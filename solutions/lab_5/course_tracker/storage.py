"""Сериализация, атомарное сохранение и транзакции."""
import csv
import json
import os
import tempfile
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from .exceptions import CourseError, StorageError, ValidationError
from .models import Student, Laboratory, Submission
from .services import Course


def encode(course: Course) -> dict:
    students = [dict(asdict(s), registered_at=s.registered_at.isoformat()) for s in course]
    labs = [dict(asdict(l), deadline=l.deadline.isoformat(), tags=sorted(l.tags))
            for l in course.labs.values()]
    submissions = [dict(asdict(s), submitted_at=s.submitted_at.isoformat())
                   for s in course.iter_submissions()]
    return {"students": students, "labs": labs, "submissions": submissions}


def decode(data: dict) -> Course:
    course = Course()
    for row in data["students"]:
        course.add_student(Student(**dict(row, registered_at=date.fromisoformat(row["registered_at"]))))
    for row in data["labs"]:
        course.add_lab(Laboratory(**dict(row, deadline=date.fromisoformat(row["deadline"]),
                                        tags=set(row["tags"]))))
    for row in data["submissions"]:
        s = Submission(**dict(row, submitted_at=datetime.fromisoformat(row["submitted_at"])))
        course.student(s.student_id)
        s.validate_score(course.lab(s.laboratory_id).max_score)
        attempts = course.submissions.setdefault((s.student_id, s.laboratory_id), [])
        if s.attempt != len(attempts) + 1:
            raise ValidationError("Нарушена нумерация попыток")
        attempts.append(s)
    return course


def write_json(path: Path, data: dict) -> None:
    """Записать временный файл рядом с целевым, затем заменить целевой."""
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         delete=False) as file:
            temporary = Path(file.name)
            json.dump(data, file, ensure_ascii=False, indent=2, allow_nan=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    except (OSError, ValueError, TypeError) as error:
        raise StorageError(f"Ошибка записи: {error}") from error
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def load(path: Path) -> Course:
    try:
        with path.open(encoding="utf-8") as file:
            return decode(json.load(file))
    except FileNotFoundError:
        return Course()
    except (OSError, ValueError, TypeError, KeyError, CourseError) as error:
        raise StorageError(f"Ошибка загрузки: {error}") from error


def save(course: Course, path: Path) -> None:
    write_json(path, encode(course))


class State:
    """Текущее состояние, история изменений и отдельный снимок."""

    def __init__(self, course: Course):
        self.course = course
        self.undo_stack: list[Course] = []
        self.snapshot: Course | None = None

    @contextmanager
    def transaction(self):
        before = deepcopy(self.course)
        try:
            yield self.course
        except BaseException:
            self.course = before
            raise
        else:
            if self.course != before:
                self.undo_stack.append(before)

    def undo(self) -> None:
        if not self.undo_stack:
            raise ValidationError("Нет изменений для отмены")
        self.course = self.undo_stack.pop()

    def create_snapshot(self) -> None:
        self.snapshot = deepcopy(self.course)

    def restore_snapshot(self) -> None:
        if self.snapshot is None:
            raise ValidationError("Снимок не создан")
        with self.transaction():
            self.course = deepcopy(self.snapshot)


def import_csv(course: Course, kind: str, path: Path) -> tuple[int, list[str]]:
    """Ошибочные строки отклоняются независимо."""
    if kind not in {"students", "submissions"}:
        raise ValidationError("Импорт: students или submissions")
    accepted, errors = 0, []
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            for number, row in enumerate(csv.DictReader(file), start=2):
                try:
                    if kind == "students":
                        course.add_student(Student(row["student_id"], row["full_name"], row["group"]))
                    else:
                        timestamp = row.get("submitted_at")
                        course.submit(row["student_id"], row["laboratory_id"], float(row["score"]),
                                      row.get("comment") or "",
                                      datetime.fromisoformat(timestamp) if timestamp else None,
                                      row.get("status") or "submitted")
                    accepted += 1
                except (CourseError, ValueError, TypeError, KeyError, AttributeError) as error:
                    errors.append(f"Строка {number}: {error}")
    except OSError as error:
        raise StorageError(str(error)) from error
    return accepted, errors


def export_reports(course: Course, kind: str, path: Path) -> None:
    if kind == "json":
        write_json(path, {"students": list(course.iter_reports()), "groups": course.group_report(),
                          "labs": [course.lab_report(lid) for lid in course.labs]})
    elif kind == "csv":
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            fields = ["id", "name", "group", "active", "attempts", "completed",
                      "total_labs", "best", "average", "earned", "maximum", "percent", "missing"]
            with path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                for row in course.iter_reports():
                    row["best"] = json.dumps(row["best"], ensure_ascii=False)
                    row["missing"] = json.dumps(row["missing"], ensure_ascii=False)
                    writer.writerow(row)
        except OSError as error:
            raise StorageError(str(error)) from error
    else:
        raise ValidationError("Экспорт: json или csv")
