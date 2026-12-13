"""Verify the two finite steps in the degree-six proof with exact arithmetic."""

import json
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, prod
from pathlib import Path

if not __debug__:
    raise SystemExit("Run Python without -O so that verification is enabled.")


def profiles():
    """Yield the layer sums that pass the integer bounds in Section 1."""
    nodes = (0, 1, 5, 10, 15, 19, 20)
    # Lagrange weights for the count on layer 2, using normalized layer means.
    weights = [
        190 * prod(Fraction(2 - i, j - i) for i in nodes if j != i) for j in nodes
    ]
    lower = weights[1] + sum(min(0, v) for v in weights[2:])
    assert lower == Fraction(153738, 875) and lower > 175

    # p counts zero pairs. t, e and u count ones on layers 3, 20 and 19.
    for p, t, e, u in product(range(15), range(1141), range(2), range(21)):
        a = [0, 20, -190 - p, t + 18 * p, 0]
        # First solve the last two layers with A_4 = 0.
        rest = e - sum(a)
        a.append(u - sum((20 - j) * x for j, x in enumerate(a)) - 14 * rest)
        a.append(rest - a[-1])

        # A_4 = h changes (A_4, A_5, A_6) by (h, -2h, h).
        # Intersect integer intervals, starting with |A_6| <= 1024.
        lo, hi = -1024 - a[6], 1024 - a[6]
        for k in (5, 10, 15, 4, 6, 7, 8, 9, 11, 12, 13, 14, 16, 17, 18):
            initial = sum(x * comb(20 - j, k - j) for j, x in enumerate(a) if j <= k)
            step = comb(14, k - 4)
            lo = max(lo, -(initial // step))
            hi = min(hi, (comb(20, k) - initial) // step)
            if lo > hi:
                break

        for h in range(lo, hi + 1):
            ordinary = a[:4] + [h, a[5] - 2 * h, a[6] + h]
            walsh = [
                (-1) ** i
                * sum(comb(j, i) * 2 ** (6 - j) * ordinary[j] for j in range(i, 7))
                for i in range(7)
            ]
            walsh[0] -= 32
            cost = walsh[0] ** 2 + sum(map(abs, walsh[1:]))
            if cost <= 1024:
                yield p, t, e, u, walsh, cost


def check_layers():
    cases = list(profiles())
    assert [row[1] for row in cases] == list(range(725, 733))
    print("Positive triples     S0     S2     S4     S6    Minimum energy")
    for p, t, e, u, w, cost in cases:
        assert p == e == 0 and u == 20 and cost >= 1012
        assert w[1] == w[3] == w[5] == 0 and w[2] < 0 and w[4] > 0 and w[6] < 0
        print(f"{t:16} {w[0]:6} {w[2]:6} {w[4]:6} {w[6]:6} {cost:17}")
    print("Layer check passed. Eight profiles remain.")


def gram_matrices():
    """Accumulate G_g[i,j] = sum of v[i] v[j] over rows with root g."""
    rows = json.loads(Path(__file__).with_name("squares.json").read_text())
    assert len(rows) == 54
    gram = {}
    for g, row in rows:
        assert type(g) is int and 0 <= g < 16
        assert len(row) == 64 and all(type(z) is int for z in row)
        if g not in gram:
            gram[g] = [[0] * 64 for _ in range(64)]
        for i, x in enumerate(row):
            for j, y in enumerate(row):
                gram[g][i][j] += x * y
    return gram


def code(system, masks):
    """Read the incidence bits in the given order, low bit first."""
    return sum(1 << i for i, mask in enumerate(masks) if system & mask)


def check_squares():
    """Check the weighted inequality for each six-vertex type in Section 3."""
    gram = gram_matrices()
    vertices = range(6)
    edges = list(combinations(vertices, 3))

    def bit(triple):
        return 1 << edges.index(tuple(sorted(triple)))

    quartets = [
        sum(bit(t) for t in combinations(q, 3)) for q in combinations(vertices, 4)
    ]
    orders = []
    for order in permutations(vertices):
        pairs = list(combinations(order[:4], 2))
        root = [bit(t) for t in combinations(order[:4], 3)]
        left = [bit(t + (order[4],)) for t in pairs]
        right = [bit(t + (order[5],)) for t in pairs]
        relabel = [bit(t) for t in combinations(order, 3)]
        orders.append((root, left, right, relabel))

    seen = bytearray(1 << 20)
    best = None
    types = 0
    for system in range(1 << 20):
        if seen[system] or any(system & q == q for q in quartets):
            continue
        types += 1
        bad = sum((system & q).bit_count() == 3 for q in quartets)
        total = 0
        for root, left, right, relabel in orders:
            seen[code(system, relabel)] = 1
            matrix = gram.get(code(system, root))
            if matrix is not None:
                i, j = code(system, left), code(system, right)
                total += matrix[i][i] + 15 * matrix[i][j]

        # Multiply the corrected score by 5 * 10^12 to clear denominators.
        score = (5 * 57 * system.bit_count() - 323 * bad) * 10**12 + 5 * total
        assert score < 402 * 5 * 10**12, (system, score)
        if best is None or score > best:
            best = score

    assert types == 964 and sum(seen) == 477965
    maximum = Fraction(best, 5 * 10**12)
    assert maximum == Fraction(62739475353, 156250000)
    print(f"Checked {types} types covering {sum(seen):,} labeled systems.")
    print(f"Maximum corrected score = {maximum} < 402.")
    print("Certificate passed. D - B/5 < 402 contradicts D >= 408 and B <= 30.")


if __name__ == "__main__":
    check_layers()
    check_squares()
