"""Интерактивный интерфейс; вычисления выполняет сервис."""
import json
import shlex
import logging
from dataclasses import asdict, is_dataclass
from datetime import date
from pathlib import Path
from .exceptions import CourseError, ValidationError
from .models import Student, Laboratory
from .storage import State, load, save, import_csv, export_reports
from .diagnostics import logged, memory, profile

HELP = """help | exit | save
student add ID "Имя" ГРУППА | student list [name|group|id]
student show ID | student activate ID | student deactivate ID | student search ЗАПРОС
lab add ID "Название" МАКС YYYY-MM-DD теги[,теги] ["Описание"]
lab list | lab show ID | lab search ЗАПРОС
submit ID LAB БАЛЛ ["Комментарий"]
submission accept ID LAB НОМЕР | submission reject ID LAB НОМЕР ["Причина"]
history ID | report student ID | report group | report lab LAB | report missing | top N
import students ФАЙЛ | import submissions ФАЙЛ | export json ФАЙЛ | export csv ФАЙЛ
snapshot create | snapshot restore | undo | memory | memory profile
Пример: student add s001 "Анна Смирнова" P3120"""


def show(value):
    def fallback(obj):
        if is_dataclass(obj):
            return asdict(obj)
        if isinstance(obj, set):
            return sorted(obj)
        return str(obj)
    print(json.dumps(value, ensure_ascii=False, indent=2, default=fallback))


class CLI:
    def __init__(self, state: State, path: Path):
        self.state = state
        self.path = path

    @logged
    def execute(self, line: str) -> bool:
        args = shlex.split(line)
        if not args:
            return True
        c = self.state.course
        match args:
            case ["help"]:
                print(HELP)
            case ["exit"]:
                save(c, self.path)
                print("Работа завершена.")
                return False
            case ["save"]:
                save(c, self.path)
                print("Данные сохранены.")
            case ["student", "add", sid, name, group]:
                with self.state.transaction():
                    c.add_student(Student(sid, name, group))
                print(f"Студент {sid} добавлен.")
            case ["student", "list"] | ["student", "list", _]:
                show(c.list_students(args[2] if len(args) == 3 else "name"))
            case ["student", "show", sid]:
                show(c.student(sid))
            case ["student", action, sid] if action in {"activate", "deactivate"}:
                with self.state.transaction():
                    c.set_active(sid, action == "activate")
                print("Статус изменён.")
            case ["student", "search", query]:
                show(c.search_students(query))
            case ["lab", "add", lid, title, maximum, deadline, tags, *extra] if len(extra) <= 1:
                with self.state.transaction():
                    c.add_lab(Laboratory(lid, title, float(maximum), date.fromisoformat(deadline),
                                         set(tags.split(",")), extra[0] if extra else ""))
                print(f"Лабораторная работа {lid} добавлена.")
            case ["lab", "list"]:
                show(sorted(c.labs.values(), key=lambda lab: lab.laboratory_id))
            case ["lab", "show", lid]:
                show(c.lab(lid))
            case ["lab", "search", query]:
                show(c.search_labs(query))
            case ["submit", sid, lid, score, *extra] if len(extra) <= 1:
                with self.state.transaction():
                    s = c.submit(sid, lid, float(score), extra[0] if extra else "")
                print(f"Сохранена попытка № {s.attempt}.")
            case ["submission", "accept", sid, lid, attempt]:
                with self.state.transaction():
                    c.set_status(sid, lid, int(attempt), "accepted")
                print("Попытка принята.")
            case ["submission", "reject", sid, lid, attempt, *extra] if len(extra) <= 1:
                with self.state.transaction():
                    c.set_status(sid, lid, int(attempt), "rejected", extra[0] if extra else None)
                print("Попытка отклонена.")
            case ["history", sid]:
                show(c.history(sid))
            case ["report", "student", sid]:
                report = c.student_report(sid)
                print(report["name"])
                print(f'Выполнено работ: {report["completed"]}/{report["total_labs"]}')
                print(f'Лучший результат по работам: {report["earned"]:.2f}/{report["maximum"]:g}')
                show(report)
            case ["report", "group"]:
                show(c.group_report())
            case ["report", "lab", lid]:
                show(c.lab_report(lid))
            case ["report", "missing"]:
                show({s.student_id: c.missing(s.student_id) for s in c})
            case ["top", count]:
                show(c.top(int(count)))
            case ["import", kind, path]:
                with self.state.transaction():
                    accepted, errors = import_csv(c, kind, Path(path))
                print(f"Принято: {accepted}; отклонено: {len(errors)}")
                for error in errors:
                    print(error)
            case ["export", kind, path]:
                export_reports(c, kind, Path(path))
                print("Отчёт экспортирован.")
            case ["snapshot", "create"]:
                self.state.create_snapshot()
                print("Снимок создан.")
            case ["snapshot", "restore"]:
                self.state.restore_snapshot()
                print("Снимок восстановлен.")
            case ["undo"]:
                self.state.undo()
                print("Последнее изменение отменено.")
            case ["memory"]:
                show(memory(c))
            case ["memory", "profile"]:
                show(profile(c))
            case _:
                raise ValidationError("Неизвестная команда или аргументы. Введите help.")
        return True

    def run(self):
        print("CourseTracker 1.0\nВведите help для просмотра команд.\n")
        while True:
            try:
                line = input("course-tracker> ")
                if not self.execute(line):
                    break
            except (CourseError, ValueError) as error:
                print(f"Ошибка: {error}")
            except (EOFError, KeyboardInterrupt):
                print()
                try:
                    save(self.state.course, self.path)
                    print("Работа завершена.")
                except CourseError as error:
                    print(f"Ошибка: {error}")
                break


def main():
    import tracemalloc
    tracemalloc.start()
    logging.basicConfig(filename="course_tracker.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")
    path = Path("data/state.json")
    try:
        state = State(load(path))
    except CourseError as error:
        print(error)
        return
    CLI(state, path).run()
