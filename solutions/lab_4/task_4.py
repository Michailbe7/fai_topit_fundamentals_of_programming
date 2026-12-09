from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
    """Хранит данные одной попытки сдачи."""

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверяет идентификаторы, номер попытки и результат."""
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValueError("Идентификаторы должны быть непустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not 0 <= self.score <= 100:
            raise ValueError("Балл должен быть от 0 до 100")


class Student:
    """Хранит имя студента и его попытки сдачи."""

    def __init__(self, student_id: str, name: str) -> None:
        """Создаёт студента с непустыми идентификатором и именем."""
        if not self.is_valid_id(student_id):
            raise ValueError("Идентификатор студента должен быть непустым")
        if not name.strip():
            raise ValueError("Имя студента должно быть непустым")
        self._student_id = student_id
        self._name = name
        self._submissions: list[Submission] = []

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        """Создаёт студента, убирая лишние пробелы из полного имени."""
        return cls(student_id, " ".join(full_name.split()))

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        """Проверяет наличие непробельного символа в идентификаторе."""
        return bool(student_id.strip())

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    @property
    def name(self) -> str:
        """Возвращает имя студента."""
        return self._name

    def add_submission(self, submission: Submission) -> None:
        """Добавляет принадлежащую студенту попытку."""
        if submission.student_id != self.student_id:
            raise ValueError("Попытка принадлежит другому студенту")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Возвращает кортеж попыток в порядке добавления."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Возвращает средний балл всех попыток или ноль."""
        if not self._submissions:
            return 0.0
        return sum(work.score for work in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float | None:
        """Возвращает лучший балл за данную работу, если есть попытки."""
        scores = (work.score for work in self._submissions if work.laboratory_id == laboratory_id)
        return max(scores, default=None)

    def sorted_submissions(self) -> list[Submission]:
        """Возвращает новый список по номеру попытки и баллу."""
        return sorted(self._submissions, key=lambda work: (work.attempt, work.score))

    def __len__(self) -> int:
        """Возвращает количество попыток."""
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        """Создаёт итератор по попыткам в порядке добавления."""
        return iter(self._submissions)

    def __str__(self) -> str:
        """Возвращает имя студента с идентификатором."""
        return f"{self.name} ({self.student_id})"

    def __repr__(self) -> str:
        """Возвращает отладочную запись с именем и идентификатором."""
        return f"Student({self.student_id!r}, {self.name!r})"


class Course:
    """Хранит студентов курса по идентификаторам."""

    def __init__(self) -> None:
        """Создаёт пустой курс."""
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Добавляет студента и отклоняет повторный идентификатор."""
        if student.student_id in self:
            raise ValueError("Студент с этим идентификатором уже существует")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Возвращает студента или возбуждает KeyError."""
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        """Передаёт попытку зарегистрированному студенту."""
        self.get_student(submission.student_id).add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        """Возвращает до limit студентов по убыванию среднего балла."""
        ordered = sorted(self._students.values(), key=lambda student: student.average_score, reverse=True)
        return ordered[:max(0, limit)]

    def __contains__(self, student_id: object) -> bool:
        """Проверяет регистрацию по строковому идентификатору."""
        return isinstance(student_id, str) and student_id in self._students

    def __len__(self) -> int:
        """Возвращает число зарегистрированных студентов."""
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        """Создаёт итератор по студентам в порядке регистрации."""
        return iter(self._students.values())


if __name__ == "__main__":
    course = Course()
    student = Student.from_full_name("s1", " Студент   1 ")
    course.add_student(student)
    course.add_student(Student("s2", "Студент 2"))
    course.submit(Submission("s1", "lab1", 2, 95.0))
    course.submit(Submission("s1", "lab1", 1, 70.0))
    course.submit(Submission("s1", "lab2", 1, 80.0))
    course.submit(Submission("s2", "lab1", 1, 90.0))

    print("Студент", course.get_student("s1"))
    print("repr", repr(student))
    print("ID допустим", Student.is_valid_id("s1"), Student.is_valid_id("  "))
    print("len", len(course), len(student))
    print("iter", next(iter(course)).student_id, next(iter(student)).attempt)
    print("in", "s1" in course, "s3" in course)
    print("Средний и лучший", round(student.average_score, 2), student.best_score("lab1"))
    print("Топ", [(item.student_id, round(item.average_score, 2)) for item in course.top_students()])
    print("Равные попытки", student.submissions[0] == Submission("s1", "lab1", 2, 95.0))
    print("Порядок", [(work.attempt, work.score) for work in student])
    print("Сортировка", [(work.attempt, work.score) for work in student.sorted_submissions()])
    print("Порядок после сортировки", [(work.attempt, work.score) for work in student])

    for student_id, laboratory_id, attempt, score in (
        ("", "lab1", 1, 50.0),
        ("s1", "lab1", 0, 50.0),
        ("s1", "lab1", 1, 101.0),
    ):
        try:
            Submission(student_id, laboratory_id, attempt, score)
        except ValueError as error:
            print(error)
