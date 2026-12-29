#!/usr/bin/env python3
"""P5, second part: a lattice of cubes over a shape that cuts through them (ADR 0028). Linear elasticity as in lattice.py.

A bar, 1 across and 4 long, square or round, lies askew in the lattice. Each cube counts with the part of it that is
filled: its mean deformation is that of the filled part, and what resists buckling goes with the second moments of that
part. How stiff the bar is against bending, both ways, and twisting, as a part of what it should be. Needs numpy.
usage: lattice_cut.py [cubes across...], 2 and 3 when none are given, about 5 s; 4 takes a minute."""
import os, sys
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np

SIGNS = np.array([[2 * (b >> a & 1) - 1 for a in range(3)] for b in range(8)], float)
BENT, TWISTED = 1.6, 0.3


def parts(x):
    """How much of each corner of a cube from -1 to 1 there is at places x, and how that changes along each side."""
    f = 1 + SIGNS[None] * x[:, None]
    n = f.prod(2) / 8
    d = np.stack([SIGNS[None, :, a] * np.delete(f, a, 2).prod(2) / 8 for a in range(3)], 2)
    return n, d


def turned(angles):
    m = np.eye(3)
    for a, t in enumerate(angles):
        r, s = (a + 1) % 3, (a + 2) % 3; q = np.eye(3); c, z = np.cos(t), np.sin(t)
        q[r, r] = q[s, s] = c; q[r, s] = -z; q[s, r] = z; m = q @ m
    return m


