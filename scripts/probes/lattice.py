#!/usr/bin/env python3
"""P5: which lattice answers as a solid does (phase 4.1, ADR 0028).

Linear elasticity by finite elements with a full system of equations; no code of tawami. A cube is cut into six
tetrahedra along one diagonal (six), into five by turns (five), or into both sets of five at half the weight (ten); or it isn't cut at all (whole).
The volume is counted for each tetrahedron, or for the cube. PART: how much of the resistance against a change of shape the
tetrahedra have, the rest being the cube's, by its mean deformation. An uncut cube has four ways to buckle that this doesn't
see. AIMED: how much they are resisted when the corners go to and fro within the plane of the pattern, as in bending, and out of it, as in twisting.

Four loads on a bar or a block with n cubes across, each as a part of the right answer: a bar that is bent and one that is
twisted (Saint-Venant), a block that hangs by a support that carries as its section does (Timoshenko and Goodier, section
102), and a flat pad that sticks to two plates (its stiffness over E, which has no plain formula).
Needs numpy. usage: lattice.py [n...] [kind=...] [part=...] [aim=bent,twisted] [nu=...]; without anything it prints
the table of ADR 0028, in about 15 s."""
import itertools, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np

SIX = [tuple(sum(1 << a for a in p[:k]) for k in range(4)) for p in itertools.permutations(range(3))]
FIVE = [(0, 1, 2, 4), (3, 1, 2, 7), (5, 1, 4, 7), (6, 2, 4, 7), (1, 2, 4, 7)]
OTHER = [tuple(c ^ 1 for c in t) for t in FIVE]


def cubes(shape):
    return [(i, j, k) for i in range(shape[0]) for j in range(shape[1]) for k in range(shape[2])]


def cut(kind, c):
    """The tetrahedra of a cube: corners as bits x, y, z, and a weight."""
    if kind == 'six': return [(t, 1.0) for t in SIX]
    if kind == 'five': return [(t, 1.0) for t in (FIVE if sum(c) % 2 == 0 else OTHER)]
    return [(t, 0.5) for t in FIVE + OTHER]


PART = 1.0
AIMED = None


def stiffness(kind, whole, shape, size, G, K):
    """The stiffness of a block of `shape` cubes with sides `size`, and where its points are. PART: how much of the
    resistance against a change of shape is in the tetrahedra; the rest is in the cube, by its mean deformation."""
    ns = [s + 1 for s in shape]
    number = lambda i, j, k: (i * ns[1] + j) * ns[2] + k
    X = np.array([[i * size[0], j * size[1], k * size[2]] for i in range(ns[0]) for j in range(ns[1]) for k in range(ns[2])])
    A = np.zeros((3 * len(X), 3 * len(X)))
    mass = np.zeros(len(X))
    if kind == 'whole': return whole_cubes(X, number, shape, size, G, K, A, mass)
    for c in cubes(shape):
        ids = [number(c[0] + (b & 1), c[1] + (b >> 1 & 1), c[2] + (b >> 2 & 1)) for b in range(8)]
        dof = np.array([3 * i + a for i in ids for a in range(3)])
        k = np.zeros((24, 24)); vol = np.zeros(24); all = 0.0; mean = np.zeros((9, 24))
        for t, weight in cut(kind, c):
            p = X[[ids[b] for b in t]]
            D = (p[1:] - p[0]).T
            V = weight * abs(np.linalg.det(D)) / 6
            g = np.linalg.inv(D); g = np.vstack([-g.sum(0), g])      # how each corner's part changes with place
            B = np.zeros((9, 24))                                    # the nine parts of the slope of the movement
            for a, b in enumerate(t):
                for r in range(3):
                    for s in range(3): B[3 * r + s, 3 * b + r] = g[a, s]
                mass[ids[b]] += V / 4
            sym = 0.5 * (B + B[[0, 3, 6, 1, 4, 7, 2, 5, 8]])
            tr = B[0] + B[4] + B[8]
            dev = sym.copy()
            for r in (0, 4, 8): dev[r] -= tr / 3
            k += PART * 2 * G * V * dev.T @ dev
            mean += V * dev
            if whole: vol += V * tr; all += V
            else: k += K * V * np.outer(tr, tr)
        if whole: k += K * np.outer(vol, vol) / all
        k += (1 - PART) * 2 * G * mean.T @ mean / (size[0] * size[1] * size[2])
        A[np.ix_(dof, dof)] += k
    return A, X, mass


