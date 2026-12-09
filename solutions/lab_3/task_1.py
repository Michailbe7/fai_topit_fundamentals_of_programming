levels = ("недостаточный", "удовлетворительный", "хороший", "отличный")


def classify_record(score, work_type, absences):
    if score < 0 or score > 100:
        return None, "Балл вне диапазона"
    elif absences < 0 or absences > 5:
        return None, "Пропуски вне диапазона"
    else:
        if score >= 90:
            level_index = 3
        elif score >= 75:
            level_index = 2
        elif score >= 60:
            level_index = 1
        else:
            level_index = 0

    if absences > 3 and level_index > 0:
        level_index -= 1

    match work_type:
        case "exam":
            work_label = "экзаменационная работа"
        case "project":
            work_label = "проектная работа"
        case "practice":
            work_label = "практическая работа"
        case _:
            work_label = "неизвестный тип работы"

    level = levels[level_index]
    return level, f"{score} балл., {work_label}, пропуски: {absences} — {level}"


score = int(input("Балл: "))
work_type = input("Тип работы: ")
absences = int(input("Пропуски: "))
_, result = classify_record(score, work_type, absences)
print(result)

records = [
    (0, "exam", 0),
    (59, "project", 3),
    (60, "practice", 0),
    (74, "exam", 1),
    (75, "project", 2),
    (89, "practice", 3),
    (90, "exam", 0),
    (100, "project", 3),
    (90, "practice", 4),
    (59, "quiz", 5),
]

counts = dict.fromkeys(levels, 0)
for score, work_type, absences in records:
    level, result = classify_record(score, work_type, absences)
    print(result)
    if level is not None:
        counts[level] += 1

print("Сводка:")
for level, count in counts.items():
    print(f"{level}: {count}")
