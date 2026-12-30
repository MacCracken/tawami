#!/usr/bin/env python3
"""The other calculation for tearing (phase 5.2): how hard a flat net with a slit across its middle can be pulled by its two ends until the
energy that it gives away, when the slit grows by a mesh at either end, is what tearing it takes. All forces at once, from a full system
of equations for small strains. It shares no code with tawami, and prints the numbers that tests/rip.tcyr expects: they lie between
what the last mesh gave away and what the next one will. Needs numpy. usage: slit.py, a second or two"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np


def threads(along, across, shear):
    """How stiff the threads of square meshes have to be, so that a strip has these numbers (src/cloth.cyr says why)."""
    a, c = along, across
    for turn in range(60): a, c = along + shear ** 2 / c, across + shear ** 2 / a
    return a - shear, c - shear


def pulled(m, n, side, along, across, shear, half):
    """The energy in a net of m by n meshes that is made longer by all of its length, and the pull for each metre of its width.
    half: the slit goes through 2·half + 1 points in the middle; -1 for none."""
    A, C = threads(along, across, shear)
    points = (m + 1) * (n + 1)
    twin = {}
    for i in range(m // 2 - half, m // 2 + half + 1): twin[i] = points + len(twin)
    size = 2 * (points + len(twin))
    K = np.zeros((size, size))

    def spring(u, v, stiff, way):
        for c in range(2):
            for d in range(2):
                k = stiff * way[c] * way[d]
                K[2 * u + c, 2 * u + d] += k; K[2 * v + c, 2 * v + d] += k
                K[2 * u + c, 2 * v + d] -= k; K[2 * v + c, 2 * u + d] -= k

    def point(i, j, mesh): return twin[i] if j == n // 2 and mesh == j - 1 and i in twin else j * (m + 1) + i
    q = 0.5 ** 0.5
    for j in range(n):
        for i in range(m):                             # half of each side belongs to each of the two meshes at it
            a, b, c, d = point(i, j, j), point(i + 1, j, j), point(i, j + 1, j), point(i + 1, j + 1, j)
            for u, v, stiff, way in ((a, b, A / 2, (1, 0)), (c, d, A / 2, (1, 0)), (a, c, C / 2, (0, 1)), (b, d, C / 2, (0, 1)),
                                     (a, d, shear, (q, q)), (b, c, shear, (-q, q))): spring(u, v, stiff, way)
    top = range(n * (m + 1), points)
    held = [2 * k + c for k in list(range(m + 1)) + list(top) for c in (0, 1)]
    free = np.setdiff1d(np.arange(size), held)
    u = np.zeros(size)
    for k in top: u[2 * k + 1] = n * side
    u[free] = np.linalg.solve(K[np.ix_(free, free)], -K[np.ix_(free, held)] @ u[held])
    f = K @ u
    return 0.5 * u @ f, sum(f[2 * k + 1] for k in top) / (m * side)


if __name__ == '__main__':
    side, tear = 0.01, 1.0                             # meshes of 1 cm, torn by 1 N in the trouser test: 2 J for each metre
    for half, shear in ((1, 1000.0), (3, 100.0)):
        less, now, more = [pulled(16, 16, side, 5000.0, 5000.0, shear, h) for h in (half - 1, half, half + 1)]
        last, next = (less[0] - now[0]) / (2 * side), (now[0] - more[0]) / (2 * side)
        at = lambda gives: (2 * tear / gives) ** 0.5 * now[1]
        print('slit of %2d points, shear %4.0f N/m: %.0f N/m (the last mesh %.0f, the next one %.0f)'
              % (2 * half + 1, shear, at((last + next) / 2), at(last), at(next)))
