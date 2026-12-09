from math import isqrt


measurements = [12, 15, 11, 18, 18, 9, 21, 15, 7, 18]

total = 0
minimum = measurements[0]
maximum = measurements[0]
even_count = 0

for measurement in measurements:
    total += measurement
    if measurement < minimum:
        minimum = measurement
    if measurement > maximum:
        maximum = measurement
    if measurement % 2 == 0:
        even_count += 1

average = total / len(measurements)
above_average_count = 0
for measurement in measurements:
    if measurement > average:
        above_average_count += 1

print("Сумма:", total)
print("Минимум:", minimum)
print("Максимум:", maximum)
print("Чётных:", even_count)
print("Среднее:", average)
print("Выше среднего:", above_average_count)


def linear_search(values, target):
    comparisons = 0
    for position in range(len(values)):
        comparisons += 1
        if values[position] == target:
            return position, comparisons
    return -1, comparisons


target = int(input("Число для поиска: "))
index, _ = linear_search(measurements, target)

print("Индекс:", index)


def is_prime(num):
    if num < 2:
        return "Не простое"
    if all(num % i != 0 for i in range(2, isqrt(num) + 1)):
        return "Простое"
    return "Не простое"


number = int(input("Число для проверки простоты: "))
print(is_prime(number))


def selection_sort(values):
    result = values.copy()
    for position in range(len(result) - 1):
        smallest = position
        for candidate in range(position + 1, len(result)):
            if result[candidate] < result[smallest]:
                smallest = candidate
        result[position], result[smallest] = result[smallest], result[position]
    return result


print("После сортировки:", selection_sort(measurements))


def binary_search(values, target):
    left = 0
    right = len(values) - 1
    comparisons = 0
    while left <= right:
        middle = (left + right) // 2
        comparisons += 1
        if values[middle] == target:
            return middle, comparisons

        comparisons += 1
        if values[middle] < target:
            left = middle + 1
        else:
            right = middle - 1
    return -1, comparisons


print("Элементов  Линейный  Бинарный")
for size in (10, 100, 1000):
    values = list(range(size, 0, -1))
    ordered_values = selection_sort(values)
    _, linear_comparisons = linear_search(ordered_values, size)
    _, binary_comparisons = binary_search(ordered_values, size)
    print(f"{size:>9}  {linear_comparisons:>8}  {binary_comparisons:>8}")
