// strands.cpp — phase 8.1: which method moves hair? A throwaway program, no part of the library.
//
//     g++ -fopenmp -O2 -mavx2 -ffp-contract=off -std=c++20 scripts/probes/hair/strands.cpp -o build/hair-strands
//     build/hair-strands rest  METHOD LINKS STEPS CURVED LENGTH [hair]   # where one rod comes to rest, against hanging.py
//     build/hair-strands swing METHOD LINKS STEPS CURVED                 # how it moves, against 2,000 small steps
//     build/hair-strands head  METHOD LINKS STEPS CURVED STRANDS         # a head that turns: length, contact, time
//     build/hair-strands shake METHOD LINKS STEPS CURVED STIFF            # its root is torn about at random
//
// The method that was chosen is km (docs/adr/0037-a-strand-is-solved-whole.md).
//
// It is in C++ because a compiler that uses AVX2 says how long a kernel would take before anybody writes one: four strands
// at a time, with nothing but + - * / and a square root, as all kernels of tawami are.
//
// METHOD is two letters or three. How the length is kept:
//   g  one link after the other, from the root on, as springs are now
//   t  all links of a strand at once: a chain gives a system with three diagonals (Han and Harada, 2013)
//   k  the same, and each link knows how hard it pulled in the small step before
//   s  the same, and each link pulls along where it was at the beginning of the small step (Ryckaert and others, 1977)
//   f  follow the leader (Müller, Kim and Chentanez, 2012)
// How the shape is held:
//   n  not at all
//   d  by distances to the next point but one and but two
//   a  by the angles between directions that go along with the links, which twist as if at rest; as a force
//   i  the same, and what is stiff in it is worked out for the end of the small step
//   j  the same, but only the mass is changed by what is stiff, so that nothing is lost by it
//   m  as i, but only as much of it as the small step needs: none while bending is soft
// Or both in one:
//   ks links with a direction each, one rule after the other (Kugelstadt and Schömer, 2016)
//   hs the same with directions at rest (Hsu, Wang, Wu and Yuksel, 2025)
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <immintrin.h>
#include <vector>
typedef double V __attribute__((vector_size(32)));
typedef long long M __attribute__((vector_size(32)));
static inline V root(V a) { return _mm256_sqrt_pd(a); }
static inline V all(double x) { return V{x, x, x, x}; }
static inline V least(V a, V b) { return _mm256_min_pd(a, b); }
static inline V most(V a, V b) { return _mm256_max_pd(a, b); }
struct Vec { V x, y, z; };
static inline Vec operator+(Vec a, Vec b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline Vec operator-(Vec a, Vec b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline Vec operator*(V s, Vec a) { return {s * a.x, s * a.y, s * a.z}; }
static inline V dot(Vec a, Vec b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline Vec cross(Vec a, Vec b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
struct Quat { V w; Vec v; };
static inline Quat operator*(Quat a, Quat b) { return {a.w * b.w - dot(a.v, b.v), a.w * b.v + b.w * a.v + cross(a.v, b.v)}; }
static inline Quat operator+(Quat a, Quat b) { return {a.w + b.w, a.v + b.v}; }
static inline Quat operator*(V s, Quat a) { return {s * a.w, s * a.v}; }
static inline Quat conj(Quat a) { return {a.w, all(-1) * a.v}; }
static inline V len2(Quat a) { return a.w * a.w + dot(a.v, a.v); }
static inline Quat unit(Quat a) { return (1.0 / root(len2(a))) * a; }
static inline Vec turn(Quat q, Vec a) { Vec t = all(2) * cross(q.v, a); return a + q.w * t + cross(q.v, t); }
// The third direction of a frame: along its link.
static inline Vec along(Quat q) {
    return {2 * (q.v.x * q.v.z + q.w * q.v.y), 2 * (q.v.y * q.v.z - q.w * q.v.x), q.w * q.w + q.v.z * q.v.z - q.v.x * q.v.x - q.v.y * q.v.y};
}

const int MOST = 260;
// What all strands have in common. l: a link; m: a point, half of it at the tip; bend and twist in N m2.
struct Rod { int n; double l, m, bend, twist, stretch, g, drag, h; double low[MOST], up1[MOST], up2[MOST], share, part, safe, guess; };
struct Four {                                        // four strands, point by point, link by link
    Vec x[MOST], v[MOST], o[MOST], to[2];
    Quat q[MOST], spin[MOST];
    V twisted[MOST];                                 // how far each link has turned about itself in this small step
    V pull[MOST];                                    // how hard each link pushed its points apart, in newtons
    Vec rest[MOST];                                  // the turn from one link to the next: its axis, by 4·tan(angle/4)
};
struct Ball { Vec a, b; double r, rub; };            // a capsule; a ball when both are the same

static bool AUTO = false;
static double SAFE = 16;                             // up to which number that loses nothing
static double FROM = 2;                              // from which number on what is stiff is worked out for the end of the step
static int GUESS = 0;                                // 1: a link goes on turning about itself as in the small step before
static int TWICE = 0;                                // how many more times the twist is brought to rest before the forces
static double DRAG = 1;
static double PART = 1;                              // of the stiffness is worked out for the end of the small step
// What is stiff: M + h²·K for the free points, with K = bend/l³ · (1 -2 1)'·(1 -2 1), as L·D·L'.
static void factor(Rod &r) {
    int n = r.n;
    static double a[MOST][3];
    double quick = 16 * r.h * r.h * r.bend / (r.l * r.l * r.l * r.m);
    r.safe = 0; r.guess = GUESS;
    if (AUTO) {
        r.safe = fmin(1, SAFE / quick);
        PART = fmax(0, 1 - FROM / quick) * (1 - 0.5 * r.safe);
        r.guess = GUESS * r.safe;
    }
    r.part = PART;
    double k = PART * r.h * r.h * r.bend / (r.l * r.l * r.l);
    for (int i = 0; i <= n; i++) { a[i][0] = i == n ? r.m / 2 : r.m; a[i][1] = a[i][2] = 0; }
    for (int i = 1; i < n; i++) {
        a[i - 1][0] += k; a[i][0] += 4 * k; a[i + 1][0] += k;
        a[i - 1][1] -= 2 * k; a[i][1] -= 2 * k; a[i - 1][2] += k;
    }
    r.share = k;
    for (int i = 2; i <= n; i++) {                   // up1: from i to i + 1, up2: to i + 2, low: one over the diagonal
        double d = a[i][0], e = a[i][1];
        if (i > 2) { d -= r.up1[i - 1] * r.up1[i - 1] / r.low[i - 1]; e -= r.up1[i - 1] * r.up2[i - 1] / r.low[i - 1]; }
        if (i > 3) d -= r.up2[i - 2] * r.up2[i - 2] / r.low[i - 2];
        r.low[i] = 1 / d; r.up1[i] = e / d; r.up2[i] = a[i][2] / d;
    }
}

// Bending and twist: the moment at each joint as a pair of forces at the ends of its links. The links turn about
// themselves until nothing twists them any more, as if they had no inertia: one step of Newton's method.
static void moments(const Rod &r, Four &s, Vec *f) {
    int n = r.n;
    V bl = all(r.bend / r.l), tl = all(r.twist / r.l), il = all(1 / r.l);
    static thread_local Vec t[MOST];
    static thread_local V held[MOST], stiff[MOST], c[MOST], d[MOST];
    for (int j = 0; j <= n; j++) f[j] = {all(0), all(0), all(0)};
    for (int j = 0; j < n; j++) t[j] = {all(0), all(0), all(0)};
    for (int i = 1; i < n; i++) {
        Quat p = conj(s.q[i - 1]) * s.q[i];
        V sign = (V)((M)p.w & (M)all(-0.0));
        p = {(V)((M)p.w ^ (M)sign), {(V)((M)p.v.x ^ (M)sign), (V)((M)p.v.y ^ (M)sign), (V)((M)p.v.z ^ (M)sign)}};
        // Four times the tangent of a quarter of the angle: near to the angle itself, and it grows up to a fold. Twice the
        // sine of half of it, as is usual, gives way from 90° on, and a kink closes.
        V s1 = 1.0 / (1.0 + p.w), by = 4 * s1;
        Vec bent = by * p.v;
        Vec m = {bl * (bent.x - s.rest[i].x), bl * (bent.y - s.rest[i].y), tl * (bent.z - s.rest[i].z)};
        Vec w = turn(s.q[i - 1], (2 * s1) * (p.w * m + cross(p.v, m) + (s1 * dot(p.v, m)) * p.v));
        t[i] = t[i] - w; t[i - 1] = t[i - 1] + w;
        held[i] = 0.25 * bl * most(all(0), bent.x * s.rest[i].x + bent.y * s.rest[i].y);
        V k = 2 * s1 * (p.w + s1 * p.v.z * p.v.z);
        stiff[i] = tl * k * k;
    }
    held[n] = all(0);
    // (tl + held)/… on both sides of a link, three diagonals; link 0 is held.
    for (int j = 1; j < n; j++) {
        Vec a = along(s.q[j]);
        V twist = dot(t[j], a);
        Vec force = il * cross(t[j], a);
        f[j + 1] = f[j + 1] + force; f[j] = f[j] - force;
        V diag = stiff[j] + held[j] + (j + 1 < n ? stiff[j + 1] + held[j + 1] : all(0));
        V off = held[j] - stiff[j];
        if (j == 1) { c[1] = 1.0 / diag; d[1] = twist; }
        else { c[j] = 1.0 / (diag - off * off * c[j - 1]); d[j] = twist - off * c[j - 1] * d[j - 1]; }
    }
    V by = all(0);
    for (int j = n - 1; j > 0; j--) {
        by = c[j] * (d[j] - (j + 1 < n ? (held[j + 1] - stiff[j + 1]) * by : all(0)));
        Vec a = along(s.q[j]);
        s.q[j] = unit(Quat{all(1), 0.5 * by * a} * s.q[j]);
        s.twisted[j] = s.twisted[j] + by;
    }
}

// Each frame goes along with its link, by the shortest turn.
static void carry(const Rod &r, Four &s) {
    for (int j = 1; j < r.n; j++) {
        Vec d = s.x[j + 1] - s.x[j], a = along(s.q[j]);
        d = (1.0 / root(dot(d, d))) * d;
        Quat go = {1.0 + dot(a, d), cross(a, d)};
        V guess = r.guess * least(all(0.5), most(all(-0.5), s.twisted[j]));
        if (GUESS) go = Quat{all(1), 0.5 * guess * d} * go;
        s.twisted[j] = guess;
        s.q[j] = unit(go * s.q[j]);
    }
}

static inline V weight(const Rod &r, int j) { return all(j < 2 ? 0 : j == r.n ? 2 / r.m : 1 / r.m); }

// All lengths of a strand at once, by one step of Newton's method.
static void lengths(const Rod &r, Four &s, bool knows) {
    int n = r.n;
    double hh = r.h * r.h;
    static thread_local Vec u[MOST];
    static thread_local V c[MOST], d[MOST];
    V soft = all(r.l / r.stretch / (r.h * r.h));
    for (int j = 1; j < n; j++) {
        u[j] = s.x[j + 1] - s.x[j];
        V far = root(dot(u[j], u[j]));
        u[j] = (1.0 / far) * u[j];
        V diag = weight(r, j) + weight(r, j + 1) + soft, more = r.l - far;
        if (knows) more = more - soft * hh * s.pull[j];
        if (j == 1) { c[1] = 1.0 / diag; d[1] = more; continue; }
        V off = -weight(r, j) * dot(u[j], u[j - 1]);
        V k = off * c[j - 1];
        c[j] = 1.0 / (diag - off * k); d[j] = more - k * d[j - 1];
    }
    V after = all(0);
    Vec push = {all(0), all(0), all(0)};
    for (int j = n - 1; j > 0; j--) {
        V off = j + 1 < n ? -weight(r, j + 1) * dot(u[j + 1], u[j]) : all(0);
        after = c[j] * (d[j] - off * after);
        Vec mine = after * u[j];
        s.pull[j] = after / hh + (knows ? s.pull[j] : all(0));
        s.x[j + 1] = s.x[j + 1] + weight(r, j + 1) * (mine - push);
        push = mine;
    }
}

// The same with the pull along where the links were. The system isn't symmetric then.
static void lengths_were(const Rod &r, Four &s) {
    int n = r.n;
    double hh = r.h * r.h;
    static thread_local Vec g[MOST];
    static thread_local V c[MOST], d[MOST], up[MOST];
    V soft = all(r.l / r.stretch / hh);
    Vec un = {all(0), all(0), all(0)};
    for (int j = 1; j < n; j++) {
        Vec u = s.x[j + 1] - s.x[j];
        V far = root(dot(u, u));
        u = (1.0 / far) * u;
        g[j] = s.o[j + 1] - s.o[j];
        g[j] = (1.0 / root(dot(g[j], g[j]))) * g[j];
        V diag = (weight(r, j) + weight(r, j + 1)) * dot(u, g[j]) + soft, more = r.l - far - soft * hh * s.pull[j];
        if (j > 1) {
            V low = -weight(r, j) * dot(u, g[j - 1]) * c[j - 1];
            diag = diag - low * up[j - 1]; more = more - low * d[j - 1];
        }
        c[j] = 1.0 / diag; d[j] = more;
        up[j] = all(0);
        if (j + 1 < n) {
            Vec next = s.o[j + 2] - s.o[j + 1];      // its length is that of the link, near enough: made one in its turn
            next = (1.0 / root(dot(next, next))) * next;
            up[j] = -weight(r, j + 1) * dot(u, next);
        }
    }
    (void)un;
    V after = all(0);
    Vec push = {all(0), all(0), all(0)};
    for (int j = n - 1; j > 0; j--) {
        after = c[j] * (d[j] - up[j] * after);
        Vec mine = after * g[j];
        s.pull[j] = after / hh + s.pull[j];
        s.x[j + 1] = s.x[j + 1] + weight(r, j + 1) * (mine - push);
        push = mine;
    }
}

// The last resort: where a link is still off by a tenth, or the strand is lost altogether, each point goes to its distance
// from the one before, and the strand forgets how hard it pulled.
static int RESCUED = 0, CALMED = 0;
static void rescue(const Rod &r, Four &s) {
    V bad = all(0);
    for (int j = 1; j < r.n; j++) {
        Vec u = s.x[j + 1] - s.x[j];
        V far2 = dot(u, u);
        bad = (V)((M)bad | (M)(far2 > all(1.21 * r.l * r.l)) | (M)(far2 < all(0.81 * r.l * r.l)) | ~(M)(far2 == far2));
    }
    if (_mm256_movemask_pd(bad) == 0) return;
    RESCUED++;
    auto pick = [&](V a, V b) { return _mm256_blendv_pd(b, a, bad); };
    for (int j = 1; j < r.n; j++) {
        Vec u = s.x[j + 1] - s.x[j];
        V far2 = dot(u, u);
        V fine = (V)((M)(far2 > all(1e-300)) & (M)(far2 < all(1e300)));
        Vec w = s.o[j + 1] - s.o[j];
        u = {_mm256_blendv_pd(w.x, u.x, fine), _mm256_blendv_pd(w.y, u.y, fine), _mm256_blendv_pd(w.z, u.z, fine)};
        Vec to = s.x[j] + (r.l / root(dot(u, u))) * u;
        s.x[j + 1] = {pick(to.x, s.x[j + 1].x), pick(to.y, s.x[j + 1].y), pick(to.z, s.x[j + 1].z)};
        s.pull[j] = pick(all(0), s.pull[j]);
    }
}

// A link that turns by more than half a radian in a small step can't be followed. Its strand loses some of its speed then.
static void calm(const Rod &r, Four &s) {
    V quick = all(0);
    for (int j = 1; j < r.n; j++) {
        Vec u = (s.x[j + 1] - s.x[j]) - (s.o[j + 1] - s.o[j]);
        quick = most(quick, dot(u, u));
    }
    V over = quick / (0.25 * r.l * r.l);
    if (_mm256_movemask_pd((V)(over > all(1))) == 0) return;
    CALMED++;
    V keep = least(all(1), 1.0 / most(over, all(1)));
    keep = most(all(0.5), keep);
    for (int j = 2; j <= r.n; j++) s.v[j] = keep * s.v[j];
}

static void one_by_one(const Rod &r, Four &s) {
    V soft = all(r.l / r.stretch / (r.h * r.h));
    for (int j = 1; j < r.n; j++) {
        Vec u = s.x[j + 1] - s.x[j];
        V far = root(dot(u, u)), wa = weight(r, j), wb = weight(r, j + 1);
        V by = (r.l - far) / ((wa + wb + soft) * far);
        s.x[j] = s.x[j] - (wa * by) * u;
        s.x[j + 1] = s.x[j + 1] + (wb * by) * u;
    }
}

// Every point goes to its distance from the one before. What this does to the speed is set right by follow().
static double LEADER = 0.9;                           // how much of it: the paper's number
static void leader(const Rod &r, Four &s, Vec *moved) {
    for (int j = 1; j < r.n; j++) {
        Vec u = s.x[j + 1] - s.x[j];
        Vec to = s.x[j] + (r.l / root(dot(u, u))) * u;
        moved[j + 1] = to - s.x[j + 1];
        s.x[j + 1] = to;
    }
}

static void distance(const Rod &r, Four &s, int a, int b, V rest, V stiff) {
    Vec u = s.x[b] - s.x[a];
    V far = root(dot(u, u)), wa = weight(r, a), wb = weight(r, b);
    V by = (rest - far) / ((wa + wb + 1.0 / (stiff * r.h * r.h)) * far);
    s.x[a] = s.x[a] - (wa * by) * u;
    s.x[b] = s.x[b] + (wb * by) * u;
}

// Nobody is inside of a body at the end of a small step, and who rubs is held by as much as Coulomb's law allows.
static void touch(const Rod &r, Four &s, const Ball &b, double thick) {
    Vec ab = b.b - b.a;
    V one = dot(ab, ab);
    for (int j = 2; j <= r.n; j++) {
        Vec p = s.x[j] - b.a;
        V t = (V)((M)(dot(p, ab) / most(one, all(1e-300))));
        t = least(all(1), most(all(0), t));
        p = p - t * ab;
        V far = root(dot(p, p)), deep = most(all(0), b.r + thick - far);
        if (_mm256_movemask_pd((V)(deep > all(0))) == 0) continue;
        Vec n = (1.0 / far) * p;
        s.x[j] = s.x[j] + deep * n;
        Vec slid = s.x[j] - s.o[j];
        slid = slid - dot(slid, n) * n;
        V way = root(dot(slid, slid)), keep = least(all(1), b.rub * deep / most(way, all(1e-300)));
        s.x[j] = s.x[j] - keep * slid;
    }
}

// Kugelstadt and Schömer: a link's direction is a quaternion with an inertia of its own, and each rule moves what it
// touches. In the form that knows a stiffness (Macklin and others, 2016). From both ends towards each other.
static double INERTIA = 0.05;                        // of a link, in m·l²; nothing says what it should be
static void kugelstadt(const Rod &r, Four &s) {
    int n = r.n;
    double wq0 = 1 / (4 * INERTIA * r.m * r.l * r.l), hh = r.h * r.h;
    auto stretch = [&](int j) {
        V wa = weight(r, j), wb = weight(r, j + 1), wq = all(j ? wq0 : 0);
        Vec c = (1 / r.l) * all(1) * (s.x[j + 1] - s.x[j]) - along(s.q[j]);
        V by = r.l * r.l / (wa + wb + 4 * wq * r.l * r.l + r.l / r.stretch / hh);
        Vec d = by * c;
        s.x[j] = s.x[j] + (wa / r.l) * d; s.x[j + 1] = s.x[j + 1] - (wb / r.l) * d;
        Quat e = {all(0), {all(0), all(0), all(-1)}};
        s.q[j] = unit(s.q[j] + (2 * wq) * (Quat{all(0), d} * s.q[j] * e));
    };
    auto bend = [&](int i) {
        V wa = all(i > 1 ? wq0 : 0), wb = all(wq0);
        Quat a = s.q[i - 1], b = s.q[i], p = conj(a) * b;
        V sign = (V)((M)p.w & (M)all(-0.0));
        auto flip = [&](V x) { return (V)((M)x ^ (M)sign); };
        double kb = 4 * r.bend / r.l, kt = 4 * r.twist / r.l;
        Vec c = {p.v.x - flip(0.5 * s.rest[i].x), p.v.y - flip(0.5 * s.rest[i].y), p.v.z - flip(0.5 * s.rest[i].z)};
        c = {c.x / (wa + wb + 1 / (kb * hh)), c.y / (wa + wb + 1 / (kb * hh)), c.z / (wa + wb + 1 / (kt * hh))};
        s.q[i - 1] = unit(a + wa * (b * Quat{all(0), c}));
        s.q[i] = unit(b + (-wb) * (a * Quat{all(0), c}));
    };
    for (int j = 0; j < n; j += 2) stretch(j);
    for (int j = (n - 1) / 2 * 2 + 1; j > 0; j -= 2) if (j < n) stretch(j);
    for (int i = 1; i < n; i += 2) bend(i);
    for (int i = (n - 1) / 2 * 2; i > 0; i -= 2) bend(i);
}

// Hsu and others: points by their own balance of forces, directions by theirs, in closed form. It knows only one
// stiffness for bending and twist. The stretch is as soft as a frame of small steps can bear: half a percent under gravity.
static void hsu(const Rod &r, Four &s, const Vec *free, int rounds) {
    int n = r.n;
    double soft = r.m * n * 9.81 / 0.005, kss = soft * r.l, kbt = 4 * r.bend / r.l, hh = r.h * r.h;
    for (int round = 0; round < rounds; round++) {
        for (int j = 2; j <= n; j++) {
            double m = (j == n ? r.m / 2 : r.m) / hh, k = kss / (r.l * r.l);
            Vec f = all(m) * (free[j] - s.x[j]);
            f = f - (kss / r.l) * all(1) * ((1 / r.l) * all(1) * (s.x[j] - s.x[j - 1]) - along(s.q[j - 1]));
            if (j < n) f = f + (kss / r.l) * all(1) * ((1 / r.l) * all(1) * (s.x[j + 1] - s.x[j]) - along(s.q[j]));
            s.x[j] = s.x[j] + all(1 / (m + (j < n ? 2 : 1) * k)) * f;
        }
        for (int j = 1; j < n; j++) {
            Vec v = (-2 * kss / r.l) * all(1) * (s.x[j + 1] - s.x[j]);
            auto restq = [&](int i) {
                Vec a = 0.5 * all(1) * s.rest[i];
                return Quat{root(most(all(0), 1.0 - dot(a, a))), a};
            };
            auto near = [&](Quat a) {
                V sign = (V)((M)(a.w * s.q[j].w + dot(a.v, s.q[j].v)) & (M)all(-0.0));
                V one = (V)((M)all(1) ^ (M)sign);
                return one * a;
            };
            Quat b = near(s.q[j - 1] * restq(j));
            if (j + 1 < n) b = b + near(s.q[j + 1] * conj(restq(j + 1)));
            b = all(kbt) * b;
            Quat e = {all(0), {all(0), all(0), all(1)}};
            V lambda = root(dot(v, v)) + root(len2(b));
            s.q[j] = unit(Quat{all(0), v} * b * e + lambda * b);
        }
    }
}

static void small_step(const Rod &r, Four &s, const char *how, const std::vector<Ball> &bodies) {
    int n = r.n;
    static thread_local Vec f[MOST], moved[MOST];
    double h = r.h, keep = 1 - r.drag * h;
    bool both = !strcmp(how, "ks") || !strncmp(how, "hs", 2);
    char length = how[0], shape = both ? 'q' : how[1];
    bool loses = shape != 'j';                       // j: a change of speed is worked out, and not the speed
    if (shape == 'j') shape = 'i';
    if (shape == 'm') shape = r.part > 0 ? 'i' : 'a';
    Vec had[2] = {s.v[0], s.v[1]};
    if (shape == 'a' || shape == 'i') for (int k = 0; k <= TWICE; k++) moments(r, s, f);
    else for (int j = 0; j <= n; j++) f[j] = {all(0), all(0), all(0)};
    if ((length == 'k' || length == 's') && !both) for (int j = 1; j < n; j++) {
        Vec d = s.x[j + 1] - s.x[j];
        d = (s.pull[j] / root(dot(d, d))) * d;
        f[j + 1] = f[j + 1] + d; f[j] = f[j] - d;
    }
    for (int j = 0; j < 2; j++) { s.v[j] = all(1 / h) * (s.to[j] - s.x[j]); }
    if (shape == 'i') {
        V k = all(r.share);
        static thread_local Vec fast[MOST];
        double safe = loses ? r.safe : 1;            // this part of the speed is only added to
        for (int j = 2; j <= n; j++) { fast[j] = safe * all(1) * s.v[j]; s.v[j] = s.v[j] - fast[j]; }
        for (int j = 0; j < 2; j++) { fast[j] = s.v[j]; s.v[j] = s.v[j] - safe * all(1) * had[j]; }
        for (int j = 2; j <= n; j++) {
            V m = all(j == n ? r.m / 2 : r.m);
            Vec b = m * s.v[j] + h * all(1) * f[j]; b.y = b.y - m * h * r.g;
            if (j == 2) b = b - k * s.v[0] + (n > 2 ? 4.0 : 2.0) * k * s.v[1];
            if (j == 3) b = b - k * s.v[1];
            if (j > 2) b = b - all(r.up1[j - 1]) * s.v[j - 1];
            if (j > 3) b = b - all(r.up2[j - 2]) * s.v[j - 2];
            s.v[j] = b;
        }
        for (int j = n; j > 1; j--) {
            s.v[j] = all(r.low[j]) * s.v[j];
            if (j < n) s.v[j] = s.v[j] - all(r.up1[j]) * s.v[j + 1];
            if (j < n - 1) s.v[j] = s.v[j] - all(r.up2[j]) * s.v[j + 2];
        }
        for (int j = 2; j <= n; j++) s.v[j] = s.v[j] + fast[j];
        s.v[0] = fast[0]; s.v[1] = fast[1];
    } else for (int j = 2; j <= n; j++) { s.v[j] = s.v[j] + (h * weight(r, j)) * f[j]; s.v[j].y = s.v[j].y - h * r.g; }
    for (int j = 0; j <= n; j++) { s.o[j] = s.x[j]; s.x[j] = s.x[j] + (h * all(1)) * s.v[j]; }
    if (both && how[0] == 'k') {
        for (int j = 1; j < n; j++) { Quat was = s.q[j]; s.q[j] = unit(s.q[j] + s.spin[j]); s.spin[j] = was; }
        kugelstadt(r, s);
        for (int j = 1; j < n; j++) s.spin[j] = all(keep) * (s.q[j] + all(-1) * s.spin[j]);
    } else if (both) {
        for (int j = 0; j <= n; j++) f[j] = s.x[j];
        hsu(r, s, f, how[2] ? how[2] - '0' : 1);
    }
    if (shape == 'd') for (int i = 1; i < n; i++) {  // as stiff as bending is where the strand is at rest
        V sine = 0.5 * root(s.rest[i].x * s.rest[i].x + s.rest[i].y * s.rest[i].y), sine2 = most(sine * sine, all(1e-4));
        distance(r, s, i - 1, i + 1, 2 * r.l * root(1.0 - sine * sine), r.bend / (r.l * r.l * r.l) / sine2);
        if (i > 1) {
            V c = 1.0 - 2.0 * sine * sine;           // an arc in a plane: three links, each turned by the same
            distance(r, s, i - 2, i + 1, r.l * (1.0 + 2.0 * c), r.twist / (r.l * r.l * r.l) / sine2);
        }
    }
    if (length == 'g' && !both) one_by_one(r, s);
    if ((length == 't' || length == 'k') && !both) { lengths(r, s, length == 'k'); if (length == 'k') rescue(r, s); }
    if (length == 's' && !both) lengths_were(r, s);
    if (length == 'f' && !both) leader(r, s, moved);
    for (auto &b : bodies) touch(r, s, b, 0.0005);
    for (int j = 2; j <= n; j++) s.v[j] = all(keep / h) * (s.x[j] - s.o[j]);
    if (length == 'f' && !both) for (int j = 2; j < n; j++) s.v[j] = s.v[j] - all(LEADER / h) * moved[j + 1];
    if (length == 'k' && !both) calm(r, s);
    if (shape == 'a' || shape == 'i') carry(r, s);
}

static Vec one(double x, double y, double z) { return {all(x), all(y), all(z)}; }

// Points down from the origin, or along the way `d` from `at`; natural curvature `curved` about its first direction.
static void lay(const Rod &r, Four &s, Vec at, Vec d, double curved) {
    memset((void *)&s, 0, sizeof s);
    Vec e = {all(0), all(0), all(1)};
    Quat q = unit(Quat{1.0 + dot(e, d) + 1e-9, cross(e, d) + one(1e-9, 0, 0)});
    for (int j = 0; j <= r.n; j++) s.x[j] = s.o[j] = at + (j * r.l) * all(1) * d;
    for (int j = 0; j < r.n; j++) { s.q[j] = q; s.rest[j] = one(4 * tan(curved * r.l / 4), 0, 0); }
    s.to[0] = s.x[0]; s.to[1] = s.x[1];
}

static Rod silicone(double length, int n) {
    double r = 0.00155, a = M_PI * r * r;
    Rod o = {}; o.n = n; o.l = length / (n - 0.5); o.m = 1200 * a * o.l;
    o.bend = 1290e3 * a * r * r / 4; o.twist = o.bend * 2 / 3; o.stretch = 1290e3 * a; o.g = 9.81;
    return o;
}
static Rod hair(double length, int n) {              // of one hair: a strand of many moves as each of them
    Rod o = {}; o.n = n; o.l = length / (n - 0.5); o.m = 6.5e-6 * o.l;
    o.bend = 8e-9; o.twist = o.bend * 2 / 3; o.stretch = 19.6; o.g = 9.81;
    return o;
}

int main(int c, char **v) {
    if (c < 6) return 1;
    const char *how = v[2];
    if (how[1] == 'm') { AUTO = true; GUESS = 1; }
    if (getenv("INERTIA")) INERTIA = atof(getenv("INERTIA"));
    if (getenv("LEADER")) LEADER = atof(getenv("LEADER"));
    if (getenv("SAFE")) SAFE = atof(getenv("SAFE"));
    if (getenv("FROM")) FROM = atof(getenv("FROM"));
    if (getenv("GUESS")) GUESS = atoi(getenv("GUESS"));
    if (getenv("TWICE")) TWICE = atoi(getenv("TWICE"));
    if (getenv("DRAG")) DRAG = atof(getenv("DRAG"));
    if (getenv("PART")) PART = atof(getenv("PART"));
    int n = atoi(v[3]), steps = atoi(v[4]);
    double curved = atof(v[5]);
    std::vector<Ball> none;
    static Four s, t;
    if (!strcmp(v[1], "rest")) {
        double length = atof(v[6]);
        Rod r = c > 7 ? hair(length, n) : silicone(length, n);
        r.h = 1.0 / 60 / steps; r.drag = 4; factor(r);
        lay(r, s, one(0, 0, 0), one(0, -1, 0), curved);
        for (int j = 2; j <= n; j++) s.v[j] = one(0.05 * j / n, 0, 0.03 * j / n);
        double was = 0, fast = 0;
        int seconds = getenv("SECONDS") ? atoi(getenv("SECONDS")) : 12;
        for (int f = 0; f < 60 * seconds; f++) {
            for (int k = 0; k < steps; k++) small_step(r, s, how, none);
            if (f == 60 * (seconds - 1)) was = s.x[n].y[0];
        }
        for (int j = 2; j <= n; j++) fast = fmax(fast, sqrt(dot(s.v[j], s.v[j])[0]));
        double xx = 0, xz = 0, zz = 0;               // how far it leaves the upright plane that fits it best
        for (int j = 0; j <= n; j++) { double x = s.x[j].x[0], z = s.x[j].z[0]; xx += x * x; xz += x * z; zz += z * z; }
        double flat = sqrt(fmax(0, (xx + zz - sqrt((xx - zz) * (xx - zz) + 4 * xz * xz)) / 2 / (n + 1)));
        double most = 0;
        for (int j = 1; j < n; j++) {
            Vec d = s.x[j + 1] - s.x[j];
            most = fmax(most, sqrt(dot(d, d)[0]) / r.l - 1);
        }
        printf("%-3s links %3d steps %3d curved %5.1f: tip %8.4f cm, longest link %+.3f %%, still moves %.1e m/s, %.4f cm in the last second, out of a plane by %.3f cm\n",
               how, n, steps, curved, 100 * (-s.x[n].y[0] - r.l / 2), 100 * most, fast, 100 * (was - s.x[n].y[0]), 100 * flat);
        return 0;
    }
    if (!strcmp(v[1], "swing")) {                    // moved by 10 cm and turned by 45° in 0.3 s, then left to swing
        Rod r = hair(0.28, n), fine = r;
        r.h = 1.0 / 60 / steps; r.drag = DRAG; factor(r);
        const char *best = c > 6 ? v[6] : "ka";
        int many = 2000;
        fine.h = 1.0 / 60 / many; fine.drag = DRAG; factor(fine);
        lay(fine, t, one(0, 0, 0), one(0, -1, 0), curved);
        for (int j = 2; j <= n; j++) t.v[j] = one(0.05 * j / n, 0, 0.03 * j / n);
        Rod calm = fine;                             // what is flat may be about to wind: it does so before this begins
        calm.h = 1.0 / 60 / 100; calm.drag = 4; factor(calm);
        for (int f = 0; f < 60 * 20 * 100; f++) small_step(calm, t, "ki", none);
        for (int j = 0; j <= n; j++) t.v[j] = one(0, 0, 0);
        s = t;
        double worst = 0, sum = 0, longest = 0;
        auto put = [&](Four &a, Rod &q, double at) {
            double p = at < 0.3 ? at / 0.3 : 1; p = p - sin(2 * M_PI * p) / (2 * M_PI);
            double x = 0.1 * p, b = p * M_PI / 4;
            Quat now = unit(Quat{all(cos(b / 2)), one(0, 0, sin(b / 2))} * unit(Quat{all(1 + 1e-9), one(1 + 1e-9, 0, 0)}));
            Vec d = along(now);
            a.to[0] = one(x, 0, 0) - (0.5 * q.l) * all(1) * d; a.to[1] = one(x, 0, 0) + (0.5 * q.l) * all(1) * d; a.q[0] = now;
        };
        // the clamp is the middle of the first link, so both begin from the same place
        for (int j = 0; j <= n; j++) { t.x[j].y = t.x[j].y + r.l / 2; s.x[j].y = s.x[j].y + r.l / 2; }
        int frames = c > 7 ? atoi(v[7]) : 120;
        for (int f = 0; f < frames; f++) {
            for (int k = 0; k < many; k++) { put(t, fine, (f + (k + 1.0) / many) / 60); small_step(fine, t, best, none); }
            for (int k = 0; k < steps; k++) { put(s, r, (f + (k + 1.0) / steps) / 60); small_step(r, s, how, none); }
            double whole = 0;
            for (int j = 1; j <= n; j++) {
                Vec d = s.x[j] - t.x[j], u = s.x[j] - s.x[j - 1];
                double e = dot(d, d)[0]; sum += e; worst = fmax(worst, sqrt(e)); whole += sqrt(dot(u, u)[0]);
            }
            longest = fmax(longest, whole / (n * r.l) - 1);
        }
        printf("%-3s links %3d steps %3d curved %5.1f: off by %7.3f mm in the mean, %7.3f at worst, longer by %.3f %%\n",
               how, n, steps, curved, 1000 * sqrt(sum / frames / n), 1000 * worst, 100 * longest);
        return 0;
    }
    if (!strcmp(v[1], "shake")) {                    // the root is torn about at random: does the strand stay whole?
        double hard = c > 6 ? atof(v[6]) : 1;        // how many times as stiff as hair
        Rod r = hair(0.28, n);
        r.bend *= hard; r.twist *= hard;
        r.h = 1.0 / 60 / steps; r.drag = 1; factor(r);
        lay(r, s, one(0, 0, 0), one(0, -1, 0), curved);
        srand(7);
        auto dice = [] { return 2.0 * rand() / RAND_MAX - 1; };
        double longest = 0, fast = 0, late = 0;
        Quat q = s.q[0]; Vec at = s.x[0];
        for (int f = 0; f < 3600; f++) {
            Quat to = q; Vec go = at;
            int kind = rand() % 40;
            if (f < 3000 && kind < 12) to = unit(q + Quat{all(0.3 * dice()), one(0.3 * dice(), 0.3 * dice(), 0.3 * dice())});
            if (f < 3000 && kind < 8) go = at + one(0.1 * dice(), 0.1 * dice(), 0.1 * dice());
            if (f < 3000 && kind == 39) { go = one(dice(), dice(), dice()); to = unit(Quat{all(dice()), one(dice(), dice(), dice())}); }
            for (int k = 1; k <= steps; k++) {
                double p = (double)k / steps;
                s.q[0] = unit(all(1 - p) * q + all(p) * to);
                Vec d = along(s.q[0]);
                s.to[0] = all(1 - p) * at + all(p) * go; s.to[1] = s.to[0] + r.l * all(1) * d;
                small_step(r, s, how, none);
            }
            q = to; at = go;
            double w = 0;
            for (int j = 1; j <= n; j++) {
                Vec d = s.x[j] - s.x[j - 1];
                longest = fmax(longest, fabs(sqrt(dot(d, d)[0]) / r.l - 1));
                if (!(dot(d, d)[0] < 1e6)) longest = 1e99;
                if (j > 1) w = fmax(w, sqrt(dot(s.v[j], s.v[j])[0]));
            }
            fast = fmax(fast, w); late = w;
        }
        printf("%-3s links %3d steps %3d curved %5.1f %6.1f times as stiff, part %.3f: a link off by %9.3f %%, fastest %8.2f m/s, at the end %.1e, put right %d times, slowed %d\n",
               how, n, steps, curved, hard, r.part, 100 * longest, fast, late, RESCUED, CALMED);
        return 0;
    }
    int strands = atoi(v[6]), groups = (strands + 3) / 4;
    std::vector<Four> all4(groups);
    Rod r = hair(0.28, n);
    r.l = 0.28 / n; r.m = 6.5e-6 * r.l; r.h = 1.0 / 60 / steps; r.drag = 2; factor(r);
    std::vector<Ball> bodies = {{one(0, 0, 0), one(0, 0, 0), 0.09, 0.3}, {one(0, -0.06, 0), one(0, -0.3, 0), 0.055, 0.3}};
    auto way = [&](int g, double a) {
        Vec o;
        for (int k = 0; k < 4; k++) {
            double y = 0.05 + 0.92 * (4 * g + k + 0.5) / (4 * groups), q = sqrt(1 - y * y), b = 2.399963229728653 * (4 * g + k);
            double x = q * cos(b), z = q * sin(b);
            o.x[k] = cos(a) * x + sin(a) * z; o.y[k] = y; o.z[k] = cos(a) * z - sin(a) * x;
        }
        return o;
    };
    for (int g = 0; g < groups; g++) lay(r, all4[g], 0.091 * all(1) * way(g, 0), way(g, 0), curved);
    double longest = 0, link = 0, deep = 0, hang = 0, best = 1e9, sum = 0;
    int frames = 0;
    double height = 0, after = 0;
    std::vector<Four> before;
    for (int f = 0; f < 480; f++) {
        double p = f < 239 ? 0 : f < 270 ? (f - 239) / 30.0 : 1, a0, a1, p0 = f <= 239 ? 0 : f <= 270 ? (f - 240) / 30.0 : 1;
        auto smooth = [](double p) { return M_PI / 2 * (p - sin(2 * M_PI * p) / (2 * M_PI)); };
        a0 = smooth(p0); a1 = smooth(p);
        auto t0 = std::chrono::steady_clock::now();
#pragma omp parallel for schedule(static)
        for (int g = 0; g < groups; g++) {
            Four &q = all4[g];
            Vec d0 = way(g, a0), d1 = way(g, a1);
            for (int k = 1; k <= steps; k++) {
                double at = (double)k / steps;
                Vec d = d0 + at * all(1) * (d1 - d0);
                d = (1.0 / root(dot(d, d))) * d;
                q.to[0] = 0.091 * all(1) * d; q.to[1] = (0.091 + r.l) * all(1) * d;
                if (a1 != a0) {
                    double b = (a1 - a0) / steps;
                    q.q[0] = unit(Quat{all(cos(b / 2)), one(0, sin(b / 2), 0)} * q.q[0]);
                }
                small_step(r, q, how, bodies);
            }
        }
        double took = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() * 1000;
        if (f >= 240) { frames++; sum += took; best = fmin(best, took); }
        if (f < 239) continue;
        double tips = 0;
        for (auto &q : all4) for (int k = 0; k < 4; k++) {
            double whole = 0;
            for (int j = 1; j <= n; j++) {
                Vec u = q.x[j] - q.x[j - 1];
                double far = sqrt(dot(u, u)[k]);
                whole += far; if (f > 239) link = fmax(link, far / r.l - 1);
                deep = fmax(deep, 0.09 - sqrt(dot(q.x[j], q.x[j])[k]));
            }
            if (f == 239) hang = fmax(hang, whole / (n * r.l) - 1); else longest = fmax(longest, whole / (n * r.l) - 1);
            tips += q.x[n].y[k];
        }
        if (f == 239) { height = tips / strands; before = all4; }
        after = tips / strands;
    }
    // Is every strand where it was, as seen from the head?
    double back = 0, still = 0;
    for (int g = 0; g < groups; g++) for (int j = 0; j <= n; j++) {
        Vec p = before[g].x[j], q = all4[g].x[j], d = {q.x - p.z, q.y - p.y, q.z + p.x};
        for (int k = 0; k < 4; k++) { back += dot(d, d)[k]; still = fmax(still, sqrt(dot(all4[g].v[j], all4[g].v[j])[k])); }
    }
    if (getenv("WHO")) for (int g = 0, told = 0; g < groups; g++) for (int k = 0; k < 4; k++) {
        double fast = 0; int at = 0;
        for (int j = 0; j <= n; j++) { double v = sqrt(dot(all4[g].v[j], all4[g].v[j])[k]); if (v > fast) fast = v, at = j; }
        if (fast < 0.1 || told++ > 3) continue;
        printf("strand %d: point %d at %.2f m/s; ", 4 * g + k, at, fast);
        for (int j = 1; j < n; j++) printf("%.0f/%.2f ", 2 * 57.3 * acos(fmin(1, fabs((conj(all4[g].q[j - 1]) * all4[g].q[j]).w[k]))), all4[g].pull[j][k] / (r.m * 9.81));
        printf("\n");
    }
    back = sqrt(back / groups / 4 / (n + 1));
    printf("%-3s strands %4d links %2d steps %3d curved %5.1f: hanging %+.3f %%, turning %+.3f %%, one link %+.3f %%, deep %.3f mm, "
           "tips %.2f then %.2f cm, moved by %.2f mm in the mean, still %.1e m/s, frame %.3f ms best %.3f, %.1f ns a link and step\n",
           how, strands, n, steps, curved, 100 * hang, 100 * longest, 100 * link, 1000 * deep, 100 * height, 100 * after, 1000 * back, still,
           sum / frames, best, best * 1e6 / strands / n / steps);
}
