import gc


first = []
second = []

first.append(second)
second.append(first)

print("first ссылается на second:", first[0] is second)
print("second ссылается на first:", second[0] is first)
print("GC:", gc.isenabled())
print("Пороги:", gc.get_threshold())
print("Статистика:", gc.get_stats())

first_id = id(first)
second_id = id(second)
print("id:", first_id, second_id)

del first, second
collected = gc.collect()
print("Собрано:", collected)


gc.disable()
try:
    print("GC:", gc.isenabled())
    for _ in range(3):
        cycle = []
        cycle.append(cycle)
        del cycle

    collected = gc.collect()
    print("Вручную:", collected)
finally:
    gc.enable()

print("GC:", gc.isenabled())


before = gc.collect()

a = {"links": []}
b = {"links": []}
c = {"links": []}
d = {"links": []}

a["links"].append(b)
b["links"].append(c)
c["links"].append(a)

print("a -> b:", a["links"][0] is b)
print("b -> c:", b["links"][0] is c)
print("c -> a:", c["links"][0] is a)
print("d:", d)

del a, b, c
after = gc.collect()

print("Собрано до:", before)
print("Собрано после:", after)
assert d == {"links": []}
print("d:", d)
