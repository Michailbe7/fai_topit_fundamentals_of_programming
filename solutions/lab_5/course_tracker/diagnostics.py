"""Логирование и диагностика памяти."""
import logging
import sys
import tracemalloc
from functools import wraps
from .services import Course


def logged(function):
    """Записать выполнение команды и ошибки."""
    @wraps(function)
    def wrapper(*args, **kwargs):
        try:
            logging.info("Команда: %s", args[1] if len(args) > 1 else function.__name__)
            result = function(*args, **kwargs)
        except Exception as error:
            logging.warning("%s: %s", function.__name__, error)
            raise
        logging.info("%s: OK", function.__name__)
        return result
    return wrapper


def memory(course: Course) -> dict:
    if not tracemalloc.is_tracing():
        tracemalloc.start()
    current, peak = tracemalloc.get_traced_memory()
    return {"Студенты": len(course), "Работы": len(course.labs),
            "Попытки": sum(map(len, course.submissions.values())),
            "Словарь студентов, Б": sys.getsizeof(course.students),
            "Словарь работ, Б": sys.getsizeof(course.labs),
            "Словарь попыток, Б": sys.getsizeof(course.submissions),
            "Списки попыток, Б": sum(sys.getsizeof(x) for x in course.submissions.values()),
            "Текущая память, Б": current, "Пиковая память, Б": peak}


def profile(course: Course) -> dict:
    if not tracemalloc.is_tracing():
        tracemalloc.start()
    result = {}
    for mode in ("list", "generator"):
        tracemalloc.reset_peak()
        baseline = tracemalloc.get_traced_memory()[0]
        if mode == "list":
            rows = list(course.iter_reports())
            total = sum(row["earned"] for row in rows)
            size = sys.getsizeof(rows)
        else:
            rows = course.iter_reports()
            total = sum(row["earned"] for row in rows)
            size = sys.getsizeof(rows)
        peak = tracemalloc.get_traced_memory()[1]
        result[mode] = {"outer_bytes": size, "additional_peak_bytes": max(0, peak - baseline),
                        "sum": total}
        del rows
    return result
