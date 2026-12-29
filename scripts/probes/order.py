#!/usr/bin/env python3
"""P2: compares where the solver's points come to rest with a second calculation.

The second calculation knows nothing of time or steps. It looks for the place where the energy of springs, bending and
height is smallest, by Newton's method, until no force is left.   python3 order.py   (needs numpy, and build/order)
"""
import os, struct, subprocess
from concurrent.futures import ThreadPoolExecutor
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

G = 9.81


def case(n, mm=0):
    """rest places, masses (0: held), springs (a, b, stiffness), bends (a, b, c, stiffness)"""
    if n == 0:
        x = np.array([[0, -i * 0.05, 0] for i in range(21)], float)
        return x, np.array([0] + [1 / 400] * 20), [(i, i + 1, 20000.0) for i in range(20)], []
    if n == 1:
        d, k = mm / 1000, 40 // mm
        x = np.array([[(i - 1) * d, 0, 0] for i in range(k + 2)], float)
        m = np.array([0, 0] + [0.15 * 0.02 * d] * k)
        return x, m, [(i, i + 1, 1000 * 0.02 / d) for i in range(1, k + 1)], [(i, i + 1, i + 2, 5e-6 * 0.02 / d**3) for i in range(k)]
    d = 0.04
    x = np.array([[(i % 13) * d * 0.98, 0, (i // 13) * d * 0.98] for i in range(169)], float)
    m = np.full(169, 0.15 * d * d)
    m[[0, 12]] = 0
    s, b = [], []
    for i in range(169):
        if i % 13 < 12: s.append((i, i + 1, 1000.0))
        if i < 156: s.append((i, i + 13, 1000.0))
        if i % 13 < 12 and i < 156: s += [(i, i + 14, 40.0), (i + 1, i + 13, 40.0)]
        if i % 13 < 11: b.append((i, i + 1, i + 2, 0.003125))
        if i < 143: b.append((i, i + 13, i + 26, 0.003125))
    return x, m, s, b


def forces(x, rest, m, s, b):
    n = len(x)
    g, H = np.zeros(3 * n), np.zeros((3 * n, 3 * n))
    e = G * (m @ x[:, 1])
    g[1::3] = G * m
    I = np.eye(3)
    for a, c, k in s:
        L = np.linalg.norm(rest[a] - rest[c])
        d = x[a] - x[c]
        l = np.linalg.norm(d)
        u = d / l
        e += k / 2 * (l - L) ** 2
        f = k * (l - L) * u
        h = k * (np.outer(u, u) + (1 - L / l) * (I - np.outer(u, u)))
        for p, sp in ((a, 1), (c, -1)):
            g[3 * p:3 * p + 3] += sp * f
            for q, sq in ((a, 1), (c, -1)): H[3 * p:3 * p + 3, 3 * q:3 * q + 3] += sp * sq * h
    for a, c, d, k in b:
        v = x[a] - 2 * x[c] + x[d]
        e += k / 2 * v @ v
        for p, sp in ((a, 1), (c, -2), (d, 1)):
            g[3 * p:3 * p + 3] += sp * k * v
            for q, sq in ((a, 1), (c, -2), (d, 1)): H[3 * p:3 * p + 3, 3 * q:3 * q + 3] += sp * sq * k * I
    return e, g, H


def rest_place(start, rest, m, s, b):
    x = start.copy()
    free = np.repeat(m > 0, 3)
    for turns in range(60):
        e, g, H = forces(x, rest, m, s, b)
        left = np.abs(g[free]).max()
        if left < 1e-13: break
        A = H[np.ix_(free, free)]
        more = 0.0
        while True:                                  # no valley yet: lean towards going straight down
            try: L = np.linalg.cholesky(A + more * np.eye(len(A))); break
            except np.linalg.LinAlgError: more = max(10 * more, 1e-3)
        step = np.zeros(x.size)
        step[free] = np.linalg.solve(L.T, np.linalg.solve(L, -g[free]))
        t = 1.0
        while t > 1e-6 and forces(x + (t * step).reshape(-1, 3), rest, m, s, b)[0] > e + 1e-18: t /= 2
        x = x + (t * step).reshape(-1, 3)
    return x, left


def run(job):
    out = subprocess.run(["build/order"] + [str(v) for v in job], capture_output=True, text=True, check=True).stdout
    return np.array([[struct.unpack("<d", struct.pack("<q", int(w)))[0] for w in l.split()] for l in out.splitlines()])


# Each cloth is compared with the resting place next to it: a cloth can rest in more than one set of folds.
KINDS = [("tape", 0, 0, [5, 10, 20, 40, 80]), ("cloth hung at two corners", 2, 0, [5, 10, 20, 40, 80]),
         ("strip that bends, points 8 mm apart", 1, 8, [5, 20, 80, 320]), ("the same, 4 mm apart", 1, 4, [5, 20, 80, 320]),
         ("the same, 2 mm apart", 1, 2, [5, 20, 80, 320, 1280])]
jobs = [(n, k, mm) for _, n, mm, steps in KINDS for k in steps]
with ThreadPoolExecutor(4) as pool: got = dict(zip(jobs, pool.map(run, jobs)))
for name, n, mm, steps in KINDS:
    rest, m, s, b = case(n, mm)
    print(name)
    last = None
    for k in steps:
        exact, left = rest_place(got[n, k, mm], rest, m, s, b)
        off = np.linalg.norm(got[n, k, mm] - exact, axis=1).max() * 1000
        print(f"  {k:4d} small steps: {off:10.5f} mm off; the lowest point rests at {exact[:, 1].min() * 1000:.3f} mm (force left {left:.0e} N)"
              + (f"; {last / off:.2f} times better" if last else ""), flush=True)
        last = off
print(f"the tape by its formula: {-1000 - 210 * G / (400 * 20000) * 1000:.3f} mm")
