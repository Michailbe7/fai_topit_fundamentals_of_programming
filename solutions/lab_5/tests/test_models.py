from datetime import date
import pytest
from course_tracker.models import Student, Laboratory, Submission
from course_tracker.exceptions import ValidationError


def test_student_is_created():
    student = Student("s001", "Анна Смирнова", "P3120")
    assert student.student_id == "s001"
    assert student.full_name == "Анна Смирнова"
    assert student.active


def test_student_invalid():
    with pytest.raises(ValidationError):
        Student("", "Анна", "P3120")
    with pytest.raises(ValidationError):
        Student("s001", " ", "P3120")
    with pytest.raises(ValidationError):
        Student("s 001", "Анна", "P3120")


def test_lab_is_created():
    lab = Laboratory("lab_01", "Python", 100, date(2026, 10, 15), {"Python", " python ", ""})
    assert lab.max_score == 100
    assert lab.tags == {"python"}


def test_submission_invalid():
    with pytest.raises(ValidationError):
        Submission("s001", "lab_01", 1, -1)
    with pytest.raises(ValidationError):
        Submission("s001", "lab_01", 1, 101).validate_score(100)
