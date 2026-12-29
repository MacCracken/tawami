#!/usr/bin/env python3
"""Two rules for bending that tawami doesn't use, and why (note 005). Needs numpy; runs for a few seconds.

1. The hinges of Bergou and others (2006), as they are: the energy of a net that is bent gently, over that of a plate
   with the same B, B/2·κ² for each square metre. A plate gives 1 for a cylinder in every direction.
2. How fast a clamped strip of 4 cm settles with 20 small steps in a frame. Along its length: with springs alone, which
   is all there is when b is pulled to the line between a and c, and with b pulled to the middle of a and c
   (a - 2b + c) besides. Across its length only bending acts, and both rules are the same.
"""
import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np


def net(n, turns):
    """n x n square meshes of side 1, each cut by a diagonal: all the same way, or by turns."""
    points = np.array([[i, 0.0, j] for j in range(n + 1) for i in range(n + 1)])
    triangles = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            b, c, d = a + 1, a + n + 1, a + n + 2
            triangles += [(a, b, c), (b, d, c)] if turns and (i + j) % 2 else [(a, b, d), (a, d, c)]
    return points, triangles, 1.0


def equal_sides(n):
    """Triangles whose sides are all 1."""
    high = 3**0.5 / 2
    points = np.array([[i + (j % 2) / 2, 0.0, j * high] for j in range(n + 1) for i in range(n + 1)])
    triangles = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            b, c, d = a + 1, a + n + 1, a + n + 2
            triangles += [(a, b, d), (a, d, c)] if j % 2 else [(a, b, c), (b, d, c)]
    return points, triangles, high


def hinges(points, triangles, bent, inside):
    """The energy of all hinges whose middle is inside, for B = 1."""
    edges = {}
    for t in triangles:
        for k in range(3):
            edges.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append(t[(k + 2) % 3])
    x = points.copy()
    x[:, 1] = bent
    cot = lambda u, v: np.dot(u, v) / np.linalg.norm(np.cross(u, v))
    energy = 0.0
    for (a, b), others in edges.items():
        if len(others) < 2 or not inside((points[a] + points[b]) / 2):
            continue
        c, d = others
        e = points[b] - points[a]
        c1, c2 = cot(e, points[c] - points[a]), cot(e, points[d] - points[a])
        c3, c4 = cot(-e, points[c] - points[b]), cot(-e, points[d] - points[b])
        area = sum(np.linalg.norm(np.cross(e, points[p] - points[a])) for p in (c, d)) / 2
        k = (c3 + c4) * x[a] + (c1 + c2) * x[b] - (c1 + c3) * x[c] - (c2 + c4) * x[d]
        energy += 0.5 * 3 / area * np.dot(k, k)
    return energy


def slowest(links, springs, middle, stiff=1e-7, h=1 / 1200, drag=5.0, learn=2.5):
    """Growth (+) or decay (-) for each second of the slowest movement of a clamped strip of 4 cm x 2 cm."""
    l, n = 0.04 / links, links
    mass = np.full(n, 0.15 * 0.02 * l)
    mass[-1] /= 2
    w = np.diag(1 / mass)
    j = (np.eye(n) - np.eye(n, k=-1))[: n * springs]
    soft = np.full(n * springs, l / (1000 * 0.02))
    if middle:
        rule = np.zeros((n, n))
        for i in range(n):  # the middle of rule i is point i; points -1 and 0 are clamped
            for p, k in ((i - 1, 1), (i, -2), (i + 1, 1)):
                if p >= 1:
                    rule[i, p - 1] += k / l**2
        j = np.vstack([j, rule])
        soft = np.r_[soft, 1 / (stiff * l) / np.where(np.arange(n) == 0, 2, 1)]
    count = len(soft)
    a = j @ w @ j.T + np.diag(soft) / h**2
    one_pass = np.linalg.inv(np.tril(a))
    eye, zero = np.eye(n), np.zeros((n, n))
    falls = np.hstack([eye, h * eye, h * h * w @ j.T])
    d = -one_pass @ (j @ falls + np.hstack([np.zeros((count, 2 * n)), np.diag(soft)]))
    x = falls + w @ j.T @ d
    v = (x - np.hstack([eye, zero, np.zeros((n, count))])) * np.exp(-drag * h) / h
    p = np.hstack([np.zeros((count, 2 * n)), np.eye(count)]) + learn * h * d / h**2
    return np.log(np.abs(np.linalg.eigvals(np.vstack([x, v, p]))).max()) / h


if __name__ == "__main__":
    print("the hinges' energy over a plate's")
    print(f"{'':26s}{'along a thread':>16s}{'at 45 degrees':>16s}{'a dome (4)':>12s}")
    small = 1e-4
    for name, (points, triangles, high) in {
        "net, diagonals one way": net(40, False),
        "net, diagonals by turns": net(40, True),
        "equal sides": equal_sides(40),
    }.items():
        low = np.array([8 - 1e-9, 0, 8 * high - 1e-9])
        inside = lambda p: low[0] <= p[0] < low[0] + 24 and low[2] <= p[2] < low[2] + 24 * high
        plate = 0.5 * small**2 * 24 * 24 * high
        x, z = points[:, 0], points[:, 2]
        shapes = (x**2, (x + z) ** 2 / 2, x**2 + z**2)
        print(f"{name:26s}" + "".join(
            f"{hinges(points, triangles, small * s / 2, inside) / plate:{wide}.3f}" for s, wide in zip(shapes, (16, 16, 12))))
    print("\nthe slowest movement of the strip, for each second")
    print(f"{'links':>5s}{'springs alone':>16s}{'with a - 2b + c':>18s}{'across':>10s}")
    for links in (10, 20, 40):
        print(f"{links:5d}{slowest(links, 1, 0):16.3f}{slowest(links, 1, 1):18.3f}{slowest(links, 0, 1):10.3f}")
