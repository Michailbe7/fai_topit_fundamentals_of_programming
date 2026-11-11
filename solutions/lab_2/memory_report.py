import sys
import tracemalloc


results = []
growth = []

for name in ("Пустой список", "Список 10", "Кортеж", "Строка", "Число", "None", "Рост", "list", "range"):
    tracemalloc.start()
    if name == "Пустой список":
        numbers = []
    elif name == "Список 10":
        numbers = list(range(10))
    elif name == "Кортеж":
        numbers = tuple(range(10))
    elif name == "Строка":
        numbers = "abcdefghij"
    elif name == "Число":
        numbers = 10
    elif name == "None":
        numbers = None
    elif name == "Рост":
        numbers = []
        for i in range(100):
            numbers.append(i)
    elif name == "list":
        numbers_list = list(range(100_000))
        numbers = numbers_list
    else:
        numbers_range = range(100_000)
        numbers = numbers_range
    curr, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    count = "—" if name in ("Число", "None") else len(numbers)
    results.append((name, count, sys.getsizeof(numbers), curr / 1024, peak / 1024))
    del numbers

lst = []
old_size = sys.getsizeof(lst)
for i in range(100):
    lst.append(i)
    current_size = sys.getsizeof(lst)
    if current_size != old_size:
        growth.append((len(lst), current_size))
        old_size = current_size

list_peak = results[-2][4]
range_peak = results[-1][4]
ratio = list_peak / range_peak

print("Сценарий | Элементы | Размер, байт | Текущая, КБ | Пик, КБ")
for row in results:
    print(*row, sep=" | ")

print("Рост, длина и байты:")
for count, size in growth:
    print(count, size)

print("Пик list / range:", ratio)
