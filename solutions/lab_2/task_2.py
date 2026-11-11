import copy


original = [
    ["Python", 5],
    ["Algorithms", 4],
]

alias = original
shallow = original.copy()
deep = copy.deepcopy(original)

original.append(["Databases", 5])

print("append:")
for name, data in (("original", original), ("alias", alias), ("shallow", shallow), ("deep", deep)):
    print(name, data)
    print("id:", id(data), id(data[0]), id(data[0][1]))

original[0][1] = 3

print("Оценка:")
for name, data in (("original", original), ("alias", alias), ("shallow", shallow), ("deep", deep)):
    print(name, data)
    print("id:", id(data), id(data[0]), id(data[0][1]))

wrong_matrix = [[0] * 3] * 3
wrong_matrix[0][0] = 1
print("wrong_matrix:", wrong_matrix)
print("id строк:", [id(row) for row in wrong_matrix])

correct_matrix = [[0] * 3 for _ in range(3)]
correct_matrix[0][0] = 1
print("correct_matrix:", correct_matrix)
print("id строк:", [id(row) for row in correct_matrix])
