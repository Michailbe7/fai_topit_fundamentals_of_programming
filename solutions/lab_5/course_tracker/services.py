"""Курс, поиск, история и статистика."""
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from .models import Student, Laboratory, Submission
from .exceptions import ValidationError, DuplicateError, NotFoundError


@dataclass
class Course:
    students: dict[str, Student] = field(default_factory=dict)
    labs: dict[str, Laboratory] = field(default_factory=dict)
    submissions: dict[tuple[str, str], list[Submission]] = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self.students.values())

    def __contains__(self, student_id: str) -> bool:
        return student_id in self.students

    def __getitem__(self, student_id: str) -> Student:
        return self.student(student_id)

    def student(self, student_id: str) -> Student:
        if student_id not in self.students:
            raise NotFoundError(f"Студент {student_id} не найден")
        return self.students[student_id]

    def lab(self, lab_id: str) -> Laboratory:
        if lab_id not in self.labs:
            raise NotFoundError(f"Работа {lab_id} не найдена")
        return self.labs[lab_id]

    def add_student(self, student: Student) -> None:
        if student.student_id in self.students:
            raise DuplicateError("Студент с таким ID уже существует")
        self.students[student.student_id] = student

    def add_lab(self, lab: Laboratory) -> None:
        if lab.laboratory_id in self.labs:
            raise DuplicateError("Работа с таким ID уже существует")
        self.labs[lab.laboratory_id] = lab

    def set_active(self, student_id: str, active: bool) -> None:
        self.student(student_id).active = active

    def list_students(self, sort: str = "name") -> list[Student]:
        keys = {"name": lambda s: s.full_name.casefold(),
                "group": lambda s: s.group.casefold(),
                "id": lambda s: s.student_id}
        if sort not in keys:
            raise ValidationError("Сортировка: name, group, id")
        return sorted(self.students.values(), key=lambda s: (keys[sort](s), s.student_id))

    def search_students(self, query: str) -> list[Student]:
        q = query.casefold()
        return [s for s in self.list_students()
                if any(q in value.casefold() for value in (s.full_name, s.group, s.student_id))]

    def search_labs(self, query: str) -> list[Laboratory]:
        q = query.casefold()
        return [lab for lab in self.labs.values()
                if any(q in value.casefold() for value in (lab.title, lab.description, *lab.tags))]

    def submit(self, student_id: str, lab_id: str, score: float, comment: str = "",
               submitted_at: datetime | None = None, status: str = "submitted") -> Submission:
        if not self.student(student_id).active:
            raise ValidationError("Студент неактивен")
        lab = self.lab(lab_id)
        key = (student_id, lab_id)
        attempts = self.submissions.get(key, [])
        submission = Submission(student_id, lab_id, len(attempts) + 1, score,
                                submitted_at or datetime.now(), comment, status)
        submission.validate_score(lab.max_score)
        self.submissions.setdefault(key, []).append(submission)
        return submission

    def set_status(self, student_id: str, lab_id: str, attempt: int,
                   status: str, comment: str | None = None) -> None:
        self.student(student_id)
        self.lab(lab_id)
        attempts = self.submissions.get((student_id, lab_id), [])
        if not 1 <= attempt <= len(attempts):
            raise NotFoundError("Попытка не найдена")
        if status not in {"accepted", "rejected"}:
            raise ValidationError("Некорректный статус")
        attempts[attempt - 1].status = status
        if comment is not None:
            attempts[attempt - 1].comment = comment

    def iter_submissions(self, student_id: str | None = None,
                         lab_id: str | None = None) -> Iterator[Submission]:
        """Независимый ленивый обход истории."""
        for (sid, lid), attempts in self.submissions.items():
            if (student_id is None or sid == student_id) and (lab_id is None or lid == lab_id):
                yield from attempts

    def history(self, student_id: str) -> list[Submission]:
        self.student(student_id)
        return sorted(self.iter_submissions(student_id), key=lambda s: s.submitted_at)

    def best_score(self, student_id: str, lab_id: str) -> float | None:
        self.student(student_id)
        self.lab(lab_id)
        return max((s.score for s in self.submissions.get((student_id, lab_id), [])
                    if s.status == "accepted"), default=None)

    def average_score(self, student_id: str) -> float | None:
        self.student(student_id)
        scores = [s.score for s in self.iter_submissions(student_id) if s.status == "accepted"]
        return sum(scores) / len(scores) if scores else None

    def missing(self, student_id: str) -> list[str]:
        self.student(student_id)
        return [lid for lid in self.labs if self.best_score(student_id, lid) is None]

    def student_report(self, student_id: str) -> dict:
        student = self.student(student_id)
        best = {lid: self.best_score(student_id, lid) for lid in self.labs}
        completed = {lid: score for lid, score in best.items() if score is not None}
        total = sum(lab.max_score for lab in self.labs.values())
        earned = sum(completed.values())
        return {"id": student_id, "name": student.full_name, "group": student.group,
                "active": student.active, "attempts": sum(1 for _ in self.iter_submissions(student_id)),
                "completed": len(completed), "total_labs": len(self.labs),
                "best": completed, "average": self.average_score(student_id),
                "earned": earned, "maximum": total,
                "percent": earned / total * 100 if total else 0.0,
                "missing": [lid for lid in self.labs if lid not in completed]}

    def iter_reports(self) -> Iterator[dict]:
        for student in self:
            yield self.student_report(student.student_id)

    def group_report(self) -> dict:
        groups = {}
        for report in self.iter_reports():
            group = groups.setdefault(report["group"], {"students": 0, "attempts": 0,
                                                        "completed": 0, "percent": 0.0,
                                                        "best": None, "average": None,
                                                        "_sum": 0.0, "_count": 0})
            group["students"] += 1
            group["attempts"] += report["attempts"]
            group["completed"] += report["completed"]
            group["percent"] += report["percent"]
            for attempt in self.iter_submissions(report["id"]):
                if attempt.status == "accepted":
                    group["_sum"] += attempt.score
                    group["_count"] += 1
                    group["best"] = attempt.score if group["best"] is None else max(group["best"], attempt.score)
        for group in groups.values():
            group["percent"] /= group["students"]
            count = group.pop("_count")
            total = group.pop("_sum")
            group["average"] = total / count if count else None
        return groups

    def lab_report(self, lab_id: str) -> dict:
        lab = self.lab(lab_id)
        attempts = list(self.iter_submissions(lab_id=lab_id))
        scores = [s.score for s in attempts if s.status == "accepted"]
        distribution = {"0–49%": 0, "50–69%": 0, "70–89%": 0, "90–100%": 0}
        for score in scores:
            p = score / lab.max_score * 100
            key = "0–49%" if p < 50 else "50–69%" if p < 70 else "70–89%" if p < 90 else "90–100%"
            distribution[key] += 1
        return {"lab": lab_id, "attempts": len(attempts), "best": max(scores, default=None),
                "average": sum(scores) / len(scores) if scores else None,
                "completed": sum(self.best_score(sid, lab_id) is not None for sid in self.students),
                "distribution": distribution}

    def top(self, count: int) -> list[dict]:
        if count <= 0:
            raise ValidationError("Количество должно быть положительным")
        rows = sorted((r for r in self.iter_reports() if r["active"]),
                      key=lambda r: (-r["earned"], r["id"]))
        if count >= len(rows):
            return rows
        threshold = rows[count - 1]["earned"]
        return [row for row in rows if row["earned"] >= threshold]
