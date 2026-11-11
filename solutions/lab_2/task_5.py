import sys
import tracemalloc


print("Размеры, байт:")
print("Пустой список:", sys.getsizeof([]))
print("Список:", sys.getsizeof(list(range(10))))
print("Кортеж:", sys.getsizeof(tuple(range(10))))
print("Строка:", sys.getsizeof("abcdefghij"))
print("Число:", sys.getsizeof(10))
print("None:", sys.getsizeof(None))


lst = []
old_size = sys.getsizeof(lst)
print("Рост, длина и байты:")
for i in range(100):
    lst.append(i)
    current_size = sys.getsizeof(lst)
    if current_size != old_size:
        print(len(lst), current_size)
        old_size = current_size


tracemalloc.start()
numbers_list = list(range(100_000))
curr, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(curr / 1024, peak / 1024)

tracemalloc.start()
numbers_range = range(100_000)
curr, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(curr / 1024, peak / 1024)
