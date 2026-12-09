def arithmetic_mean(values: list[float]) -> float:
    """Возвращает среднее арифметическое непустого списка."""
    if not values:
        return 0.0
    return sum(values) / len(values)


def normalize_name(name: str) -> str:
    """Удаляет лишние пробелы и приводит части имени к единому регистру."""
    return " ".join(name.split()).title()


def build_report(
    student: str,
    results: list[int],
    *,
    precision: int = 2,
    prefix: str = "Результат",
) -> str:
    """Формирует строковый отчёт о результатах студента."""
    name = normalize_name(student)
    if not results:
        return f"{prefix}: {name} — нет результатов"
    if precision < 0:
        return "Точность не может быть отрицательной"

    average = arithmetic_mean(results)
    return f"{prefix}: {name} — {average:.{precision}f}"


def collect_tags(*tags: str, lowercase: bool = True) -> tuple[str, ...]:
    """Возвращает очищенные теги без пустых значений и повторов."""
    cleaned = []
    for tag in tags:
        tag = tag.strip()
        if lowercase:
            tag = tag.lower()
        if tag and tag not in cleaned:
            cleaned.append(tag)
    return tuple(cleaned)


assert arithmetic_mean([2.0, 4.0]) == 3.0
assert arithmetic_mean([7.5]) == 7.5
assert arithmetic_mean([]) == 0.0

assert normalize_name("  аННа   иВАНОВА  ") == "Анна Иванова"
assert normalize_name("борис") == "Борис"
assert normalize_name("   ") == ""

assert build_report("анна", [4, 5]) == "Результат: Анна — 4.50"
assert build_report("борис", [4, 5], precision=1, prefix="Итог") == "Итог: Борис — 4.5"
assert build_report("дарья", []) == "Результат: Дарья — нет результатов"

assert collect_tags(" Python ", "python", "", "Lab") == ("python", "lab")
assert collect_tags("Python", "python", lowercase=False) == ("Python", "python")
assert collect_tags() == ()

print(arithmetic_mean([2.0, 4.0]))
print(normalize_name(name="  анна   иванова "))
print(build_report("анна", [4, 5], precision=1))

tags = [" Python ", "Lab", "Lab"]
print(collect_tags(*tags, lowercase=False))

options = {"precision": 1, "prefix": "Итог"}
print(build_report("борис", [4, 5, 5], **options))

course = "Основы программирования"


def outer():
    course = "Функции"

    def inner():
        nonlocal course
        print("Вложенная до:", course)
        course = "Области видимости"

    inner()
    print("Внешняя после:", course)


print("Глобальная до:", course)
outer()
print("Глобальная после:", course)


def add_result_bug(value, results=[]):
    results.append(value)
    return results


def add_result(value, results=None):
    if results is None:
        results = []
    results.append(value)
    return results


print("До исправления:")
print(add_result_bug(5))
print(add_result_bug(4))
print("После исправления:")
print(add_result(5))
print(add_result(4))


def apply_to_results(operation, values):
    return [operation(value) for value in values]


def add_bonus(value):
    return value + 1


def make_threshold_checker(threshold):
    def check(value):
        return value >= threshold

    return check


values = [60, 75, 90]
print("Именованная функция:", apply_to_results(add_bonus, values))
print("Lambda:", apply_to_results(lambda value: value * 2, values))

check_60 = make_threshold_checker(60)
check_90 = make_threshold_checker(90)
print("75, порог 60:", check_60(75))
print("75, порог 90:", check_90(75))
