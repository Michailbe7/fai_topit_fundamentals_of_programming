from datetime import date
import pytest
from course_tracker.models import Student, Laboratory
from course_tracker.exceptions import DuplicateError, ValidationError
from course_tracker.services import Course
from course_tracker.storage import State, encode, decode


def make_course():
    course = Course()
    course.add_student(Student("s001", "Анна", "P3120"))
    for lid in ("lab_01", "lab_02"):
        course.add_lab(Laboratory(lid, lid, 100, date(2026, 10, 15)))
    return course


def test_duplicate_registration():
    c = make_course()
    with pytest.raises(DuplicateError):
        c.add_student(Student("s001", "Другое имя", "P3120"))


def test_invalid_score():
    c = make_course()
    with pytest.raises(ValidationError):
        c.submit("s001", "lab_01", 101)
    assert list(c.iter_submissions()) == []
    assert not c.submissions


def test_best_score():
    c = make_course()
    a = c.submit("s001", "lab_01", 70)
    b = c.submit("s001", "lab_01", 90)
    c.submit("s001", "lab_01", 100)
    c.set_status("s001", "lab_01", 1, "accepted")
    c.set_status("s001", "lab_01", 2, "accepted")
    assert (a.attempt, b.attempt) == (1, 2)
    assert c.best_score("s001", "lab_01") == 90
    assert c.average_score("s001") == pytest.approx(80)


def test_missing():
    c = make_course()
    c.submit("s001", "lab_01", 0)
    assert c.missing("s001") == ["lab_01", "lab_02"]
    c.set_status("s001", "lab_01", 1, "accepted")
    assert c.missing("s001") == ["lab_02"]


def test_independent_iteration():
    c = make_course()
    c.add_student(Student("s002", "Борис", "P3120"))
    first, second = iter(c), iter(c)
    assert next(first) is next(second)
    assert len(list(first)) == 1
    assert len(list(c)) == 2
    assert "s001" in c and c["s001"].full_name == "Анна"


def test_transaction_and_snapshot():
    state = State(make_course())
    state.create_snapshot()
    with pytest.raises(ValidationError):
        with state.transaction() as c:
            c.set_active("s001", False)
            raise ValidationError("искусственная ошибка")
    assert state.course.student("s001").active
    assert not state.undo_stack
    with state.transaction() as c:
        c.set_active("s001", False)
    assert state.snapshot.student("s001").active
    state.undo()
    assert state.course.student("s001").active


def test_round_trip_and_ties():
    c = make_course()
    c.add_student(Student("s002", "Борис", "P3120"))
    for sid in ("s001", "s002"):
        c.submit(sid, "lab_01", 90, status="accepted")
    assert len(c.top(1)) == 2
    assert decode(encode(c)) == c
    assert c.group_report()["P3120"]["average"] == 90