def bar(h, way, round_, nu, fine):
    G = 1.0; E = 2 * G * (1 + nu); K = E / (3 * (1 - 2 * nu))
    Q = turned(way)                                          # its columns: the bar's own directions
    middle = np.array([0.13, 0.29, 0.41]) * h                # not in step with the lattice
    inside = lambda p: ((np.abs(p[:, 0]) < 2) & ((p[:, 1] ** 2 + p[:, 2] ** 2 < 0.25) if round_ else (np.abs(p[:, 1:]) < 0.5).all(1)))
    g = (np.arange(fine) + 0.5) / fine * 2 - 1
    sub = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    reach = int(np.ceil((np.abs(Q) @ np.array([2, 0.5, 0.5])).max() / h)) + 2
    N, D = parts(sub)
    cells = {}
    for i in range(-reach, reach):
        for j in range(-reach, reach):
            for k in range(-reach, reach):
                at = (np.array([i, j, k]) + 0.5) * h
                if np.linalg.norm(at @ Q - np.clip(at @ Q, [-2, -.5, -.5], [2, .5, .5])) > h: continue
                x = at + sub * h / 2 - middle
                s = inside(x @ Q)
                if s.any(): cells[i, j, k] = s
    points = {}
    corner = lambda c, b: points.setdefault((c[0] + (b & 1), c[1] + (b >> 1 & 1), c[2] + (b >> 2 & 1)), len(points))
    ids = {c: [corner(c, b) for b in range(8)] for c in cells}
    n = len(points); A = np.zeros((3 * n, 3 * n)); filled = 0.0
    for c, s in cells.items():
        part = s.mean(); V = part * h ** 3; filled += V
        d = D[s].mean(0) * 2 / h
        B = np.zeros((9, 24))
        for b in range(8):
            for r in range(3): B[3 * r:3 * r + 3, 3 * b + r] = d[b]
        sym = 0.5 * (B + B[[0, 3, 6, 1, 4, 7, 2, 5, 8]]); tr = B[0] + B[4] + B[8]; dev = sym.copy()
        for r in (0, 4, 8): dev[r] -= tr / 3
        k = V * (2 * G * dev.T @ dev + K * np.outer(tr, tr))
        x = sub[s]; m = 3 * part * ((x - x.mean(0)) ** 2).mean(0)              # 1 for a full cube
        for a, b, o in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            w = SIGNS[:, a] * SIGNS[:, b] / 8
            for r in range(3):
                q = np.zeros(24); q[r::3] = w
                much = BENT * (m[b] if r == a else m[a]) if r != o else TWISTED * (m[a] + m[b]) / 2
                k += 2 * G * h * max(much, 1e-3 * part) * np.outer(q, q)
        for r in range(3):
            q = np.zeros(24); q[r::3] = SIGNS.prod(1) / 8
            k += 2 * G * h * max(TWISTED * m.min(), 1e-3 * part) * np.outer(q, q)
        dof = np.array([3 * i + a for i in ids[c] for a in range(3)])
        A[np.ix_(dof, dof)] += k
    X = np.array(sorted(points, key=points.get), float) * h
    def look(p):
        """The rows that give the movement of places p, in the lattice's directions."""
        p = p + middle; c = np.floor(p / h).astype(int); f, _ = parts((p / h - c) * 2 - 1)
        rows = np.zeros((len(p), n))
        for i, q in enumerate(c):
            for b in range(8):
                t = (q[0] + (b & 1), q[1] + (b >> 1 & 1), q[2] + (b >> 2 & 1))
                if t in points: rows[i, points[t]] += f[i, b]
        return rows
    e = (np.arange(24) + 0.5) / 24 - 0.5
    yz = np.stack(np.meshgrid(e, e, indexing='ij'), -1).reshape(-1, 2)
    if round_: yz = yz[(yz ** 2).sum(1) < 0.25]
    at = lambda s, eps=0: np.column_stack([np.full(len(yz), s - eps * np.sign(s)), yz]) @ Q.T
    area = np.pi / 4 if round_ else 1.0
    out = []
    ends = look(at(2.0, 1e-9)), look(at(-2.0, 1e-9)); some = look(at(1.0)), look(at(-1.0))
    R = np.zeros((3 * n, 6)); Y = X - X.mean(0)
    for a in range(3): R[a::3, a] = 1
    for a, (r, s) in enumerate(((0, 1), (1, 2), (2, 0))): R[r::3, 3 + a] = -Y[:, s]; R[s::3, 3 + a] = Y[:, r]
    R = np.linalg.qr(R)[0]; M = A + np.trace(A) / (3 * n) * R @ R.T
    for load in ('bent', 'bent', 'twisted'):
        y, z = yz.T
        if load == 'twisted': t = np.column_stack([0 * y, -z, y])
        elif not out: t = np.column_stack([y, 0 * y, 0 * y])
        else: t = np.column_stack([z, 0 * y, 0 * y])
        t = t * area / len(yz) @ Q.T
        f = (ends[0].T @ t - ends[1].T @ t).reshape(-1)
        f = f - R @ (R.T @ f)
        u = np.linalg.solve(M, f).reshape(-1, 3)
        def turn(rows):
            v = rows @ u @ Q
            if load == 'twisted': return (v[:, 2] * y - v[:, 1] * z).sum() / (y * y + z * z).sum()
            a = y if not out else z
            return (v[:, 0] * a).sum() / (a * a).sum()
        rate = (turn(some[0]) - turn(some[1])) / 2
        I = (yz[:, 0] ** 2).mean() * area
        exact = {'bent': E * I, 'twisted': G * (np.pi / 32 if round_ else 0.140577014955)}[load]
        moment = I if load == 'bent' else 2 * I
        out.append(moment / exact / rate)
    return out + [filled / 4 / area, len(cells), n]


if __name__ == '__main__':
    ns = [int(a) for a in sys.argv[1:]] or [2, 3]
    for name, way in (('along', (0, 0, 0)), ('turned by 25° about itself', (0.436, 0, 0)), ('askew by 45°', (0, 0, 0.785)), ('askew every way', (0.4, 0.5, 0.6))):
        for round_ in (0, 1):
            for nu in (0.3, 0.4999):
                line = f'{name:28s}{"round " if round_ else "square"} nu {nu:6.4f} '
                for n in ns:
                    a = bar(1 / n, way, round_, nu, 10)
                    line += f' | {n} across: bent {a[0]:.3f} {a[1]:.3f} twisted {a[2]:.3f} ({a[4]} cubes)'
                print(line, flush=True)
