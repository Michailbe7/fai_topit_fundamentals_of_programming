def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    iterator = iter(iterable)
    result = []
    while True:
        try:
            value = next(iterator)
        except StopIteration:
            return result
        result.append(value)


def my_enumerate(iterable, start=0):
    for value in iterable:
        yield start, value
        start += 1


def my_zip(first, second):
    second_iterator = iter(second)
    for first_value in first:
        try:
            second_value = next(second_iterator)
        except StopIteration:
            return
        yield first_value, second_value


if __name__ == "__main__":
    from task_2 import StepRange

    values = [10, 20, 30]
    iterator = iter(values)

    print(iterator is values)
    print(iter(iterator) is iterator)
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))
    # print(next(iterator))

    print("Список", consume(values))
    print("Кортеж", consume((10, 20, 30)))
    print("Строка", consume("abc"))
    print("range", consume(range(3)))
    iterator = iter(values)
    next(iterator)
    print("Остаток", consume(iterator))
    print("Список повторно", consume(values))
    print("Итератор повторно", consume(iterator))

    print("my_enumerate, список", list(my_enumerate(values)))
    print("my_enumerate, строка", list(my_enumerate("abc", 1)))
    print("my_enumerate, генератор", list(my_enumerate(x * x for x in range(3))))
    print("my_zip, списки", list(my_zip(values, [1, 2])))
    print("my_zip, строки", list(my_zip("ab", "xyz")))
    print("my_zip, генераторы", list(my_zip((x for x in range(3)), (x * x for x in range(2)))))
    print("my_enumerate, StepRange", list(my_enumerate(StepRange(2, 11, 3))))
    print("my_zip, StepRange", list(my_zip(StepRange(2, 11, 3), StepRange(5, 0, -2))))
