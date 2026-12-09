class StepRangeIterator:
    """Хранит состояние одного обхода диапазона."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Начинает обход с start и сохраняет границу и шаг."""
        self._current = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> "StepRangeIterator":
        """Возвращает этот же итератор."""
        return self

    def __next__(self) -> int:
        """Возвращает очередное число или завершает обход."""
        if self._step > 0 and self._current >= self._stop:
            raise StopIteration
        if self._step < 0 and self._current <= self._stop:
            raise StopIteration

        value = self._current
        self._current += self._step
        return value


class StepRange:
    """Представляет диапазон целых чисел с ненулевым шагом."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Сохраняет параметры диапазона и отклоняет нулевой шаг."""
        if step == 0:
            raise ValueError("Шаг должен быть ненулевым")
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Создаёт новый независимый итератор диапазона."""
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        """Возвращает количество значений в диапазоне."""
        distance = self.stop - self.start
        if self.step < 0:
            distance = -distance
        step = abs(self.step)
        return max(0, (distance + step - 1) // step)

    def __contains__(self, value: object) -> bool:
        """Проверяет границы диапазона и попадание в шаг."""
        if not isinstance(value, int):
            return False
        if self.step > 0:
            within_bounds = self.start <= value < self.stop
        else:
            within_bounds = self.stop < value <= self.start
        return within_bounds and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        """Показывает параметры диапазона."""
        return f"StepRange({self.start}, {self.stop}, {self.step})"


if __name__ == "__main__":
    numbers = StepRange(2, 11, 3)
    print(list(numbers))
    print(list(StepRange(0, 5, 1)))
    print(list(StepRange(5, 0, -1)))
    print(list(StepRange(0, 0, 1)))
    print(list(StepRange(0, 5, -1)))
    print("Повторный обход", list(numbers))

    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print("Нулевой шаг", error)

    first = iter(numbers)
    second = iter(numbers)
    for label, iterator in (("A", first), ("B", second), ("A", first),
                            ("B", second), ("A", first), ("B", second)):
        print(label, next(iterator), "позиции", first._current, second._current)

    print(repr(numbers))
    print("Длина", len(numbers))
    print("5 входит", 5 in numbers)
    print("6 входит", 6 in numbers)
    print("11 входит", 11 in numbers)

    large = StepRange(0, 200_000, 2)
    target = 199_998
    print("Через in", target in large)
    comparisons = 0
    for value in large:
        comparisons += 1
        if value == target:
            break
    print("Сравнений при переборе", comparisons)
