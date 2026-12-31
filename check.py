from fractions import Fraction as F
from itertools import product
from math import prod

prob = (
    (F(1, 4), F(1, 4), F(1, 2)),
    (F(1, 4), F(1, 2), F(1, 4)),
    (F(1, 2), F(1, 4), F(1, 4)),
    (F(0), F(1, 2), F(1, 2)),
)
tau = F(1, 3)
total = 0

for n in (1, 2):
    cells = 4 * n
    volume = F(1, 2 * n)
    choices = [
        tuple(j for j in range(3) if prob[v // n][j])
        for v in range(cells)
    ]
    boxes = []
    for a, b in product(range(2), repeat=2):
        label = 1 if a == b else 2
        q = F(b + 1, 8)
        h = 2 * q
        assert prob[a][label] == prob[2 + b][label] == h
        weight = q / (n * n * max(h, tau) ** 2)
        for x, y in product(range(n), repeat=2):
            boxes.append((a * n + x, (2 + b) * n + y,
                          label, weight))

    count = 0
    probability = mean = square_mean = F(0)
    for labels in product(*choices):
        count += 1
        chance = prod(prob[v // n][j]
                      for v, j in enumerate(labels))
        probability += chance
        edges = []
        raw = [F(0)] * cells
        mass = F(0)
        for x, y, j, w in boxes:
            if labels[x] == labels[y] == j:
                edges.append((x, y, w))
                raw[x] += w / volume
                raw[y] += w / volume
                mass += w

        active = [int(j != 0) for j in labels]
        xi = volume * sum(abs(g - u)
                          for g, u in zip(raw, active))
        square = volume * sum((g - u) ** 2
                              for g, u in zip(raw, active))
        overload = volume * sum(max(F(0), g - 1) for g in raw)
        factors = [min(F(1), 1 / g) if g else F(1)
                   for g in raw]
        corrected = [F(0)] * cells
        kept = F(0)
        for x, y, w in edges:
            z = w * min(factors[x], factors[y])
            corrected[x] += z / volume
            corrected[y] += z / volume
            kept += z

        deficit = volume * sum(abs(g - u)
                               for g, u in zip(corrected, active))
        assert all(0 <= g <= 1 for g in corrected)
        assert volume * sum(raw) == 2 * mass
        assert volume * sum(corrected) == 2 * kept
        assert 0 <= mass - kept <= overload <= xi
        assert deficit <= 3 * xi
        assert deficit == volume * sum(active) - 2 * kept

        if n == 1 and labels == (1, 2, 1, 2):
            assert (mass, kept, xi, overload, square) == (
                F(9, 8), F(1, 2), F(9, 4), F(5, 4), F(41, 16)
            )
        if n == 1 and labels == (2, 2, 2, 2):
            assert (mass, kept, deficit) == (F(17, 8), F(1), F(0))

        mean += chance * mass
        square_mean += chance * square

    assert count == 54 ** n
    assert probability == 1
    assert mean == F(41, 64)
    assert square_mean == F(49, 512) + F(755, 512 * n)
    total += count
    print(n, count, probability, mean, square_mean)

print("total", total)