def whole_cubes(X, number, shape, size, G, K, A, mass):
    """The same without tetrahedra: the mean deformation of a cube carries the law, and the four ways in which it can
    buckle without that are resisted. In such a way the corners go to and fro by the sign of x·y, y·z, z·x or x·y·z."""
    signs = np.array([[2 * (b >> a & 1) - 1 for a in range(3)] for b in range(8)], float)
    B = np.zeros((9, 24))
    for b in range(8):
        for r in range(3):
            for s in range(3): B[3 * r + s, 3 * b + r] = signs[b, s] / (4 * size[s])
    sym = 0.5 * (B + B[[0, 3, 6, 1, 4, 7, 2, 5, 8]]); tr = B[0] + B[4] + B[8]; dev = sym.copy()
    for r in (0, 4, 8): dev[r] -= tr / 3
    V = size[0] * size[1] * size[2]
    k = V * (2 * G * dev.T @ dev + K * np.outer(tr, tr))
    side = V ** (1 / 3)
    for way, normal in ((signs[:, 0] * signs[:, 1], 2), (signs[:, 1] * signs[:, 2], 0), (signs[:, 2] * signs[:, 0], 1), (signs.prod(1), None)):
        for r in range(3):
            q = np.zeros(24); q[r::3] = way / 8               # how far it goes that way
            within = normal is not None and r != normal
            much = (AIMED[0] if within else AIMED[1]) if AIMED else PART
            k += 2 * much * G * side * np.outer(q, q)
    for c in cubes(shape):
        ids = [number(c[0] + (b & 1), c[1] + (b >> 1 & 1), c[2] + (b >> 2 & 1)) for b in range(8)]
        dof = np.array([3 * i + a for i in ids for a in range(3)])
        A[np.ix_(dof, dof)] += k
        mass[ids] += V / 8
    return A, X, mass


def solve(A, f, X):
    """Where a free body goes under forces in balance: without moving or turning as a whole."""
    n = len(X); R = np.zeros((3 * n, 6)); Y = X - X.mean(0)
    for a in range(3): R[a::3, a] = 1
    for a, (r, s) in enumerate(((0, 1), (1, 2), (2, 0))): R[r::3, 3 + a] = -Y[:, s]; R[s::3, 3 + a] = Y[:, r]
    R = np.linalg.qr(R)[0]
    f = f - R @ (R.T @ f)
    return np.linalg.solve(A + np.trace(A) / (3 * n) * R @ R.T, f)


def on_end(kind, shape, size, end, traction):
    """The forces of a traction on the end x = 0 or x = long: over each triangle there, by three places on it."""
    ns = [s + 1 for s in shape]; f = np.zeros((ns[0] * ns[1] * ns[2], 3))
    i = shape[0] - 1 if end else 0
    for j in range(shape[1]):
        for k in range(shape[2]):
            for t, weight in cut(kind, (i, j, k)):
                face = [b for b in t if (b & 1) == end]
                if len(face) != 3: continue
                ids = [((i + end) * ns[1] + j + (b >> 1 & 1)) * ns[2] + k + (b >> 2 & 1) for b in face]
                p = np.array([[(j + (b >> 1 & 1)) * size[1], (k + (b >> 2 & 1)) * size[2]] for b in face])
                area = weight * abs(np.linalg.det(p[1:] - p[0])) / 2
                for a in range(3):
                    w = np.full(3, 1 / 6); w[a] = 2 / 3
                    at = w @ p
                    for b in range(3): f[ids[b]] += area / 3 * w[b] * np.array(traction(at[0], at[1]))
    return f.reshape(-1)


def bar(kind, whole, n, nu, load):
    """How stiff a bar is, 1 across and 4 long, as a part of what it should be."""
    G = 1.0; E = 2 * G * (1 + nu); K = E / (3 * (1 - 2 * nu))
    shape, size = (4 * n, n, n), (1 / n,) * 3
    A, X, _ = stiffness(kind, whole, shape, size, G, K)
    if load == 'bent': t = lambda y, z: (y - 0.5, 0, 0)
    else: t = lambda y, z: (0, -(z - 0.5), y - 0.5)      # it soon spreads as it should
    f = on_end(kind, shape, size, 1, t) - on_end(kind, shape, size, 0, t)
    u = solve(A, f, X).reshape(-1, 3)
    # Measured in the inner half, away from the ends.
    def turn(x):
        s = np.isclose(X[:, 0], x); y, z = X[s, 1] - 0.5, X[s, 2] - 0.5
        if load == 'bent': return (u[s, 0] * y).sum() / (y * y).sum()
        return (u[s, 2] * y - u[s, 1] * z).sum() / (y * y + z * z).sum()
    rate = (turn(3.0) - turn(1.0)) / 2.0
    if load == 'bent': return (1 / 12) / (E / 12) / rate                       # moment over E·I
    moment = (f.reshape(-1, 3)[:, 2] * (X[:, 1] - 0.5) - f.reshape(-1, 3)[:, 1] * (X[:, 2] - 0.5))[np.isclose(X[:, 0], 4)].sum()
    return moment / (0.140577014955 * G) / rate


