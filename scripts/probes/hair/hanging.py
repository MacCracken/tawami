#!/usr/bin/env python3
"""Where a naturally curved rod hangs that is held at its upper end: the second calculation for hair (phase 8.1).

    python3 scripts/probes/hair/hanging.py                    # the rods of Miller and others, 2014, and hair

The weight below each place is known, so the force in the rod is, too, and only its moment is left: M' = -d3 x (w s z),
with M = 0 at the free end. So one integrates from there upwards (Runge and Kutta, fourth order), and looks for the
direction of the free end with which the rod ends upright in its clamp, by Newton's method. Several shapes may do that, one
in a plane and others that wind. The one with the least energy is the answer. Nothing here is taken from tawami.

Rods: Miller, Lazarus, Audoly and Reis, Shapes of a Suspended Curly Hair, Physical Review Letters 112, 068103, 2014.
"""
import math
import numpy as np


def rise(way, bend, twist, curved, weight, length, n):
    """From the free end up. way: how the tip leans, and how it is turned about itself. Everything for each pair of them
    at once: the frame at the clamp, the height of the tip below it, and the energy."""
    lean, turn = way
    c, s, cp, sp = np.cos(lean), np.sin(lean), np.cos(turn), np.sin(turn)
    zero = np.zeros_like(c)
    d3 = np.stack([s, zero, c])
    a, b = np.stack([c, zero, -s]), np.stack([zero, zero + 1, zero])
    d1, d2 = cp * a + sp * b, cp * b - sp * a
    y = np.concatenate([d1, d2, d3, np.zeros((5,) + c.shape)])

    def slope(at, y):
        d1, d2, d3, m = y[0:3], y[3:6], y[6:9], y[11:14]
        k1, k2, k3 = (m * d1).sum(0) / bend + curved, (m * d2).sum(0) / bend, (m * d3).sum(0) / twist
        k = k1 * d1 + k2 * d2 + k3 * d3
        cross = lambda p, q: np.stack([p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]])
        force = weight * at
        e = 0.5 * (bend * ((k1 - curved) ** 2 + k2 ** 2) + twist * k3 ** 2) - force * d3[2]
        return np.concatenate([cross(k, d1), cross(k, d2), cross(k, d3), d3[2:3], e[None],
                               np.stack([-d3[1] * force, d3[0] * force, 0 * force * d3[0]])])
    h = length / n
    for i in range(n):
        at = i * h
        a = slope(at, y)
        b = slope(at + h / 2, y + h / 2 * a)
        c = slope(at + h / 2, y + h / 2 * b)
        d = slope(at + h, y + h * c)
        y = y + h / 6 * (a + 2 * b + 2 * c + d)
    return y


def newton(way, end, rounds):
    """Moves each way towards one with which the rod ends upright."""
    for _ in range(rounds):
        y, e = end(way), 1e-6
        g = y[6:8]
        ja = (end(way + np.array([[e], [0]]))[6:8] - g) / e
        jb = (end(way + np.array([[0], [e]]))[6:8] - g) / e
        det = ja[0] * jb[1] - ja[1] * jb[0]
        det = np.where(abs(det) < 1e-12, 1e-12, det)
        step = -np.stack([(g[0] * jb[1] - g[1] * jb[0]) / det, (ja[0] * g[1] - ja[1] * g[0]) / det])
        size = np.sqrt((step ** 2).sum(0))
        way = way + step * np.minimum(1.0, 0.4 / np.maximum(size, 1e-300))
    return way


def winding(bend, twist, curved, weight, length, from_, n=240):
    """Shapes that wind, with a rod of the length `from_`, which then grows: the longer it is, the harder it is to hit from
    below."""
    at = lambda l, n: lambda w: rise(w, bend, twist, curved, weight, l, n)
    tilts, turns = np.linspace(0.05, math.pi - 0.05, 16), np.linspace(-math.pi, math.pi, 16, endpoint=False) + 0.01
    way = np.stack([g.ravel() for g in np.meshgrid(tilts, turns, indexing='ij')])
    way = newton(way, at(from_, 40), 12)
    y, few = at(from_, 40)(way), {}
    for i in np.nonzero((abs(y[6]) + abs(y[7]) < 1e-2) & (y[8] > 0))[0]:
        few.setdefault((round(y[10, i] / (bend / from_), 2), round(y[9, i] / from_, 2)), way[:, i])
    if not few: return np.zeros((2, 0))
    way = np.stack(list(few.values()), axis=1)
    for l in np.linspace(from_, length, 1 + math.ceil((length / from_ - 1) / 0.04))[1:]: way = newton(way, at(l, 80), 3)
    return newton(way, at(length, n), 5)


