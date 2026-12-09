submissions = [
    ("anna", "lab_01", 5),
    ("boris", "lab_01", 4),
    ("anna", "lab_02", 5),
    ("daria", "lab_01", 3),
    ("boris", "lab_02", 5),
    ("anna", "lab_01", 4),
]

students = set()
laboratories = set()
student_attempts = {}
best_results = {}
attempt_counts = {}
students_by_lab = {}


def add_submission(submission):
    student, laboratory, result = submission
    students.add(student)
    laboratories.add(laboratory)

    if student not in student_attempts:
        student_attempts[student] = []
    student_attempts[student].append((laboratory, result))

    key = (student, laboratory)
    if key not in best_results or result > best_results[key]:
        best_results[key] = result
    attempt_counts[key] = attempt_counts.get(key, 0) + 1

    if laboratory not in students_by_lab:
        students_by_lab[laboratory] = set()
    students_by_lab[laboratory].add(student)


for submission in submissions:
    add_submission(submission)

print("Студенты:", students)
print("Работы:", laboratories)
print("Попытки студентов:", student_attempts)
print("Лучшие результаты:", best_results)
print("Количество попыток:", attempt_counts)
print("Сдали обе работы:", students_by_lab["lab_01"] & students_by_lab["lab_02"])

new_submission = ("daria", "lab_02", 4)
submissions.append(new_submission)
add_submission(new_submission)

student, laboratory, _ = new_submission
key = (student, laboratory)
print("Новая сдача:", new_submission)
print("Попытки студента:", student_attempts[student])
print("Лучший результат:", best_results[key])
print("Количество попыток:", attempt_counts[key])
print("Сдали обе работы:", students_by_lab["lab_01"] & students_by_lab["lab_02"])

while True:
    try:
        parts = input("Запрос (Enter — выход): ").split()
    except EOFError:
        break

    match parts:
        case []:
            break
        case ["student", student]:
            print(student_attempts.get(student, "Студент не найден"))
        case ["best", student, laboratory]:
            print(best_results.get((student, laboratory), "Результат не найден"))
        case ["attempts", student, laboratory]:
            print(attempt_counts.get((student, laboratory), "Попытки не найдены"))
        case ["completed", laboratory]:
            print(students_by_lab.get(laboratory, "Работа не найдена"))
        case _:
            print("Неизвестная команда")
