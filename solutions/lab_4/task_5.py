from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime

from task_4 import Student, Submission


class CourseEvent(ABC):
    """Задаёт общий интерфейс события курса и время его создания."""

    def __init__(self) -> None:
        """Фиксирует время создания события."""
        self.created_at = datetime.now()

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Возвращает идентификатор студента события."""

    @abstractmethod
    def describe(self) -> str:
        """Формирует краткое описание события."""


class SubmissionEvent(CourseEvent):
    """Представляет сдачу лабораторной работы."""

    def __init__(self, submission: Submission) -> None:
        """Сохраняет попытку сдачи."""
        super().__init__()
        self.submission = submission

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор из попытки сдачи."""
        return self.submission.student_id

    def describe(self) -> str:
        """Возвращает номер работы, попытку и балл."""
        work = self.submission
        return f"{self.student_id} сдал {work.laboratory_id}, попытка {work.attempt}, балл {work.score:g}"


class AttendanceEvent(CourseEvent):
    """Представляет посещение занятия."""

    def __init__(self, student_id: str, lesson: str) -> None:
        """Сохраняет студента и название занятия."""
        super().__init__()
        self._student_id = student_id
        self.lesson = lesson

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор посетившего занятие студента."""
        return self._student_id

    def describe(self) -> str:
        """Формирует запись о посещении."""
        return f"{self.student_id} посетил занятие «{self.lesson}»"


class CommentEvent(CourseEvent):
    """Представляет текстовую обратную связь."""

    def __init__(self, student_id: str, text: str) -> None:
        """Сохраняет получателя и текст обратной связи."""
        super().__init__()
        self._student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор получателя обратной связи."""
        return self._student_id

    def describe(self) -> str:
        """Формирует запись с текстом обратной связи."""
        return f"Комментарий для {self.student_id} — {self.text}"


class DeadlineEvent(CourseEvent):
    """Представляет срок сдачи лабораторной работы."""

    def __init__(self, student_id: str, laboratory_id: str, deadline: str) -> None:
        """Сохраняет студента, работу и дату срока сдачи."""
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.deadline = deadline

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента, которому назначен срок."""
        return self._student_id

    def describe(self) -> str:
        """Формирует запись о сроке сдачи."""
        return f"Срок для {self.student_id} по {self.laboratory_id} — {self.deadline}"


class CourseJournal:
    """Хранит события курса и предоставляет выборки по ним."""

    def __init__(self) -> None:
        """Создаёт пустой журнал."""
        self._events: list[CourseEvent] = []

    def add_event(self, event: CourseEvent) -> None:
        """Добавляет событие в конец журнала."""
        self._events.append(event)

    def __len__(self) -> int:
        """Возвращает число событий."""
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        """Создаёт итератор по событиям в порядке добавления."""
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        """Возвращает событие по индексу или новый список по срезу."""
        return self._events[index]

    def __str__(self) -> str:
        """Возвращает краткую информацию о журнале."""
        return f"Журнал курса, событий: {len(self)}"

    def __repr__(self) -> str:
        """Возвращает имя класса и число событий."""
        return f"CourseJournal(count={len(self)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Выдаёт события одного студента."""
        for event in self:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[CourseEvent]) -> Iterator[CourseEvent]:
        """Выдаёт события указанного типа и его подклассов."""
        for event in self:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int]:
        """Возвращает число событий каждого конкретного типа."""
        counts: dict[str, int] = {}
        for event in self:
            kind = type(event).__name__
            counts[kind] = counts.get(kind, 0) + 1
        return counts


def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Формирует временную шкалу, вызывая describe() у каждого события."""
    lines = []
    for event in events:
        when = event.created_at.isoformat(sep=" ", timespec="seconds")
        lines.append(f"{when} {event.describe()}")
    return "\n".join(lines)


class ScoreView:
    """Предоставляет повторяемый ленивый обход баллов за сдачи."""

    def __init__(self, journal: CourseJournal) -> None:
        """Сохраняет ссылку на журнал."""
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        """Выдаёт баллы попыток сдачи из журнала."""
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.submission.score


class FilteredJournalView:
    """Предоставляет повторяемый ленивый обход событий по условию."""

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]) -> None:
        """Сохраняет журнал и функцию проверки события."""
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """Выдаёт события, для которых предикат возвращает True."""
        for event in self._journal:
            if self._predicate(event):
                yield event


def is_attendance(event: CourseEvent) -> bool:
    """Проверяет, является ли событие посещением занятия."""
    return isinstance(event, AttendanceEvent)


if __name__ == "__main__":
    students = [Student("s1", "Студент 1"), Student("s2", "Студент 2"), Student("s3", "Студент 3")]
    s1, s2, s3 = [student.student_id for student in students]
    print("Студенты", s1, s2, s3)

    journal = CourseJournal()
    for event in (
        AttendanceEvent(s1, "Итераторы"),
        AttendanceEvent(s2, "Итераторы"),
        AttendanceEvent(s3, "Итераторы"),
        SubmissionEvent(Submission(s1, "lab1", 1, 70.0)),
        CommentEvent(s1, "Проверь граничный случай"),
        SubmissionEvent(Submission(s1, "lab1", 2, 95.0)),
        SubmissionEvent(Submission(s2, "lab1", 1, 88.0)),
        SubmissionEvent(Submission(s3, "lab1", 1, 75.0)),
        CommentEvent(s2, "Попытка принята"),
        AttendanceEvent(s1, "Классы"),
        DeadlineEvent(s3, "lab2", "20.12.2026"),
    ):
        journal.add_event(event)

    print(journal)
    print(repr(journal))
    print("Первое", journal[0].describe())
    print("Срез", [event.describe() for event in journal[3:6]])
    print("События s1", [event.describe() for event in journal.events_for_student(s1)])
    print("Комментарии", [event.describe() for event in journal.events_by_type(CommentEvent)])
    print("Сводка", journal.summary())
    print(render_timeline(journal))

    score_view = ScoreView(journal)
    scores = list(score_view)
    print("Баллы", scores)
    print("Средний и максимум", sum(scores) / len(scores), max(scores))
    print("Баллы совпали", list(score_view) == scores)

    attendance = FilteredJournalView(journal, is_attendance)
    for_student = FilteredJournalView(journal, lambda event: event.student_id == s3)
    selected = list(for_student)
    print("Именованный фильтр", [event.describe() for event in attendance])
    print("Фильтр lambda", [event.describe() for event in selected])
    print("Фильтр повторяем", list(for_student) == selected)
