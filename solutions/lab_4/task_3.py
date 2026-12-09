import tracemalloc
from collections import deque
from collections.abc import Iterable, Iterator


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        line = line.strip()
        if line:
            yield float(line)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    """Пропускает только значения из закрытого диапазона."""
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    """Выдаёт среднее для каждого полного окна."""
    if not isinstance(window_size, int) or window_size <= 0:
        raise ValueError("Размер окна должен быть целым положительным числом")

    window = deque()
    for value in values:
        window.append(value)
        if len(window) == window_size:
            yield sum(window) / window_size
            window.popleft()


def take(n: int, iterable: Iterable[object]) -> Iterator[object]:
    """Выдаёт не более n первых элементов."""
    iterator = iter(iterable)
    for _ in range(n):
        try:
            value = next(iterator)
        except StopIteration:
            return
        yield value


def drop(n: int, iterable: Iterable[object]) -> Iterator[object]:
    """Пропускает до n первых элементов и выдаёт остальные."""
    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return
    for value in iterator:
        yield value


def batch(iterable: Iterable[object], size: int) -> Iterator[tuple[object, ...]]:
    """Группирует элементы, сохраняя последний неполный пакет."""
    if not isinstance(size, int) or size <= 0:
        raise ValueError("Размер пакета должен быть целым положительным числом")

    group = []
    for value in iterable:
        group.append(value)
        if len(group) == size:
            yield tuple(group)
            group.clear()
    if group:
        yield tuple(group)


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
    original = raw_lines.copy()
    values = read_measurements(raw_lines)
    filtered = filter_range(values, 9.0, 15.0)
    averages = moving_average(filtered, 2)
    print("Первые два", next(averages), next(averages))
    print("Остаток", list(averages))
    print("Повторный обход", list(averages))

    values = read_measurements(raw_lines)
    filtered = filter_range(values, 9.0, 15.0)
    print("Новый конвейер", list(moving_average(filtered, 2)))
    print("Строки сохранены", raw_lines == original)

    try:
        next(moving_average([], 0))
    except ValueError as error:
        print(error)

    print("Список", [n * n for n in range(1, 21) if n % 2 == 0])
    print("Множество", {len(line) for line in raw_lines if line})
    print("Словарь", {n: n * n for n in range(1, 11)})
    print("Сумма квадратов", sum(n * n for n in range(100_000)))

    values = read_measurements(raw_lines)
    filtered = filter_range(values, 9.0, 15.0)
    averages = moving_average(filtered, 2)
    print("Пакеты", list(batch(take(3, drop(1, averages)), 2)))

    count = 100_000
    tracemalloc.start()
    lines = (str(n) for n in range(count))
    values = read_measurements(lines)
    filtered = filter_range(values, 0, count - 1)
    lazy_total = sum(moving_average(filtered, 1))
    lazy_peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    tracemalloc.start()
    lines = [str(n) for n in range(count)]
    values = list(read_measurements(lines))
    filtered = list(filter_range(values, 0, count - 1))
    averages = list(moving_average(filtered, 1))
    list_total = sum(averages)
    list_peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    print("Элементов", len(averages))
    print("Суммы", lazy_total, list_total)
    print("Пик генераторов, байт", lazy_peak)
    print("Пик списков, байт", list_peak)
