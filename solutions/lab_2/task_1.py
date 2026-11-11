a = 10
b = a

print(a, b)
print(id(a), id(b))

a += 1

print(a, b)
print(id(a), id(b))


first = [10, 20]
second = first

print(first, second)
print(id(first), id(second))

second.append(30)

print(first, second)
print(id(first), id(second))

second = [10, 20, 30]

print(first == second)
print(first is second)

second.append(40)
print(first, second)


import copy


first = [
    "Учебный проект",
    ["Миша", "Анна"],
    [["debug", True], ["timeout", 30]],
]

second = first

print("Присваивание, до:")
print("first:", first)
print("second:", second)

second[0] = "Второй проект"
second[1].append("Иван")
second[2][1][1] = 60

print("После:")
print("first:", first)
print("second:", second)
print("Список и вложенные списки общие.")

second = copy.deepcopy(first)

print("Копия, до:")
print("first:", first)
print("second:", second)

second[0] = "Независимый проект"
second[1].append("Ольга")
second[2][1][1] = 90

print("После:")
print("first:", first)
print("second:", second)

assert first is not second
assert first[1] is not second[1]
assert first[2] is not second[2]
assert first[2][0] is not second[2][0]
assert first[2][1] is not second[2][1]

assert first[0] == "Второй проект"
assert first[1] == ["Миша", "Анна", "Иван"]
assert first[2] == [["debug", True], ["timeout", 60]]

print("Списки независимы.")
