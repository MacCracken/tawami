#!/usr/bin/env python3
"""The second calculation for soft solids (phase 4.2): where a block of cubes rests, and with which forces, by Newton's method
on its energy. The energy is that of ADR 0029. Its slope comes from the energy itself with complex numbers (Squire and Trapp 1998), and
how that changes from differences of slopes. It shares no code with tawami, and prints the numbers that tests/rubber-rest.tcyr expects.
Needs numpy. usage: solid.py, about a minute"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np

SIGNS = np.array([[2 * (b >> a & 1) - 1 for a in range(3)] for b in range(8)], float)
PAIRS = ((0, 1, 2), (1, 2, 0), (2, 0, 1))


class Block:
    """A block of n cubes along each side, from (0, 0, 0) on. Every cube is full."""
    def __init__(self, sides, n, density, young, poisson):
        self.n, self.h = n, np.array(sides) / n
        ns = np.array(n) + 1
        self.X = np.array([[i, j, k] for i in range(ns[0]) for j in range(ns[1]) for k in range(ns[2])]) * self.h
        number = lambda i, j, k: (i * ns[1] + j) * ns[2] + k
        self.cubes = np.array([[number(i + (b & 1), j + (b >> 1 & 1), k + (b >> 2 & 1)) for b in range(8)]
                               for i in range(n[0]) for j in range(n[1]) for k in range(n[2])])
        self.V = self.h.prod()
        self.mass = np.zeros(len(self.X)); np.add.at(self.mass, self.cubes, density * self.V / 8)
        self.G = young / (2 * (1 + poisson)); self.L = young * poisson / ((1 + poisson) * (1 - 2 * poisson))
        self.bend = 4 * (1 + poisson) / (3 * (1 + poisson ** 2))

    def energy(self, x):
        """The energy of each cube, whose points are x[cube, 8, 3]. Works for complex places too."""
        F = np.einsum('cbi,ba->cia', x, SIGNS / (4 * self.h))
        J = np.linalg.det(F); G, L = self.G, self.L
        W = G / 2 * ((F * F).sum((1, 2)) - 3) + L / 4 * (J * J - 1) - (L / 2 + G) * np.log(J)
        R = F                                       # the turn: for complex numbers by an iteration, which is smooth
        for _ in range(12): R = 0.5 * (R + np.swapaxes(np.linalg.inv(R), 1, 2))
        W = W * self.V
        def buckles(sign, much):
            q = np.einsum('cbi,b->ci', x, sign / 8)
            return ((np.einsum('ci,cia->ca', q, R) ** 2) * much).sum(1)
        for a, b, o in PAIRS:
            much = np.zeros(3)
            much[a] = self.bend / self.h[a] ** 2; much[b] = self.bend / self.h[b] ** 2
            much[o] = 0.15 * (1 / self.h[a] ** 2 + 1 / self.h[b] ** 2)
            W = W + buckles(SIGNS[:, a] * SIGNS[:, b], much * G * self.V)
        return W + buckles(SIGNS.prod(1), np.full(3, 0.3 * G * self.V * (1 / self.h ** 2).mean()))

    def slope(self, x):
        g = np.zeros((len(x), 24)); e = 1e-30
        for i in range(24):
            y = x.astype(complex); y[:, i // 3, i % 3] += 1j * e
            g[:, i] = self.energy(y).imag / e
        return g

    def rest(self, gravity, held, x=None, load=None, steps=1):
        """The resting place: points where `held` stay where x has them. gravity: m/s². load: forces on points."""
        x = self.X.copy() if x is None else x.copy()
        free = np.repeat(~held, 3); n = len(x)
        f = np.outer(self.mass, gravity) + (0 if load is None else load)
        for s in range(1, steps + 1):
            for turn in range(40):
                g = self.slope(x[self.cubes]); dof = (self.cubes[:, :, None] * 3 + np.arange(3)).reshape(-1, 24)
                r = f.reshape(-1) * s / steps - np.bincount(dof.reshape(-1), g.reshape(-1), 3 * n)
                if np.abs(r[free]).max() < 1e-13 * (np.abs(f).sum() + 1e-3) + 1e-13: break
                K = np.zeros((3 * n, 3 * n)); d = 1e-6 * self.h.min()
                for i in range(24):
                    y = x[self.cubes].copy(); y[:, i // 3, i % 3] += d; z = x[self.cubes].copy(); z[:, i // 3, i % 3] -= d
                    np.add.at(K, (dof, dof[:, i][:, None]), (self.slope(y) - self.slope(z)) / (2 * d))
                step = np.zeros(3 * n); step[free] = np.linalg.solve(K[np.ix_(free, free)], r[free])
                long = np.abs(step).max(); step *= min(1, 0.5 * self.h.min() / long)
                x += step.reshape(-1, 3)
                if long < 1e-14: break
        g = self.slope(x[self.cubes]); dof = (self.cubes[:, :, None] * 3 + np.arange(3)).reshape(-1, 24)
        self.forces = np.bincount(dof.reshape(-1), g.reshape(-1), 3 * n).reshape(-1, 3)
        return x


if __name__ == '__main__':
    down = np.array([0, -9.81, 0])
    for name, young, poisson in (('rubber', 4450000.0, 0.4997), ('jelly', 20000.0, 0.45), ('foam', 20000.0, 0.1)):
        b = Block((0.03, 0.02, 0.01), (3, 2, 1), 1091.0, young, poisson)
        x = b.rest(down, b.X[:, 0] < 1e-9, steps=2)
        print(f'{name}: a bar of 3 cm, held at one end: the corner at (3, 0, 0) cm comes to', *(f'{v:.15f}' for v in x[3 * 6]))
    b = Block((0.02, 0.02, 0.02), (2, 2, 2), 1000.0, 1000000.0, 0.49)
    ends = (b.X[:, 0] < 1e-9) | (b.X[:, 0] > 0.02 - 1e-9)
    x = b.X.copy(); x[:, 0] *= 0.9
    x = b.rest(np.zeros(3), ends, x)
    print(f'a cube of soft rubber, 2 cm, pressed by a tenth: {-b.forces[b.X[:, 0] > 0.019, 0].sum():.17g} N')
    b = Block((0.04, 0.02, 0.02), (4, 2, 2), 1091.0, 50000.0, 0.45)
    ends = (b.X[:, 0] < 1e-9) | (b.X[:, 0] > 0.04 - 1e-9)
    x = b.X.copy(); y, z = x[:, 1] - 0.01, x[:, 2] - 0.01
    a = 0.25 * b.X[:, 0] / 0.04
    x[:, 1] = 0.01 + np.cos(a) * y - np.sin(a) * z; x[:, 2] = 0.01 + np.sin(a) * y + np.cos(a) * z
    x = b.rest(np.zeros(3), ends, x)
    end = b.X[:, 0] > 0.039
    print(f'a bar of jelly, twisted by a quarter of a radian: {(b.forces[end, 2] * (x[end, 1] - 0.01) - b.forces[end, 1] * (x[end, 2] - 0.01)).sum():.15g} N·m')