def hangs(kind, whole, n, nu):
    """A block of 1 x 1 x 2 that hangs: how far its lower end is from where it should be, as a part of the way."""
    G = 1.0; E = 2 * G * (1 + nu); K = E / (3 * (1 - 2 * nu))
    shape, size = (2 * n, n, n), (1 / n,) * 3
    A, X, mass = stiffness(kind, whole, shape, size, G, K)
    f = on_end(kind, shape, size, 1, lambda y, z: (2.0, 0, 0)).reshape(-1, 3)      # up is x
    f[:, 0] -= mass
    u = solve(A, f.reshape(-1), X).reshape(-1, 3)
    x, y, z = X[:, 0], X[:, 1] - 0.5, X[:, 2] - 0.5
    exact = np.stack([(x * x + nu * (y * y + z * z)) / (2 * E), -nu * x * y / E, -nu * x * z / E], 1)
    low, high = np.isclose(x, 0), np.isclose(x, 2)
    way = lambda v: v[high, 0].mean() - v[low, 0].mean()
    return way(u) / way(exact)


def pad(kind, whole, n, nu):
    """The stiffness of a pad of 4 x 4 x 1 between two plates to which it sticks, with n cubes in its height."""
    G = 1.0; K = 2 * G * (1 + nu) / (3 * (1 - 2 * nu))
    shape, size = (n, 2 * n, 2 * n), (1 / n, 2 / n, 2 / n)
    A, X, _ = stiffness(kind, whole, shape, size, G, K)
    low, high = np.isclose(X[:, 0], 0), np.isclose(X[:, 0], 1)
    fixed = np.repeat(low | high, 3); u = np.zeros(3 * len(X)); u[0::3][high] = -1.0
    free = ~fixed
    u[free] = np.linalg.solve(A[np.ix_(free, free)], -A[np.ix_(free, fixed)] @ u[fixed])
    return -(A @ u)[0::3][high].sum() / 16 / (2 * G * (1 + nu))


def line(kind, whole, nu, ns):
    out = ''
    for name, f in (('bent', lambda n: bar(kind, whole, n, nu, 'bent')), ('twisted', lambda n: bar(kind, whole, n, nu, 'twisted')),
                    ('hangs', lambda n: hangs(kind, whole, n, nu)), ('pad', lambda n: pad(kind, whole, n, nu))):
        out += f' {name}: ' + ' '.join(f'{f(n):8.4f}' for n in ns)
    return out


if __name__ == '__main__':
    get = lambda name: [a[len(name) + 1:] for a in sys.argv if a.startswith(name + '=')]
    ns = [int(a) for a in sys.argv[1:] if '=' not in a] or [2, 4]
    runs = [(k, w, float(p), None) for k in get('kind') for w in (0, 1) for p in get('part') or [1.0] if not get('aim')]
    runs += [(k, 1, 0.0, tuple(map(float, a.split(',')))) for k in get('kind') for a in get('aim')]
    runs = runs or [('six', 0, 1.0, None), ('five', 0, 1.0, None), ('ten', 0, 1.0, None), ('six', 1, 1.0, None), ('five', 1, 1.0, None),
                    ('ten', 1, 1.0, None), ('five', 1, 0.3, None), ('ten', 1, 0.3, None), ('whole', 1, 0.0, (1.6, 0.3))]
    for nu in [float(a) for a in get('nu')] or [0.3, 0.4999]:
        print(f'nu = {nu}, {" and ".join(map(str, ns))} cubes across')
        for kind, whole, PART, AIMED in runs:
            print(f'  {kind:6s}{"volume of the cube" if whole else "volume of each    "} {AIMED or PART!s:10s}' + line(kind, whole, nu, ns), flush=True)