def flat(bend, twist, curved, weight, length, n=240):
    """Shapes in a plane. It is turned by a quarter there, and only the lean is unknown: wherever the clamp's changes sign,
    halved 50 times. The clamp may turn over between two leans that hardly differ, so they are taken closer together."""
    clamp = lambda a: rise(np.stack([a, 0 * a + math.pi / 2]), bend, twist, curved, weight, length, n)[6:9:2]
    tilts = np.linspace(0.001 - math.pi, math.pi - 0.001, 1600)
    y = clamp(tilts)
    for _ in range(20):
        far = np.nonzero((y[:, 1:] * y[:, :-1]).sum(0) < 0.9)[0]
        if not len(far): break
        more = (tilts[far] + tilts[far + 1]) / 2
        order = np.argsort(np.concatenate([tilts, more]))
        tilts, y = np.concatenate([tilts, more])[order], np.concatenate([y, clamp(more)], axis=1)[:, order]
    i = np.nonzero((y[0, 1:] * y[0, :-1] < 0) & (y[1, 1:] > 0))[0]
    low, high, sign = tilts[i], tilts[i + 1], np.sign(y[0, i])
    for _ in range(50 if len(i) else 0):
        mid = (low + high) / 2
        same = np.sign(clamp(mid)[0]) == sign
        low, high = np.where(same, mid, low), np.where(same, high, mid)
    return np.array([low, 0 * low + math.pi / 2])


def judge(way, bend, twist, curved, weight, length, n=240):
    """All of these that end upright, by energy: (energy, how far the tip is below the clamp, 1 when it winds)."""
    y = rise(way, bend, twist, curved, weight, length, n)
    found = {}
    for i in np.nonzero((abs(y[6]) + abs(y[7]) < 1e-9) & (y[8] > 0))[0]:
        key = (round(y[10, i] / (bend / length), 4), round(y[9, i] / length, 4))
        found.setdefault(key, (y[10, i], y[9, i], int(abs(math.cos(way[1, i])) > 1e-4)))
    return sorted(found.values())


def part(k, *of):
    return flat(*of) if k == 0 else winding(*of, of[4] * k / 8)


if __name__ == '__main__':
    from multiprocessing import Pool
    r, young, rho = 0.00155, 1290e3, 1200.0
    bend, weight = young * math.pi * r ** 4 / 4, rho * math.pi * r * r * 9.81
    print(f'silicone rods: bend {bend:.4e} N m2, weight {weight:.5f} N/m')
    cases = [(f'curved {c:5.1f}/m, {100 * l:4.0f} cm', bend, bend * 2 / 3, c, weight, l)
             for c in (16.6, 38.0, 56.2) for l in (0.05, 0.1, 0.15, 0.2)]
    bend, weight = 8e-9, 6.5e-6 * 9.81
    top = (weight / bend / 0.2391) ** (1 / 3)
    cases += [(f'hair curved {c:5.1f}/m, 28 cm', bend, bend * 2 / 3, c, weight, 0.28) for c in (5.0, 20.0, 38.7, 60.0, 100.0)]
    # Nothing winds that is short or hardly curved.
    do = [(i, k) for i, c in enumerate(cases) for k in (0, 2, 3, 4, 5, 6, 8)
          if k == 0 or (c[4] / c[1] / c[3] ** 3 < 0.3 and c[3] * c[5] > 3)]
    do.sort(key=lambda t: -t[1])
    with Pool(8) as p: ways = p.starmap(part, [(k, *cases[i][1:]) for i, k in do], 1)
    for i, c in enumerate(cases):
        all_ = judge(np.concatenate([w for w, (j, _) in zip(ways, do) if j == i], axis=1), *c[1:])
        print(f'  {c[0]}: tip', ', '.join(f'{100 * h:.4f} cm {"winding" if o else "in a plane"}' for _, h, o in all_[:3]))
    print(f'hair winds when it is curved by more than {top:.1f}/m, a radius of {100 / top:.1f} cm')
