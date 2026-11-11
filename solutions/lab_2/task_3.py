import sys
import weakref


data = [1, 2, 3]
print("После создания:", sys.getrefcount(data))

alias = data
print("После создания alias:", sys.getrefcount(data))

container = [data]
print("После помещения в контейнер:", sys.getrefcount(data))

del alias
print("После del alias:", sys.getrefcount(data))

container.clear()
print("После очистки контейнера:", sys.getrefcount(data))


class Record:
    pass


record = Record()
weak_record = weakref.ref(record)

print(weak_record())
del record
print(weak_record())


first = Record()
second = Record()
third = Record()

registry = weakref.WeakValueDictionary()
registry["first"] = first
registry["second"] = second
registry["third"] = third

print("Реестр:", list(registry))
del third
print("Без third:", list(registry))
assert set(registry) == {"first", "second"}

del first
print("Без first:", list(registry))
assert set(registry) == {"second"}
