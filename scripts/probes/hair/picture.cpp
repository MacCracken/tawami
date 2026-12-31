// picture.cpp — draws a head of hair from the rows that tawami_hair_drawn gives: a look at them, for README.md, and no
// part of the library. It is what soorat's S7 will do on a graphics card, without any hurry.
//
//     g++ -O2 -o build/picture scripts/probes/hair/picture.cpp
//     build/shots 0 | build/picture 512 576 35 > head.ppm         # width, height, from where, how fair the hair is
//
// It reads a line `hairs points bodies`, a line for each body (a capsule: x y z  x y z  radius), and then the rows. Each
// hair is a ribbon that faces the eye, with the light of Kajiya and Kay, "Rendering Fur with Three Dimensional Textures",
// 1989. How much light comes through to it is counted on a grid.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
struct V { double x, y, z; };
V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
V operator*(double s, V a) { return {s * a.x, s * a.y, s * a.z}; }
double dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
V unit(V a) { double l = std::sqrt(dot(a, a)); return l > 0 ? (1 / l) * a : a; }
struct Body { V a, b; double r; };
int main(int argc, char **argv) {
    const int W = argc > 1 ? atoi(argv[1]) : 900, H = argc > 2 ? atoi(argv[2]) : 1000, S = 3;
    double turn = (argc > 3 ? atof(argv[3]) : 35) * M_PI / 180, tone = argc > 4 ? atof(argv[4]) : 0;
    int hairs, points, bodies;
    if (scanf("%d %d %d", &hairs, &points, &bodies) != 3) return 1;
    std::vector<Body> body(bodies);
    for (auto &b : body)
        if (scanf("%lf %lf %lf %lf %lf %lf %lf", &b.a.x, &b.a.y, &b.a.z, &b.b.x, &b.b.y, &b.b.z, &b.r) != 7) return 1;
    getchar();
    std::vector<float> rows(size_t(hairs) * points * 4);
    if (fread(rows.data(), 4, rows.size(), stdin) != rows.size()) return 1;
    auto at = [&](int h, int p) { float *f = &rows[(size_t(h) * points + p) * 4]; return V{f[0], f[1], f[2]}; };
    // The eye looks at the middle of the hair.
    V look{0, -0.095, 0}, eye = look + 1.15 * V{std::sin(turn), 0.12, std::cos(turn)};
    V to = unit(look - eye), right = unit(cross(to, V{0, 1, 0})), up = cross(right, to);
    V light = unit(V{0.35, 0.85, 0.55}), back = unit(V{-0.7, 0.35, -0.6});
    double zoom = 2.35 * W * S;
    int w = W * S, h = H * S;
    std::vector<float> deep(size_t(w) * h, 1e9f);
    std::vector<float> color(size_t(w) * h * 3);
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) for (int c = 0; c < 3; c++)
        color[(size_t(y) * w + x) * 3 + c] = float(0.93 - 0.10 * y / h - (c == 2 ? 0.0 : 0.012));
    // How much hair is where, in cells of 6 mm.
    const int N = 110; const double cell = 0.006; V low{-0.33, -0.45, -0.33};
    std::vector<float> dense(N * N * N);
    auto cell_of = [&](V p) { int i = int((p.x - low.x) / cell), j = int((p.y - low.y) / cell), k = int((p.z - low.z) / cell);
        return i < 0 || j < 0 || k < 0 || i >= N || j >= N || k >= N ? -1 : (i * N + j) * N + k; };
    for (int i = 0; i < hairs; i++) for (int p = 0; p + 1 < points; p++) {
        V a = at(i, p), b = at(i, p + 1); int c = cell_of(0.5 * (a + b));
        if (c >= 0) dense[c] += float(std::sqrt(dot(b - a, b - a)) * rows[(size_t(i) * points + p) * 4 + 3] / (cell * cell * cell));
    }
    // How far it is from a place to the axis of a body, and where that is nearest.
    auto beside = [](const Body &b, V p) {
        V d = b.b - b.a;
        double t = dot(d, d) > 0 ? std::clamp(dot(p - b.a, d) / dot(d, d), 0.0, 1.0) : 0;
        return p - (b.a + t * d);
    };
    // How much light comes to a place from one side.
    auto comes = [&](V p, V l) {
        double sum = 0, left = 1;
        for (int s = 1; s < 34 && left == 1; s++) {
            V q = p + (s * cell) * l;
            int c = cell_of(q);
            if (c >= 0) sum += dense[c] * cell;
            for (auto &b : body) { V e = beside(b, q); if (dot(e, e) < b.r * b.r * 0.97) left = 0.15; }
        }
        return std::exp(-0.55 * sum) * left;
    };
    // Bodies, by rays.
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        V d = unit(zoom * to + (x - 0.5 * w) * right - (y - 0.5 * h) * up); double t = 0; const Body *hit = nullptr;
        for (int s = 0; s < 90; s++) {
            double least = 1e9;
            for (auto &b : body) {
                V e = beside(b, eye + t * d);
                double gap = std::sqrt(dot(e, e)) - b.r;
                if (gap < least) { least = gap; hit = &b; }
            }
            if (least < 1e-4) break;
            t += least;
            if (t > 3) { hit = nullptr; break; }
        }
        if (!hit) continue;
        V p = eye + t * d, n = unit(beside(*hit, p));
        double s = 0.30 + 0.75 * std::max(0.0, dot(n, light)) * comes(p + 0.004 * n, light);
        size_t i = size_t(y) * w + x; deep[i] = float(dot(p - eye, to));
        color[i * 3] = float(0.80 * s); color[i * 3 + 1] = float(0.62 * s); color[i * 3 + 2] = float(0.52 * s);
    }
    for (int i = 0; i < hairs; i++) {
        double own = 0.85 + 0.3 * std::fmod(i * 0.754877, 1.0);
        double base[3] = {0.30 * own + 0.25 * tone, 0.17 * own + 0.17 * tone, 0.085 * own + 0.08 * tone};
        std::vector<double> lit(points), rim(points);
        for (int p = 0; p < points; p++) { lit[p] = comes(at(i, p), light); rim[p] = comes(at(i, p), back); }
        for (int p = 0; p + 1 < points; p++) {
            V a = at(i, p), b = at(i, p + 1), along = unit(b - a), see = unit(eye - a);
            double wide = rows[(size_t(i) * points + p) * 4 + 3];
            auto shine = [&](V l, double much, double *out) {
                double tl = dot(along, l), te = dot(along, see);
                double sl = std::sqrt(std::max(0.0, 1 - tl * tl)), se = std::sqrt(std::max(0.0, 1 - te * te));
                double hard = std::pow(std::max(0.0, sl * se - tl * te), 60.0);
                for (int c = 0; c < 3; c++) out[c] += much * (1.25 * sl * base[c] + 0.32 * hard * (0.5 + base[c]));
            };
            auto screen = [&](V q, double *s) {
                V r = q - eye;
                s[2] = dot(r, to);
                s[0] = 0.5 * w + zoom * dot(r, right) / s[2];
                s[1] = 0.5 * h - zoom * dot(r, up) / s[2];
            };
            double s[3], e[3]; screen(a, s); screen(b, e);
            double half = std::max(0.5, 0.5 * wide * zoom / s[2]);
            int n = int(std::ceil(std::max(std::fabs(e[0] - s[0]), std::fabs(e[1] - s[1])))) + 1;
            double dx = e[0] - s[0], dy = e[1] - s[1], l = std::sqrt(dx * dx + dy * dy); if (l > 0) { dx /= l; dy /= l; }
            for (int k = 0; k <= n; k++) {
                double t = double(k) / n, out[3] = {0.16 * base[0], 0.16 * base[1], 0.17 * base[2]};
                shine(light, lit[p] + t * (lit[p + 1] - lit[p]), out); shine(back, 0.45 * (rim[p] + t * (rim[p + 1] - rim[p])), out);
                double z = s[2] + t * (e[2] - s[2]);
                for (double o = -half + 0.5; o <= half - 0.499; o += 1) {
                    int x = int(s[0] + t * (e[0] - s[0]) - o * dy), y = int(s[1] + t * (e[1] - s[1]) + o * dx);
                    if (x < 0 || y < 0 || x >= w || y >= h) continue;
                    size_t j = size_t(y) * w + x; if (z >= deep[j]) continue; deep[j] = float(z);
                    for (int c = 0; c < 3; c++) color[j * 3 + c] = float(out[c]);
                }
            }
        }
    }
    printf("P6\n%d %d\n255\n", W, H);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (int c = 0; c < 3; c++) {
        double sum = 0; for (int j = 0; j < S; j++) for (int i = 0; i < S; i++) sum += color[(size_t(y * S + j) * w + x * S + i) * 3 + c];
        putchar(int(std::clamp(std::pow(sum / (S * S), 1 / 1.6), 0.0, 1.0) * 255 + 0.5));
    }
}
