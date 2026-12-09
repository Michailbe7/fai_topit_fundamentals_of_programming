categories = ("недостаточный", "удовлетворительный", "хороший", "отличный")


def mean(values):
    if not values:
        return None
    return sum(values) / len(values)


def minimum(values):
    if not values:
        return None
    result = values[0]
    for value in values:
        if value < result:
            result = value
    return result


def maximum(values):
    if not values:
        return None
    result = values[0]
    for value in values:
        if value > result:
            result = value
    return result


def classify(score):
    if score >= 90:
        return "отличный"
    if score >= 75:
        return "хороший"
    if score >= 60:
        return "удовлетворительный"
    return "недостаточный"


def student_summary(name, results):
    average = mean(results)
    if average is None:
        category = "нет результатов"
    else:
        category = classify(average)

    return {
        "name": name,
        "mean": average,
        "minimum": minimum(results),
        "maximum": maximum(results),
        "category": category,
    }


def find_top_students(students):
    leaders = []
    best_mean = None
    for name, results in students.items():
        average = mean(results)
        if average is None:
            continue
        if best_mean is None or average > best_mean:
            best_mean = average
            leaders = [name]
        elif average == best_mean:
            leaders.append(name)
    return leaders


def group_summary(students):
    student_data = {}
    counts = dict.fromkeys(categories, 0)
    ranked = []
    total = 0
    result_count = 0

    for name, results in students.items():
        summary = student_summary(name, results)
        student_data[name] = summary
        if results:
            counts[summary["category"]] += 1
            ranked.append(name)
            total += sum(results)
            result_count += len(results)

    if result_count:
        average = total / result_count
    else:
        average = None
    ranking = sorted(ranked, key=lambda name: student_data[name]["mean"], reverse=True)

    return {
        "students": student_data,
        "mean": average,
        "counts": counts,
        "leaders": find_top_students(students),
        "ranking": ranking,
    }


def format_report(student_data, group_data):
    lines = []
    for summary in student_data.values():
        name = summary["name"]
        average = summary["mean"]
        if average is None:
            lines.append(f"{name}: нет результатов")
        else:
            lines.append(
                f"{name}: среднее {average:.2f}, минимум {summary['minimum']}, "
                f"максимум {summary['maximum']} — {summary['category']}"
            )

    for category, count in group_data["counts"].items():
        lines.append(f"{category}: {count}")

    average = group_data["mean"]
    if average is None:
        lines.append("Среднее группы: нет результатов")
    else:
        lines.append(f"Среднее группы: {average:.2f}")

    leaders = ", ".join(group_data["leaders"]) or "нет"
    ranking = ", ".join(group_data["ranking"]) or "нет"
    lines.append(f"Лидеры: {leaders}")
    lines.append(f"Рейтинг: {ranking}")
    return "\n".join(lines)


if __name__ == "__main__":
    students = {
        "Анна": [78, 91, 84, 88],
        "Борис": [60, 72, 68],
        "Дарья": [95, 93, 97, 90],
        "Илья": [55, 61],
    }

    group = group_summary(students)
    assert group["mean"] == 1032 / 13
    assert group["leaders"] == ["Дарья"]
    assert group["ranking"] == ["Дарья", "Анна", "Борис", "Илья"]

    single = group_summary({"Анна": [60, 80]})
    assert single["mean"] == 70 and single["leaders"] == ["Анна"]
    assert single["students"]["Анна"]["minimum"] == 60
    assert single["students"]["Анна"]["maximum"] == 80

    tied = group_summary({"Анна": [80, 100], "Борис": [90], "Дарья": [75]})
    assert tied["leaders"] == ["Анна", "Борис"]
    assert tied["ranking"] == ["Анна", "Борис", "Дарья"]

    empty = group_summary({})
    assert empty["mean"] is None and empty["leaders"] == empty["ranking"] == []
    assert not any(empty["counts"].values())

    without_results = group_summary({"Анна": [], "Дарья": [90]})
    assert without_results["students"]["Анна"]["category"] == "нет результатов"
    assert without_results["mean"] == 90 and without_results["ranking"] == ["Дарья"]
    assert without_results["counts"]["отличный"] == 1

    boundary_scores = [0, 59, 60, 74, 75, 89, 90, 100]
    boundaries = group_summary({str(score): [score] for score in boundary_scores})
    assert [summary["category"] for summary in boundaries["students"].values()] == [
        "недостаточный", "недостаточный", "удовлетворительный", "удовлетворительный",
        "хороший", "хороший", "отличный", "отличный",
    ]
    assert list(boundaries["counts"].values()) == [2, 2, 2, 2]

    print(format_report(group["students"], group))
