#!/usr/bin/env python3
"""Writes src/fours.cyr: the hottest loops, four things at a time, as machine code for x86-64 with AVX2 (ADR 0026).

    python3 scripts/fours.py                    # writes src/fours.cyr
    python3 scripts/fours.py --check            # fails when that isn't what is there
    python3 scripts/fours.py --show NAME        # prints one kernel as an assembler would

Each kernel stands for a loop in Cyrius, and does the same operations in the same order, so that every bit is the same
(tests/fours.tcyr). It is written down here as sums and products of `Value`s, four f64s each. `Kernel.assemble` gives them
registers, puts aside what there is no room for, and checks each instruction: that what it reads is what was meant.

What differs from Cyrius is what a branch does. All four go both ways, and a mask says which result counts. Where one of
the four is out of the ordinary, a kernel stops before them, and the loop in Cyrius does these.

It needs `as` and `objdump` from the GNU binutils.
"""
import os
import re
import subprocess
import sys
import tempfile
import textwrap

RECORDS = ('r8', 'r9', 'r10', 'r11')


class Value:
    """Four f64s. They are never changed, so what is worked out from the same ones is worked out once."""
    def __init__(self, k, at=None):
        self.k, self.at = k, at            # at: where it lies in memory, when that is all there is to it

    def __add__(self, o): return self.k.op('vaddpd', self, o, True)
    def __sub__(self, o): return self.k.op('vsubpd', self, o)
    def __mul__(self, o): return self.k.op('vmulpd', self, o, True)
    def __truediv__(self, o): return self.k.op('vdivpd', self, o)
    def __and__(self, o): return self.k.op('vandpd', self, o, True)
    def __or__(self, o): return self.k.op('vorpd', self, o, True)
    def __lt__(self, o): return self.k.compare(self, o, 0x11)
    def __le__(self, o): return self.k.compare(self, o, 0x12)
    def __gt__(self, o): return self.k.compare(self, o, 0x1E)
    def __ge__(self, o): return self.k.compare(self, o, 0x1D)


class Kernel:
    """One loop. What its body does is written down first, and gets its registers afterwards."""
    SAVE, SPILL = 0, 0                     # set in layout()

    def __init__(self, name, args, numbers=(), words=()):
        """numbers and words: what lies on the desk, in this order. All that the caller keeps there has to be among
        them, whether the kernel reads it or not: behind them it puts things aside."""
        self.name, self.args, self.numbers, self.words = name, args, numbers, words
        self.nodes, self.seen = [], {}
        self.slots = {}
        assert len(set(numbers) | set(words)) == len(numbers) + len(words), 'two things of one name on the desk'
        for i, n in enumerate(numbers): self.slots[n] = 32 * i
        for i, n in enumerate(words): self.slots[n] = 32 * len(numbers) + 8 * i
        self.free = 32 * len(numbers) + 32 * ((len(words) + 3) // 4)

    # ── what can be written down ──
    def node(self, text, ins=(), out=False, key=None, fold=False, swap=False):
        if key is not None and key in self.seen: return self.seen[key]
        v = Value(self) if out else None
        self.nodes.append([text, list(ins), v, fold, swap])
        if text is None: self.seen.clear()     # nothing that was worked out before is there any more
        if key is not None: self.seen[key] = v
        return v

    def raw(self, text): self.node(text)

    def slot(self, v=None):
        """A place on the desk for four f64s, which keeps its place across the turns of a loop."""
        at = Value(self, f'[rdx+{self.free}]')
        self.free += 32
        if v is not None: self.store(at.at, v)
        return at

    def label(self, name):
        """A place to jump to. Whoever comes there finds nothing in the registers."""
        self.node(None)
        self.raw(f'{name}:')

    def jump(self, text):
        """The end of a loop's body."""
        self.node(None)
        self.raw(text)
    def number(self, name): return Value(self, f'[rdx+{self.slots[name]}]')
    def word(self, name): return f'[rdx+{self.slots[name]}]'
    def load(self, at): return self.node(f'vmovupd {{0}}, {at}', out=True)
    def store(self, at, v): self.node(f'vmovupd {at}, {{1}}', [v])

    def op(self, name, a, b, swap=False):
        return self.node(name + ' {0}, {1}, {2}', [a, b], True, (name, id(a), id(b)), True, swap)

    def compare(self, a, b, how):
        return self.node(f'vcmppd {{0}}, {{1}}, {{2}}, {how}', [a, b], True, ('cmp', how, id(a), id(b)), True)

    def same_word(self, a, b): return self.op('vpcmpeqq', a, b, True)
    def larger_word(self, a, b): return self.op('vpcmpgtq', a, b)
    def equal(self, a, b): return self.compare(a, b, 0x00)
    def differs(self, a, b): return self.compare(a, b, 0x04)
    def more(self, a, b): return self.op('vmaxpd', a, b)       # a > b ? a : b, as _tawami_more
    def less(self, a, b): return self.op('vminpd', a, b)
    def without(self, a, b): return self.op('vandnpd', b, a)   # a where b isn't
    def sqrt(self, a): return self.node('vsqrtpd {0}, {1}', [a], True, ('sqrt', id(a)), True)
    def pick(self, mask, yes, no):                             # yes where the mask is, else no
        return self.node('vblendvpd {0}, {1}, {2}, {3}', [no, yes, mask], True)

    def turn(self, a, b, c, d, want=4):
        """Four rows become four columns, or the other way round. want: how many of them are needed."""
        s = lambda n, x, y: self.node(n + ' {0}, {1}, {2}', [x, y], True, fold=True)
        p = lambda x, y, how: self.node(f'vperm2f128 {{0}}, {{1}}, {{2}}, {how}', [x, y], True, fold=True)
        t0, t2 = s('vunpcklpd', a, b), s('vunpcklpd', c, d)
        t1, t3 = s('vunpckhpd', a, b), s('vunpckhpd', c, d)
        return [p(t0, t2, 0x20), p(t1, t3, 0x20), p(t0, t2, 0x31), p(t1, t3, 0x31)][:want]

    def gather(self, ats):
        """Four f64s from anywhere."""
        two = lambda a, b: self.node(f'vmovhpd x{{0}}, x{{1}}, {b}', [self.node(f'vmovsd x{{0}}, {a}', out=True)], True)
        return self.node('vinsertf128 {0}, {1}, x{2}, 1', [two(*ats[:2]), two(*ats[2:])], True)

    def most_of(self, a):
        """The largest of the four, four times."""
        half = self.node('vextractf128 x{0}, {1}, 1', [a], True)
        two = self.node('vmaxpd x{0}, x{1}, x{2}', [a, half], True)
        one = self.node('vmaxsd x{0}, x{1}, x{2}', [two, self.node('vunpckhpd x{0}, x{1}, x{1}', [two], True)], True)
        return self.node('vbroadcastsd {0}, x{1}', [one], True)

    def store_three(self, base, at, v):
        """The first three of the four, and nothing behind them: that may be somebody else's, on another thread."""
        self.node(f'vmovupd [{base}+{at}], x{{1}}', [v])
        self.node(f'vmovlpd [{base}+{at + 16}], x{{1}}', [self.node('vextractf128 x{0}, {1}, 1', [v], True)])

    def with_last(self, a, b): return self.node('vblendpd {0}, {1}, {2}, 8', [a, b], True)
    def broadcast(self, at): return self.node(f'vbroadcastsd {{0}}, {at}', out=True)
    def negative(self, a): return self.op('vxorpd', a, self.sign)

    def dot(self, a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    def unless_all(self, mask, label):
        self.node('vmovmskpd eax, {1}', [mask])
        self.raw('cmp eax, 15')
        self.raw(f'jne {label}')

    def unless_none(self, mask, label):
        self.node('vmovmskpd eax, {1}', [mask])
        self.raw('test eax, eax')
        self.raw(f'jnz {label}')

    # ── registers ──
    def assemble(self):
        nodes = self.nodes
        # What nobody needs isn't done.
        while True:
            used = {id(v) for n in nodes for v in n[1]}
            left = [n for n in nodes if n[2] is None or id(n[2]) in used]
            if len(left) == len(nodes): break
            nodes = left
        uses = {}
        for i, n in enumerate(nodes):
            for v in n[1]: uses.setdefault(id(v), []).append(i)
        lines, where, held, spilled = [], {}, {}, {}
        slots = []
        # What each register and each place in memory really has, kept apart from the above: every instruction is
        # checked against it.
        real, stored = {}, {}
        def next_use(v, i):
            for u in uses.get(id(v), []):
                if u >= i: return u
            return 1 << 30
        def room(i, keep):
            for r in range(16):
                if r not in held: return r
            r = max((r for r in held if r not in keep), key=lambda r: next_use(held[r], i))
            v = held.pop(r)
            del where[id(v)]
            if next_use(v, i) < 1 << 30 and id(v) not in spilled and v.at is None:
                free = next((s for s in range(len(slots)) if slots[s] is None), None)
                if free is None: slots.append(None); free = len(slots) - 1
                slots[free] = v
                spilled[id(v)] = free
                lines.append(f'vmovupd [rdx+SPILL+{32 * free}], ymm{r}')
                stored[free] = real[r]
            return r
        def place(v): return v.at if v.at else f'[rdx+SPILL+{32 * spilled[id(v)]}]'
        for i, (text, ins, out, fold, swap) in enumerate(nodes):
            if text is None:                   # only what has a place of its own may be needed after a label
                for r, v in list(held.items()):
                    assert v.at or next_use(v, i) == 1 << 30, (self.name, 'something is kept across a label')
                assert not any(next_use(v, i) < 1 << 30 for v in slots if v is not None), (self.name, 'put aside across a label')
                held.clear(); where.clear(); real.clear()
                continue
            ins = list(ins)
            if swap and len(ins) == 2 and id(ins[0]) not in where and id(ins[1]) in where: ins.reverse()
            names, keep = [], set()
            for v in ins:
                if id(v) in where: keep.add(where[id(v)])
            for n, v in enumerate(ins):
                if id(v) in where: names.append(f'ymm{where[id(v)]}'); continue
                last = n == len(ins) - 1
                if fold and last and (v.at or next_use(v, i + 1) > i + 6): names.append(place(v)); continue
                r = room(i, keep)
                lines.append(f'vmovupd ymm{r}, {place(v)}')
                real[r] = v if v.at else stored[spilled[id(v)]]
                held[r], where[id(v)] = v, r
                keep.add(r)
                names.append(f'ymm{r}')
            over = []                          # its place in memory only afterwards: this may still read it
            for v in ins:                      # whose last use this is gives its register back
                if next_use(v, i + 1) == 1 << 30:
                    if id(v) in where: held.pop(where.pop(id(v)), None)
                    if id(v) in spilled: over.append(spilled.pop(id(v)))
            if out is not None:
                r = room(i + 1, {int(x[3:]) for x in names if x.startswith('ymm')} & set(held))
                held[r], where[id(out)] = out, r
                names.insert(0, f'ymm{r}')
            else: names.insert(0, '')
            for v, name in zip(ins, names[1:]):
                if name.startswith('ymm'): assert real[int(name[3:])] is v, (self.name, text)
                elif not v.at: assert stored[int(name[len('[rdx+SPILL+'):-1]) // 32] is v, (self.name, text)
            if out is not None: real[int(names[0][3:])] = out
            lines.append(text.format(*names).replace('xymm', 'xmm'))
            for n in over: slots[n] = None
        self.lines, self.many = lines, len(slots)
        return lines


def code(k):
    """The whole function: arguments, the loop, and what Windows wants to find again."""
    body = k.assemble()
    spill, save = k.free, k.free + 32 * k.many
    # What Windows wants to find again: only what the body uses.
    used = [i for i in range(6, 16) if re.search(rf'[xy]mm{i}\b', '\n'.join(body))]
    k.size = save + 16 * len(used)
    head = [f'mov {r}, [rbp-{8 * (i + 1)}]' for i, r in enumerate(k.args)]
    keep = ['push rsi', 'push rdi']
    if used: keep.append(f'mov rdx, [rbp-{8 * (k.args.index("rdx") + 1)}]')
    keep += [f'vmovups [rdx+{save + 16 * n}], xmm{i}' for n, i in enumerate(used)]
    back = [f'vmovups xmm{i}, [rdx+{save + 16 * n}]' for n, i in enumerate(used)] + ['pop rdi', 'pop rsi']
    lines = head + ['1:'] + body + ['9:', 'vzeroupper', f'mov [rbp-{8 * (len(k.args) + 1)}], rsi']
    lines = [x.replace('SPILL', str(spill)) for x in lines]
    return keep, lines, back


def octets(lines):
    """The bytes of each instruction, by the GNU assembler."""
    with tempfile.TemporaryDirectory() as d:
        s, o = os.path.join(d, 'k.s'), os.path.join(d, 'k.o')
        open(s, 'w').write('.intel_syntax noprefix\n' + '\n'.join(lines) + '\n')
        subprocess.run(['as', '--64', '-o', o, s], check=True)
        out = subprocess.run(['objdump', '-d', '-M', 'intel', '-w', '--insn-width=16', o], check=True, capture_output=True, text=True).stdout
    rows = []
    for l in out.splitlines():
        m = re.match(r'\s*[0-9a-f]+:\t((?:[0-9a-f]{2} )+)\s*\t?(.*)$', l)
        if m: rows.append((m.group(1).split(), re.sub(r'\s+', ' ', m.group(2)).strip()))
    return rows


def written(k):
    """The function in Cyrius."""
    keep, lines, back = code(k)
    out = textwrap.wrap(' '.join(k.about.split()), 119, initial_indent='# ', subsequent_indent='# ')
    out += [f'fn {k.name}({", ".join(k.names)}): i64 {{', f'    var left = {k.names[0]};', '    #ifdef CYRIUS_ARCH_X86']
    for rows, windows in ((octets(keep), 1), (octets(lines), 0), (octets(back), 1)):
        if windows: out.append('    #ifdef CYRIUS_TARGET_WIN')
        out.append('    asm {')
        all = [f'0x{x.upper()};' for b, _ in rows for x in b]
        # Without spaces, as cyrius distlib takes a file of a megabyte and not more.
        for n in range(0, len(all), 22): out.append('        ' + ''.join(all[n:n + 22]))
        out.append('    }')
        if windows: out.append('    #endif')
    out += ['    #endif', '    return left;', '}']
    return '\n'.join(out) + '\n'


def shown(k):
    """The same for a reader."""
    return '\n'.join(text for _, text in octets(code(k)[1]))


# ── what the kernels of the rules have in common ──

NUMBERS = ('hh', 'learn', 'h', 'zero', 'one', 'sign', 'tiny')      # four times each, as _tawami_desk_for puts them
WORDS = ('to', 'rules')


class Rules(Kernel):
    """A loop over fours of rules, from `from` on. It ends at `to`, or before a four of which one rule is out of the
    ordinary: that one is for the code in Cyrius."""
    def __init__(self, name, about, back=False):
        super().__init__(name, ('rsi', 'rdi', 'rcx', 'rdx'), NUMBERS, WORDS)
        self.names, self.about, self.back = ('from', 'places', 'others', 'desk'), about, back
        for n in NUMBERS: setattr(self, n, self.number(n))
        self.raw(f'cmp rsi, {self.word("to")}')
        self.raw('jb 9f' if back else 'jae 9f')
        for i, r in enumerate(RECORDS):
            self.raw(f'mov {r}, [rsi+{8 * i}]')
            if i: self.raw(f'and {r}, -2')         # _TAWAMI_AGAIN
        for r in RECORDS: self.raw(f'add {r}, {self.word("rules")}')

    def finish(self):
        self.raw('8:')
        self.raw('sub rsi, 32' if self.back else 'add rsi, 32')
        self.raw('jmp 1b')
        return self

    def rows(self, field, base='rdi', want=4):
        """x, y, z and w of the rows of those points whose numbers are at `field` of the rules."""
        rows = []
        for r in RECORDS:
            self.raw(f'mov rax, [{r}+{field}]')
            self.raw('shl rax, 5')
            rows.append(self.load(f'[{base}+rax]'))
        return self.turn(*rows, want=want)

    def put_rows(self, field, v, base='rdi'):
        for r, row in zip(RECORDS, self.turn(*v)):
            self.raw(f'mov rax, [{r}+{field}]')
            self.raw('shl rax, 5')
            self.store(f'[{base}+rax]', row)

    def fields(self, at, want=4): return self.turn(*[self.load(f'[{r}+{at}]') for r in RECORDS], want=want)

    def put_fields(self, at, v):
        for r, row in zip(RECORDS, self.turn(*v)): self.store(f'[{r}+{at}]', row)

    def moved(self, field, v, part, way, base='rdi', sign=1):
        """The points at `field` go `part` of the way, or back."""
        go = [part * w for w in way]
        self.put_rows(field, [v[i] + go[i] if sign > 0 else v[i] - go[i] for i in range(3)] + [v[3]], base)


# ── the kernels ──

def pull():
    k = Rules('_tawami_pull_fours', '_tawami_pull, four springs at a time.')
    a, b = k.rows(0), k.rows(8)
    length, soft, knows, force = k.fields(16)
    d = [a[i] - b[i] for i in range(3)]
    far = k.sqrt(k.dot(d, d))
    give = a[3] + b[3] + soft * k.hh
    k.unless_all((far > k.zero) & (give > k.zero), '9f')
    more = (length - far - soft * knows) / give
    f = more / far
    k.moved(0, a, a[3] * f, d)
    k.moved(8, b, b[3] * f, d, sign=-1)
    newtons = more * k.hh
    k.put_fields(16, [length, soft, knows + k.learn * newtons, knows + newtons])
    return k.finish()


def pull_back():
    k = Rules('_tawami_pull_back_fours', '_tawami_pull_back, four springs at a time. others: the row with the marks.', True)
    marks = k.rows(0, 'rcx')[3] + k.rows(8, 'rcx')[3]
    marked = marks > k.zero
    k.node('vmovmskpd eax, {1}', [marked])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    a, b = k.rows(0), k.rows(8)
    length, soft, knows, force = k.fields(16)
    d = [a[i] - b[i] for i in range(3)]
    far = k.sqrt(k.dot(d, d))
    give = a[3] + b[3] + soft * k.hh
    k.unless_all((far > k.zero) & (give > k.zero), '9f')
    more = (length - far - soft * force) / give
    fa = a[3] * more / far
    fb = k.negative(b[3]) * more / far
    newtons = more * k.hh
    k.put_rows(0, [k.pick(marked, a[i] + fa * d[i], a[i]) for i in range(3)] + [a[3]])
    k.put_rows(8, [k.pick(marked, b[i] + fb * d[i], b[i]) for i in range(3)] + [b[3]])
    k.put_fields(16, [length, soft, k.pick(marked, knows + k.learn * newtons, knows), k.pick(marked, force + newtons, force)])
    return k.finish()


def remember():
    k = Rules('_tawami_remember_fours', 'The springs of _tawami_remember_some, four at a time. others: the speeds.')
    a, b = k.rows(0), k.rows(8)
    length, soft, knows, force = k.fields(16)
    d = [a[i] - b[i] for i in range(3)]
    far = k.sqrt(k.dot(d, d))
    k.unless_all(far > k.zero, '9f')
    f = k.h * knows / far
    k.moved(0, k.rows(0, 'rcx'), a[3] * f, d, 'rcx')
    k.moved(8, k.rows(8, 'rcx'), b[3] * f, d, 'rcx', -1)
    return k.finish()


def beside(k, a, b, c, knows):
    """How far along from a to c the place nearest to b is, and what a bend has learned that points away from there."""
    e = [c[i] - a[i] for i in range(3)]
    u = [b[i] - a[i] for i in range(3)]
    ee, ue = k.dot(e, e), k.dot(u, e)
    inside = (ue > k.zero) & (ue < ee)
    beyond = (ue >= ee) & (ue > k.zero)
    t = k.pick(inside, ue / ee, k.one & beyond)
    gone = k.dot(knows, e) / ee
    return e, u, ee, t, [k.pick(inside, knows[i] - gone * e[i], knows[i]) for i in range(3)]


def straighten():
    k = Rules('_tawami_straighten_fours', '_tawami_straighten_ones, four bends at a time.')
    a, b, c = k.rows(0), k.rows(8), k.rows(16)
    soft, *knows = k.fields(24)
    e, u, ee, t, f = beside(k, a, b, c, knows)
    k.unless_all(ee > k.zero, '9f')
    r = k.one - t
    wa, wb, wc = a[3] * r, b[3], c[3] * t
    whole = wa * r + wb + wc * t + soft * k.hh
    k.unless_all(whole > k.zero, '9f')
    give = k.negative(k.one) / whole
    way = [(u[i] - t * e[i] + soft * f[i]) * give for i in range(3)]
    k.moved(0, a, wa, way, sign=-1)
    k.moved(8, b, wb, way)
    k.moved(16, c, wc, way, sign=-1)
    newtons = [w * k.hh for w in way]
    knows = [f[i] + k.learn * newtons[i] for i in range(3)]
    k.put_fields(24, [soft] + knows)
    k.put_fields(48, [knows[2]] + [f[i] + newtons[i] for i in range(3)])
    return k.finish()


def bend_remember():
    k = Rules('_tawami_bend_remember_fours', '_tawami_bend_remember_ones, four bends at a time. others: the speeds.')
    a, b, c = k.rows(0), k.rows(8), k.rows(16)
    soft, *knows = k.fields(24)
    e, u, ee, t, f = beside(k, a, b, c, knows)
    k.unless_all(ee > k.zero, '9f')
    k.moved(0, k.rows(0, 'rcx'), (t - k.one) * (k.h * a[3]), f, 'rcx')
    k.moved(8, k.rows(8, 'rcx'), k.h * b[3], f, 'rcx')
    k.moved(16, k.rows(16, 'rcx'), k.negative(t) * (k.h * c[3]), f, 'rcx')
    return k.finish()


def pass_by(k, a, b, c, d):
    """_tawami_pass: the way between the two diagonals, how far apart they are, and where on each."""
    p = [d[i] - a[i] for i in range(3)]
    q = [c[i] - b[i] for i in range(3)]
    r = [a[i] - b[i] for i in range(3)]
    n = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]
    pp, qq, pq, nn = k.dot(p, p), k.dot(q, q), k.dot(p, q), k.dot(n, n)
    k.unless_all(nn > k.tiny * (pp * qq), '9f')
    pr, qr = k.dot(p, r), k.dot(q, r)
    one = k.one / k.sqrt(nn)
    return [x * one for x in n], k.dot(n, r) * one, (pq * qr - qq * pr) / nn, (pp * qr - pq * pr) / nn


def flatten():
    k = Rules('_tawami_flatten_fours', '_tawami_flatten_ones, four twists at a time.')
    a, b, c, d = k.rows(0), k.rows(8), k.rows(16), k.rows(24)
    n, apart, t, u = pass_by(k, a, b, c, d)
    last, soft, knows, force = k.fields(24)
    r, v = k.one - t, k.one - u
    wa, wb, wc, wd = a[3] * r, b[3] * v, c[3] * u, d[3] * t
    give = wa * r + wb * v + wc * u + wd * t + soft * k.hh
    more = k.negative(apart + soft * knows) / give
    way = [more * x for x in n]
    k.moved(0, a, wa, way)
    k.moved(8, b, wb, way, sign=-1)
    k.moved(16, c, wc, way, sign=-1)
    k.moved(24, d, wd, way)
    newtons = more * k.hh
    k.put_fields(24, [last, soft, knows + k.learn * newtons, knows + newtons])
    return k.finish()


def twist_remember():
    k = Rules('_tawami_twist_remember_fours', '_tawami_twist_remember_ones, four twists at a time. others: the speeds.')
    a, b, c, d = k.rows(0), k.rows(8), k.rows(16), k.rows(24)
    n, apart, t, u = pass_by(k, a, b, c, d)
    last, soft, knows, force = k.fields(24)
    f = knows * k.h
    k.moved(0, k.rows(0, 'rcx'), f * (k.one - t) * a[3], n, 'rcx')
    k.moved(8, k.rows(8, 'rcx'), f * (u - k.one) * b[3], n, 'rcx')
    k.moved(16, k.rows(16, 'rcx'), k.negative(f) * u * c[3], n, 'rcx')
    k.moved(24, k.rows(24, 'rcx'), f * t * d[3], n, 'rcx')
    return k.finish()


class Loop(Kernel):
    """A loop from `from` to `to` by `step` bytes."""
    def __init__(self, name, about, names, numbers, words, step):
        super().__init__(name, ('rsi', 'rdi', 'rcx', 'rdx')[-len(names):] if len(names) < 4 else ('rsi', 'rdi', 'rcx', 'rdx'),
                         numbers, ('to',) + words)
        self.names, self.about, self.step = names, about, step
        for n in numbers: setattr(self, n, self.number(n))
        self.raw(f'cmp rsi, {self.word("to")}')
        self.raw('jae 9f')

    def finish(self):
        self.raw('8:')
        self.raw(f'add rsi, {self.step}')
        self.raw('jmp 1b')
        return self


def sag():
    k = Loop('_tawami_sag_fours', """
_tawami_next_sag_ones, for four pairs with a body at a time, from `from` on: where the first four begin of which one may get
into its body, or `to`, where they end. was: the row of places; moved: the row `load`. desk: _tawami_quick, its flat
and that turned round, four times each, `to`, the bytes of the row of each body in `felts`, these, and a bit for each of the four that may.""",
             ('from', 'was', 'moved', 'desk'), ('quick', 'flat', 'up'), ('wide', 'felts', 'which'), 4 * 56)
    for i, r in enumerate(RECORDS):                # what the points feel of the body
        k.raw(f'mov {r}, [rsi+{56 * i + 8}]')
        k.raw(f'imul {r}, {k.word("wide")}')
        k.raw(f'add {r}, {k.word("felts")}')
    p, f, steps = [], [], []
    for field in (16, 24, 32):
        places, felt, way = [], [], []
        for i, r in enumerate(RECORDS):
            k.raw(f'mov rax, [rsi+{56 * i + field}]')
            k.raw('shl rax, 5')
            places.append(k.load('[rdi+rax]'))
            felt.append(k.load(f'[{r}+rax]'))
            way.append(k.node('vmovsd x{0}, [rcx+rax]', out=True))
        p.append(k.turn(*places))
        f.append(k.turn(*felt))
        half = lambda a, b: k.node('vunpcklpd x{0}, x{1}, x{2}', [a, b], True)
        steps.append(k.node('vinsertf128 {0}, {1}, x{2}, 1', [half(*way[:2]), half(*way[2:])], True))
    (a, b, c), (fa, fb, fc) = p, f
    step = k.more(k.more(steps[0], steps[1]), steps[2])
    quick = step > k.quick
    even = k.equal(a[3], b[3]) & k.equal(a[3], c[3])
    same = k.equal(fa[0], fb[0]) & k.equal(fa[1], fb[1]) & k.equal(fa[2], fb[2])
    same = same & k.equal(fa[0], fc[0]) & k.equal(fa[1], fc[1]) & k.equal(fa[2], fc[2])
    x = [b[i] - a[i] for i in range(3)]
    u = [c[i] - a[i] for i in range(3)]
    v = [u[i] - x[i] for i in range(3)]
    # The loop in Cyrius takes three of the ways the other way round. That is a minus here. A thread is a face with its
    # last corner at its first, and the same comes out.
    ab, ac, bc = k.dot(fa, x), k.dot(fa, u), k.dot(fb, v)
    ba, ca, cb = k.dot(fb, x), k.dot(fc, u), k.dot(fc, v)
    most = step + a[3]
    near = (fa[3] <= most) | (fa[3] + ab <= most) | (fa[3] + ac <= most)
    near = near & ((fb[3] <= most) | (fb[3] - ba <= most) | (fb[3] + bc <= most))
    near = near & ((fc[3] <= most) | (fc[3] - ca <= most) | (fc[3] - cb <= most))
    falls = ((ab < k.flat) | (ac < k.flat)) & ((ba > k.up) | (bc < k.flat)) & ((ca > k.up) | (cb > k.up))
    left_out = k.without(even & same, quick)       # all have the same way out, as over a flat side
    k.node('vmovmskpd eax, {1}', [k.without(near & (quick | falls), left_out)])
    k.node('vmovmskpd r8d, {1}', [even])
    k.raw('xor r8d, 15')
    k.raw('or eax, r8d')
    k.raw(f'mov {k.word("which")}, rax')
    k.raw('jnz 9f')
    return k.finish()


def dip():
    k = Loop('_tawami_dip_fours', """
_tawami_next_dip_ones, for four pairs with a body at a time, from `from` on: where the first four begin of which one may
have dipped in, or `to`, where they end. desk: how far something has to move to be asked, what counts as flat, that turned
round, minus how deep one may be, and -0, four times each; then `to`, the bytes of the row of each body in `felts`, these,
and a bit for each of the four that may.""",
             ('from', 'place', 'was', 'desk'), ('still', 'flat', 'up', 'deep', 'sign'), ('wide', 'felts', 'which'), 4 * 56)
    alike = None                                   # where all points of all four have the same way out
    for i, r in enumerate(RECORDS):
        k.raw(f'mov {r}, [rsi+{56 * i + 8}]')
        k.raw(f'imul {r}, {k.word("wide")}')
        k.raw(f'add {r}, {k.word("felts")}')
        k.raw(f'mov rax, [rsi+{56 * i + 16}]')
        k.raw('shl rax, 5')
        first = k.load(f'[{r}+rax]')
        for field in (24, 32):
            k.raw(f'mov rax, [rsi+{56 * i + field}]')
            k.raw('shl rax, 5')
            same = k.node(f'vcmppd {{0}}, {{1}}, [{r}+rax], 0', [first], True)
            alike = same if alike is None else alike & same
    k.node('vmovmskpd eax, {1}', [alike])
    k.raw('and eax, 7')
    k.raw('cmp eax, 7')
    k.raw('je 8f')
    p, f, steps = [], [], []
    for field in (16, 24, 32):
        now, then, felt = [], [], []
        for i, r in enumerate(RECORDS):
            k.raw(f'mov rax, [rsi+{56 * i + field}]')
            k.raw('shl rax, 5')
            now.append(k.load('[rdi+rax]'))
            then.append(k.load('[rcx+rax]'))
            felt.append(k.load(f'[{r}+rax]'))
        a, q = k.turn(*now, want=3), k.turn(*then)
        n = k.turn(*felt)
        far = [k.without(a[i] - q[i], k.sign) for i in range(3)]
        steps.append(far[0] + far[1] + far[2])
        p.append(a + [q[3]])
        f.append(n[:3] + [n[3] - q[3]])
    (a, b, c), (fa, fb, fc) = p, f
    x = [b[i] - a[i] for i in range(4)]
    u = [c[i] - a[i] for i in range(4)]
    v = [u[i] - x[i] for i in range(4)]
    # As in `sag`. How thick it is counts along the way as well.
    ab, ac, bc = k.dot(fa, x) - x[3], k.dot(fa, u) - u[3], k.dot(fb, v) - v[3]
    ba, ca, cb = k.dot(fb, x) - x[3], k.dot(fc, u) - u[3], k.dot(fc, v) - v[3]
    near = (fa[3] <= k.deep) | (fa[3] + ab <= k.deep) | (fa[3] + ac <= k.deep)
    near = near & ((fb[3] <= k.deep) | (fb[3] - ba <= k.deep) | (fb[3] + bc <= k.deep))
    near = near & ((fc[3] <= k.deep) | (fc[3] - ca <= k.deep) | (fc[3] - cb <= k.deep))
    falls = ((ab < k.flat) | (ac < k.flat)) & ((ba > k.up) | (bc < k.flat)) & ((ca > k.up) | (cb > k.up))
    moves = k.more(k.more(steps[0], steps[1]), steps[2]) > k.still
    k.node('vmovmskpd eax, {1}', [moves & near & falls])
    k.raw(f'mov {k.word("which")}, rax')
    k.raw('test eax, eax')
    k.raw('jnz 9f')
    return k.finish()


def tile(name, about, numbers, words, does):
    """A loop over tiles of 3 x 3 points of cloth, one after the other. It stops at another one."""
    k = Loop(name, about, ('from', 'row', 'searched', 'desk'), ('zero', 'ninth', 'sixth', 'one') + numbers, words, 352)
    k.raw('mov rax, [rsi+240]')                    # wide and high: 3, and not 0 for what is no cloth
    k.raw('and rax, [rsi+248]')
    k.raw('cmp rax, 3')
    k.raw('jne 9f')
    k.raw('mov rax, [rsi+232]')
    k.raw('shl rax, 5')
    k.raw('mov r10, [rsi+256]')
    k.raw('shl r10, 5')

    def rows(*what):
        """What `what` gives for each of the nine points, line by line."""
        got = [[] for _ in what]
        for j in range(3):
            for i in range(3):
                for g, f in zip(got, what): g.append(f(f'rax+{32 * i}'))
            k.raw('add rax, r10')
        return got

    def stray(rows, mean):
        """How far one is from the mean at most, squared, for up to 12 rows."""
        off = [r - mean for r in rows]
        while len(off) % 4: off.append(off[-1])
        most = k.zero
        for n in range(0, len(off), 4):
            x = k.turn(*off[n:n + 4], want=3)
            most = k.more(most, k.dot(x, x))
        return k.most_of(most)

    def mean(rows, part=None):
        """_tawami_tile_mean"""
        all = k.zero + rows[0]
        for r in rows[1:]: all = all + r
        all = all * k.ninth
        far = k.sqrt(stray(rows, all))
        if part is not None: all, far = all * part, far * part
        return k.with_last(all, far)

    def way(p, lines, ends, at):
        """_tawami_tile_way"""
        over = k.one / k.broadcast(f'[rsi+{at}]')
        all = k.zero
        for a, b in ends: all = all + (p[b] - p[a])
        all = all * (over / k.sixth)
        return k.with_last(all, k.sqrt(stray([(p[b] - p[a]) * over for a, b in lines], all)))

    def ways(p):
        u = way(p, [(3 * j + i, 3 * j + i + 1) for j in range(3) for i in range(2)], [(3 * j, 3 * j + 2) for j in range(3)], 264)
        v = way(p, [(3 * i + j, 3 * i + j + 3) for j in range(3) for i in range(2)], [(j, j + 6) for j in range(3)], 272)
        k.store('[rsi+64]', u)
        k.store('[rsi+96]', v)

    does(k, rows, mean, ways)
    return k.finish()


def tile_moves(moved):
    def does(k, rows, mean, ways):
        k.raw(f'mov r8, {k.word("there")}')
        if moved: k.raw(f'mov r9, {k.word("before")}')
        def go(at):
            to = k.load(f'[r8+{at}]')
            return k.node(f'vsubpd {{0}}, {{1}}, [r9+{at}]', [to], True) if moved else to
        p, there, goes = rows(lambda at: k.load(f'[rdi+{at}]'), lambda at: k.load(f'[rcx+{at}]'), go)
        m, s = mean([a - b for a, b in zip(p, there)]), mean(goes, None if moved else k.part)
        k.store('[rsi]', m)
        k.store('[rsi+32]', s)
        ways(p)
        x = k.turn(m - k.path, s - k.mean, m - k.path, s - k.mean, want=3)
        far = k.turn(m, s, m, s)[3]
        k.store(k.most.at, k.more(k.most, k.sqrt(k.dot(x, x)) + far))
    row = 'places and that of the beginning' if moved else 'speeds'
    return tile(f'_tawami_tile_fours_{"later" if moved else "first"}', f"""
_tawami_tile_moves with moved = {int(moved)}, for tiles of 3 x 3 points of cloth, one after the other. It stops at another one. row,
searched: the rows where the points were at the beginning of the small step and at the search. desk, four times each: 0,
a ninth, 6 and 1, a small step, the way of all and what they have in common in this small step (x, y, z and 0), and what is
found: gone and goes, twice. Then `to`, and the rows of the {row}.""", ('part', 'path', 'mean', 'most'), ('there', 'before'), does)


def tile_begin():
    def does(k, rows, mean, ways):
        p, = rows(lambda at: k.load(f'[rdi+{at}]'))
        low = high = p[0]
        for q in p[1:]: low, high = k.less(low, q), k.more(high, q)
        ways(p)
        # x to to_z: the first of the upper corner stands behind the lower one
        k.store('[rsi+128]', low)
        k.node('vmovsd [rsi+152], x{1}', [high])
        k.node('vmovupd [rsi+160], x{1}', [k.node('vpermpd {0}, {1}, 0xF9', [high], True)])
        k.store('[rsi]', k.load(k.zero.at))
        k.raw('mov QWORD PTR [rsi+200], 0')
        k.raw('mov QWORD PTR [rsi+336], 0')
    return tile('_tawami_tile_begin_fours', """
_tawami_tile_begin for tiles of 3 x 3 points of cloth, one after the other. It stops at another one. row: the row of places. desk: 0,
a ninth, 6 and 1, four times each, and `to`.""", (), (), does)


def tile_steps(moved):
    def does(k, rows, mean, ways):
        def go(at):
            to = k.load(f'[rdi+{at}]')
            return k.node(f'vsubpd {{0}}, {{1}}, [rcx+{at}]', [to], True) if moved else to
        k.store('[rsi+32]', mean(rows(go)[0], None if moved else k.part))
    row = 'places, and searched: that of the beginning of the small step' if moved else 'speeds'
    return tile(f'_tawami_tile_steps_{"later" if moved else "first"}', f"""
_tawami_tile_steps with moved = {int(moved)}, for tiles of 3 x 3 points of cloth, one after the other. It stops at another one. row: that of the
{row}. desk: 0, a ninth, 6, 1 and a small step, four times each, and `to`.""", ('part',), (), does)


def pair():
    k = Loop('_tawami_pair_fours', """
Which of the patches from `from` to `to`, four at a time, may be within `far` of a body, as _tawami_pair_some says: their numbers go to
`out`, and the first one has number `first`. was: the row of `was`, for how thick they are. desk: 0, 0.5 and `far`, four times each,
then `to`, what the points feel of the body, `out` and `first`.""", ('from', 'places', 'was', 'desk'), ('zero', 'half', 'far'), ('felt', 'out', 'first'), 96)
    p, f, w = [], [], []
    for at in (0, 8, 16):
        rows, felt, keep = [], [], []
        for i in range(4):
            k.raw(f'mov rax, [rsi+{24 * i + at}]')
            if at == 16:                           # a thread ends where it begins
                k.raw('test rax, rax')
                k.raw(f'cmovs rax, [rsi+{24 * i}]')
            k.raw('shl rax, 5')
            rows.append(k.load('[rdi+rax]'))
            keep.append(k.node('vmovsd x{0}, [rcx+rax+24]', out=True))
            k.raw(f'add rax, {k.word("felt")}')
            felt.append(k.node('vmovsd x{0}, [rax+24]', out=True))
        half = lambda a, b: k.node('vunpcklpd x{0}, x{1}, x{2}', [a, b], True)
        four = lambda v: k.node('vinsertf128 {0}, {1}, x{2}, 1', [half(*v[:2]), half(*v[2:])], True)
        p.append(k.turn(*rows, want=3))
        f.append(four(felt))
        w.append(four(keep))
    def apart(i, j):
        x = [p[i][n] - p[j][n] for n in range(3)]
        return k.sqrt(k.dot(x, x))
    long = apart(0, 1)
    wide = k.more(k.more(long, apart(0, 2)), apart(1, 2))
    thread = k.half * (f[0] + f[1] - long)
    face = k.more(f[0], k.more(f[1], f[2])) - wide
    third = k.gather([f'[rsi+{24 * i + 16}]' for i in range(4)])
    gap = k.pick(third, thread, face)              # -1 has the sign that says so
    thick = k.more(k.more(w[0], w[1]), w[2])
    k.node('vmovmskpd eax, {1}', [gap - thick <= k.far])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    k.raw(f'mov r9, {k.word("out")}')
    k.raw('6:')
    k.raw('bsf r8d, eax')
    k.raw(f'add r8, {k.word("first")}')
    k.raw('mov [r9], r8')
    k.raw('add r9, 8')
    k.raw('lea r8d, [rax-1]')
    k.raw('and eax, r8d')
    k.raw('jnz 6b')
    k.raw(f'mov {k.word("out")}, r9')
    k.raw('8:')
    k.raw(f'add QWORD PTR {k.word("first")}, 4')
    return k.finish()


def block():
    k = Kernel('_tawami_block_fours', ('rsi', 'rdi', 'rcx', 'rdx'), ('zero', 'quarter', 'half', 'four'), ())
    k.names = ('a', 'b', 'c', 'desk')
    k.about = """
_tawami_block_room for a block of 2 x 2 tiles: `a` and the one on its right, b and c the two below. What it says is on the desk, behind
0, a quarter, 0.5 and 4, four times each."""
    for n in ('zero', 'quarter', 'half', 'four'): setattr(k, n, k.number(n))
    tiles = ('rsi', 'rsi+352', 'rdi', 'rcx')
    u, v = [k.load(f'[{t}+64]') for t in tiles], [k.load(f'[{t}+96]') for t in tiles]
    def mean(rows):
        all = k.zero
        for r in rows: all = all + r
        return all * k.quarter
    mu, mv = mean(u), mean(v)
    def far(rows, m):
        x = k.turn(*[r - m for r in rows], want=3)
        return k.turn(*rows)[3] + k.sqrt(k.dot(x, x))
    a, b = far(u, mu), far(v, mv)
    most = k.most_of(k.more(k.zero, a * a + b * b))
    x = k.turn(mu * mu, mv * mv, mu * mv, mu * mu, want=3)
    sums = x[0] + x[1] + x[2]                      # u·u, v·v and u·v
    uu, vv, uv = [k.node(f'vpermpd {{0}}, {{1}}, {i * 85}', [sums], True) for i in range(3)]
    low = k.half * (uu + vv - k.sqrt((uu - vv) * (uu - vv) + k.four * uv * uv))
    room = (k.sqrt(low) - k.sqrt(most)) * k.broadcast('[rsi+216]')
    k.node(f'vmovsd [rdx+{k.free}], x{{1}}', [room & (low > most)])
    k.free += 32
    return k


def room():
    k = Loop('_tawami_room_fours', """
The pairs of _tawami_tile_room_some, four at a time. desk, four times each: how much room a pair has to have to be left
alone, more than any has, and the least that is found, now and then. Then `to`.""",
             ('from', 'tiles', 'unused', 'desk'), ('enough', 'never', 'now', 'then'), (), 4 * 32)
    pairs = [k.load(f'[rsi+{32 * i}]') for i in range(4)]
    room = k.turn(*pairs)[2]
    near = room < k.enough
    k.node('vmovmskpd eax, {1}', [near])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    def rows(at):
        mine = []
        for i in range(4):
            k.raw(f'imul rax, [rsi+{32 * i + at}], 352')
            mine.append((k.load('[rdi+rax]'), k.load('[rdi+rax+32]')))
        return k.turn(*[m[0] for m in mine]), k.turn(*[m[1] for m in mine])
    (m, s), (n, t) = rows(0), rows(8)
    x = [m[i] - n[i] for i in range(3)]
    room = room - (k.sqrt(k.dot(x, x)) + m[3] + n[3])
    k.store(k.now.at, k.less(k.load(k.now.at), k.pick(near, room, k.never)))
    x = [s[i] - t[i] for i in range(3)]
    then = room - (k.sqrt(k.dot(x, x)) + s[3] + t[3])
    k.store(k.then.at, k.less(k.load(k.then.at), k.pick(near, then, k.never)))
    return k.finish()


# ── contacts between threads and faces ──

CLOSE = ('zero', 'one', 'sign', 'half', 'unit', 'crossing', 'wide', 'flat', 'hh', 'per', 'learn', 'hair', 'rub', 'nearly',
         'bc', 'cd', 'db', 'b', 'c', 'd')
CLOSE_WORDS = ('to', 'closes', 'was', 'loads', 'pressing', 'mask', 'eases')


class Closes(Rules):
    """A loop over fours of contacts of one kind in a round. The numbers of a contact come in rows of 32 bytes, as
    TawamiClose has them."""
    def __init__(self, name, about, kind):
        Kernel.__init__(self, name, ('rsi', 'rdi', 'rdx'), CLOSE, CLOSE_WORDS)
        self.names, self.about, self.back, self.kind = ('from', 'places', 'desk'), about, False, kind
        self.lows = self.free
        self.free += 32
        for n in CLOSE: setattr(self, n, self.number(n))
        self.raw(f'cmp rsi, {self.word("to")}')
        self.raw('jae 9f')
        for i, r in enumerate(RECORDS):
            self.raw(f'mov {r}, [rsi+{8 * i}]')
            if i: self.raw(f'and {r}, -2')
            self.raw(f'add {r}, {self.word("closes")}')
        self.raw(f'cmp QWORD PTR [r8], {kind}')
        self.raw('jne 9f')

    @property
    def unit_mask(self): return self.same_word(self.unit, self.unit)

    def clamp(self, s): return self.less(self.one, self.more(s, self.zero))
    def both(self, *m):
        a = m[0]
        for b in m[1:]: a = a & b
        return a
    def any3(self, v): return self.differs(v[0], self.zero) | self.differs(v[1], self.zero) | self.differs(v[2], self.zero)

    def way(self, w, p, flat):
        """_tawami_way: the direction w, or the line p where that isn't taken."""
        size = self.sqrt(self.dot(w, w))
        flat = flat & (size > self.zero)
        n = [x / size for x in w]
        far = self.dot(n, p)
        turned = (far < self.zero) & self.sign
        line = self.sqrt(self.dot(p, p))
        some = line > self.zero
        return ([self.pick(flat, self.op('vxorpd', n[i], turned), (p[i] / line) & some) for i in range(3)],
                self.pick(flat, self.op('vxorpd', far, turned), line))

    def look_threads(self, thick, a, b, c, d):
        """_tawami_look_threads: the parts, the way, how far, and a mask for `inner`."""
        k = self
        u, v, o = [[q[i] - p[i] for i in range(3)] for p, q in ((a, b), (c, d), (c, a))]
        aa, ee, ff, cc, bb = k.dot(u, u), k.dot(v, v), k.dot(v, o), k.dot(u, o), k.dot(u, v)
        all = aa * ee - bb * bb
        s = k.pick(all > k.crossing * aa * ee, k.clamp((bb * ff - cc * ee) / all), k.zero)
        t = k.pick(ee > k.zero, (bb * s + ff) / ee, k.zero)
        fine = (t >= k.zero) & (t <= k.one)
        end = (t > k.one) & k.one
        s = k.pick(fine, s, k.pick(aa > k.zero, k.clamp((bb * end - cc) / aa), k.zero))
        t = k.pick(fine, t, end)
        p = [o[i] + s * u[i] - t * v[i] for i in range(3)]
        inside = k.both(s > k.zero, s < k.one, t > k.zero, t < k.one)
        w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        wide = k.dot(w, w)
        n, dist = k.way(w, p, inside & (wide > k.flat * aa * ee))
        inner = inside & (wide > k.wide * thick * thick * k.more(ee, aa))
        return [k.one - s, s, t - k.one, k.negative(t)], n, dist, inner

    def look_point(self, thick, a, b, c, d):
        """_tawami_look_point for a face, with _tawami_over in it."""
        k = self
        x = [c[i] - b[i] for i in range(3)]
        y = [d[i] - b[i] for i in range(3)]
        o = [a[i] - b[i] for i in range(3)]
        d1, d2 = k.dot(x, o), k.dot(y, o)
        o = [a[i] - c[i] for i in range(3)]
        d3, d4 = k.dot(x, o), k.dot(y, o)
        o = [a[i] - d[i] for i in range(3)]
        d5, d6 = k.dot(x, o), k.dot(y, o)
        vc, vb, va = d1 * d4 - d3 * d2, d5 * d2 - d1 * d6, d3 * d6 - d5 * d4
        no = k.zero
        # From the last question to the first: each says where the nearest place is if none before it does.
        all = k.one / (va + vb + vc)
        fy, fz = vb * all, vc * all
        v = [k.one - fy - fz, fy, fz]
        code = no
        def says(mask, w, number):
            nonlocal v, code
            v = [k.pick(mask, w[i], v[i]) for i in range(3)]
            code = k.pick(mask, k.number(number), code)
        z = (d4 - d3) / (d4 - d3 + d5 - d6)
        says(k.both(va <= no, d4 - d3 >= no, d5 - d6 >= no), [no, k.one - z, z], 'cd')
        z = d2 / (d2 - d6)
        says(k.both(vb <= no, d2 >= no, d6 <= no), [k.one - z, no, z], 'db')
        says(k.both(d6 >= no, d5 <= d6), [no, no, k.one], 'd')
        z = d1 / (d1 - d3)
        says(k.both(vc <= no, d1 >= no, d3 <= no), [k.one - z, z, no], 'bc')
        says(k.both(d3 >= no, d4 <= d3), [no, k.one, no], 'c')
        says(k.both(d1 <= no, d2 <= no), [k.one, no, no], 'b')
        within = k.same_word(code, no)
        p = [a[i] - b[i] - v[1] * x[i] - v[2] * y[i] for i in range(3)]
        w = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]
        n, dist = k.way(w, p, within)
        return [k.one] + [k.negative(q) for q in v], n, dist, (within, code)

    def counts(self, within, code, owns, a, b, c, d):
        """Whether a side or a corner counts here: when the face owns it, and a corner for the point with the lower number."""
        k = self
        twice = k.zero
        for corner, other in (('b', b), ('c', c), ('d', d)):
            twice = twice | (k.same_word(code, k.number(corner)) & k.larger_word(a, other))
        return within | k.without(k.without(k.unit_mask, k.same_word(owns & code, k.zero)), twice)


def part(kind, last):
    name = ('point', 'threads')[kind] + ('_first', '_last')[last]
    about = '_tawami_part_some for fours of ' + ('points and faces', 'two threads')[kind] + ', '
    about += ('before', 'after')[last] + ' the other rules.\nIt stops at a four of another kind'
    if kind == 0: about += ', or with a thread in place of a face'
    about += '.'
    if last: about += ' Where contacts have to be eased, it stops\nbehind their four, with a bit for each of them in `eases`.'
    k = Closes(f'_tawami_part_{name}', about, kind)
    if kind == 0:                                  # a free thread is a face with two corners in one place
        for r in RECORDS:
            k.raw(f'mov rax, [{r}+40]')
            k.raw(f'cmp rax, [{r}+48]')
            k.raw('je 9f')
    awake, thick, free, wa = k.fields(64)
    wb, wc, wd, nx = k.fields(96)
    ny, nz, dist, inner = k.fields(128)
    parts, n = [wa, wb, wc, wd], [nx, ny, nz]
    lx, ly, lz, fx = k.fields(160)
    fy, fz, sx, sy = k.fields(192)
    sz, slides, busy, hue = k.fields(224)
    knows, force, slip = [lx, ly, lz], [fx, fy, fz], [sx, sy, sz]
    active = k.any3(force) | k.any3(knows) | k.same_word(inner, k.unit)
    k.node('vmovmskpd eax, {1}', [active])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    points = [k.rows(24 + 8 * i) for i in range(4)]
    k.raw(f'mov rcx, {k.word("was")}')
    was = [k.rows(24 + 8 * i, 'rcx', 3) for i in range(4)]

    def between(rows, parts): return [parts[0] * rows[0][i] + parts[1] * rows[1][i] + parts[2] * rows[2][i] + parts[3] * rows[3][i] for i in range(3)]

    def stop(points, force, slides, parts, n, gap, now, mask):
        """_tawami_stop_two, with _tawami_meet in it, for those in the mask."""
        light = parts[0] * parts[0] * points[0][3]
        for i in range(1, 4): light = light + parts[i] * parts[i] * points[i][3]
        some = light > k.zero
        p, q = between(points, parts), between(was, parts)
        up = k.dot(slip, n)
        q = [q[i] - (slip[i] - up * n[i]) for i in range(3)]
        way = [p[i] - q[i] for i in range(3)]
        if now:
            for i in range(3): gap = gap - way[i] * n[i]
        least = k.negative(k.more(gap, k.zero))
        if now:
            near = gap < k.hair
            more = k.less(k.hair, k.negative(gap))
            least = k.pick(near, more, least)
            gap = k.pick(near, gap + more, gap)
        stiff = k.hh / light
        into, held = k.dot(way, n), k.dot(force, n)
        push = held + stiff * (least - into)
        side = [force[i] - held * n[i] - stiff * (way[i] - into * n[i]) for i in range(3)]
        most = k.rub * push
        pull = k.dot(side, side)
        less = pull > most * most
        share = most / k.sqrt(pull)
        side = [k.pick(less, x * share, x) for x in side]
        new = [(side[i] + push * n[i]) & (push > k.zero) for i in range(3)]
        mask = mask & some
        moved = [new[i] - force[i] for i in range(3)]
        after = []
        for i in range(4):
            f = k.per * parts[i] * points[i][3]
            after.append([k.pick(mask, points[i][j] + f * moved[j], points[i][j]) for j in range(3)] + [points[i][3]])
        push = k.dot(new, n)
        rest = k.dot(new, new) - push * push
        slides = k.pick(mask, (rest >= k.nearly * push * push) & k.unit, slides)
        low = k.without(gap, gap > k.zero) & some
        return after, [k.pick(mask, new[i], force[i]) for i in range(3)], slides, low

    points, force, slides, low = stop(points, force, slides, parts, n, dist - thick, 0, active)
    low = low & active
    again = active & (k.any3(force) | (dist <= thick))
    look = (k.look_threads if kind else k.look_point)(thick, *points)
    oparts, on, odist = look[:3]
    same = k.dot(on, n)
    turned = (same < k.zero) & k.sign
    on = [k.op('vxorpd', x, turned) for x in on]
    odist = k.op('vxorpd', odist, turned)
    again = again & (k.op('vxorpd', same, turned) > k.half)
    points, force, slides, after = stop(points, force, slides, oparts, on, odist - thick, 1, again)
    low = k.pick(again, after, low)
    presses = active & k.any3(force)
    if last:
        old = [x & presses for x in knows]
        knows = [k.pick(active, old[i] + k.learn * (force[i] - old[i]), knows[i]) for i in range(3)]
    for i in range(4): k.put_rows(24 + 8 * i, points[i])
    k.put_fields(160, knows + [force[0]])
    k.put_fields(192, [force[1], force[2], sx, sy])
    k.put_fields(224, [sz, slides, busy, hue])
    k.node('vmovmskpd eax, {1}', [presses])
    k.raw(f'mov {k.word("mask")}, rax')
    # Those that stand in for others don't count.
    k.node('vmovmskpd ecx, {1}', [k.node('vpsllq {0}, {1}, 63', [k.load('[rsi]')], True)])
    k.raw('not ecx')
    k.raw('and eax, ecx')
    k.raw('popcnt eax, eax')
    k.raw(f'add {k.word("pressing")}, rax')
    if not last:
        k.raw(f'mov rcx, {k.word("loads")}')
        one = k.load(k.one.at)
        for i, r in enumerate(RECORDS):
            k.raw(f'test DWORD PTR {k.word("mask")}, {1 << i}')
            k.raw(f'jz {20 + i}f')
            for field in (24, 32, 40, 48):
                k.raw(f'mov rax, [{r}+{field}]')
                k.raw('shl rax, 5')
                k.node('vmovsd [rcx+rax+24], x{1}', [one])
            k.raw(f'{20 + i}:')
    else:
        k.store(f'[rdx+{k.lows}]', low)
        easy = k.both(active, low < k.zero, k.same_word(inner, k.unit))
        k.node('vmovmskpd eax, {1}', [easy])
        k.raw('and eax, ecx')
        k.raw('test eax, eax')
        k.raw('jz 8f')
        k.raw(f'mov {k.word("eases")}, rax')
        k.raw('add rsi, 32')
        k.raw('jmp 9f')
    return k.finish()


def look(kind):
    k = Closes(f'_tawami_look_{("point", "threads")[kind]}_fours', f"""
_tawami_look_at for fours of {('points and faces', 'two threads')[kind]}, whose points are in the row `places`. It stops at a four of another
kind{'' if kind else ', or with a thread in place of a face'}.""", kind)
    if kind == 0:
        for r in RECORDS:
            k.raw(f'mov rax, [{r}+40]')
            k.raw(f'cmp rax, [{r}+48]')
            k.raw('je 9f')
    awake, thick, free, wa = k.fields(64)
    points = [k.rows(24 + 8 * i, want=3) for i in range(4)]
    parts, n, dist, inner = (k.look_threads if kind else k.look_point)(thick, *points)
    if kind == 0:
        ids = k.fields(0), k.fields(32)
        inner = k.counts(*inner, ids[1][3], ids[0][3], *ids[1][:3])
    k.put_fields(64, [awake, thick, free, parts[0]])
    k.put_fields(96, parts[1:] + [n[0]])
    k.put_fields(128, [n[1], n[2], dist, inner & k.unit])
    return k.finish()


def near(kind):
    """Who asks is the same for all: its points are at `here` and `there`, and their numbers are `first` and `second`."""
    k = Closes.__new__(Closes)
    Kernel.__init__(k, f'_tawami_near_{("point", "threads")[kind]}_fours', ('rsi', 'rdi', 'rcx', 'rdx'), CLOSE + ('far',),
                    ('to', 'patches', 'here', 'there', 'first', 'second', 'left', 'out', 'dists'))
    k.names, k.back = ('from', 'places', 'unused', 'desk'), False
    k.about = f"""
Which patches of a list are within `far` of {('a point: faces', 'a thread: threads')[kind]} that have no point in common with it, four at a time. Their numbers
go to `out`, and how far they are {'to `dists`' if True else ''}, each as many bytes on as the list; `left` counts what is left of it.{'' if kind else ' It stops at a thread.'}"""
    for n in CLOSE + ('far',): setattr(k, n, k.number(n))
    k.raw(f'cmp QWORD PTR {k.word("left")}, 0')
    k.raw('jle 9f')
    ids = k.load('[rsi]')
    for i, r in enumerate(RECORDS):
        k.raw(f'imul {r}, [rsi+{8 * i}], 24')
        k.raw(f'add {r}, {k.word("patches")}')
        if kind == 0:
            k.raw(f'cmp QWORD PTR [{r}+16], 0')
            k.raw('jl 9f')
    k.raw(f'mov rax, {k.word("here")}')
    a = [k.broadcast(f'[rax+{8 * i}]') for i in range(3)]
    mine = [k.node(f'vpbroadcastq {{0}}, {k.word("first")}', out=True)]
    if kind:
        k.raw(f'mov rax, {k.word("there")}')
        b = [k.broadcast(f'[rax+{8 * i}]') for i in range(3)]
        mine.append(k.node(f'vpbroadcastq {{0}}, {k.word("second")}', out=True))
    fields = range(0, 16 if kind else 24, 8)
    theirs = [k.gather([f'[{r}+{f}]' for r in RECORDS]) for f in fields]
    points = [k.rows(f, want=3) for f in fields]
    joined = None
    for m in mine:
        for t in theirs:
            same = k.same_word(m, t)
            joined = same if joined is None else joined | same
    dist = k.look_threads(k.one, a, b, *points)[2] if kind else k.look_point(k.one, a, *points)[2]
    k.node('vmovmskpd r8d, {1}', [k.without(k.compare(dist, k.far, 0x1A), joined)])        # not further than that
    k.store(f'[rdx+{k.free}]', ids)
    k.store(f'[rdx+{k.free + 32}]', dist)
    k.raw(f'mov rcx, {k.word("left")}')            # what stands behind the end of the list is nothing
    k.raw('mov eax, 15')
    k.raw('cmp rcx, 4')
    k.raw('jge 7f')
    k.raw('mov eax, 1')
    k.raw('shl eax, cl')
    k.raw('dec eax')
    k.raw('7:')
    k.raw('sub rcx, 4')
    k.raw(f'mov {k.word("left")}, rcx')
    k.raw('and eax, r8d')
    k.raw('jz 8f')
    k.raw(f'mov r8, {k.word("out")}')
    k.raw(f'mov r9, {k.word("dists")}')
    k.raw('6:')
    k.raw('bsf ecx, eax')
    k.raw(f'mov r10, [rdx+rcx*8+{k.free}]')
    k.raw(f'mov r11, [rdx+rcx*8+{k.free + 32}]')
    k.raw('mov [r8], r10')
    k.raw('mov [r9], r11')
    k.raw('add r8, 8')
    k.raw('add r9, 8')
    k.raw('lea ecx, [rax-1]')
    k.raw('and eax, ecx')
    k.raw('jnz 6b')
    k.raw(f'mov {k.word("out")}, r8')
    k.raw(f'mov {k.word("dists")}, r9')
    k.free += 64
    return k.finish()


# ── bodies ──

BODY = ('x', 'y', 'z', 'ax', 'ay', 'az', 'bx', 'by', 'bz', 'cx', 'cy', 'cz', 'round', 'long', 'wide', 'deep')
LIE = ('zero', 'one', 'sign', 'half', 'unit', 'two', 'six', 'down', 'twelve', 'huge', 'flat', 'line') + BODY


class Lows(Closes):
    """A loop over fours of places on patches near one body, as TawamiLow has them."""
    def __init__(self, name, about, shape):
        Kernel.__init__(self, name, ('rsi', 'rdi', 'rdx'), LIE, ('to', 'lows', 'was', 'felts'))
        self.names, self.about, self.back, self.shape = ('from', 'row', 'desk'), about, False, shape
        for n in LIE: setattr(self, 'b_' + n if n in BODY else n, self.number(n))
        self.middle = [self.b_x, self.b_y, self.b_z]
        self.a, self.b, self.c = ([getattr(self, f'b_{d}{i}') for i in 'xyz'] for d in 'abc')
        self.raw(f'cmp rsi, {self.word("to")}')
        self.raw('jae 9f')
        self.records()

    def records(self):
        for i, r in enumerate(RECORDS):
            self.raw(f'mov {r}, [rsi+{8 * i}]')
            if i: self.raw(f'and {r}, -2')
            self.raw(f'add {r}, {self.word("lows")}')

    def size(self, a): return self.without(a, self.sign)
    def turned(self, a, mask): return self.op('vxorpd', a, mask & self.sign)

    def gap(self, p):
        """_tawami_gap: the way out, and how far."""
        k = self
        o = [p[i] - k.middle[i] for i in range(3)]
        if k.shape == 'round':
            near = k.dot(o, k.a)
            near = k.pick(near < k.zero, k.zero, near)
            near = k.pick(near > k.b_long, k.b_long, near)
            o = [k.pick(k.line, o[i] - near * k.a[i], o[i]) for i in range(3)]
            far = k.sqrt(k.dot(o, o))
            some = far > k.zero
            return [k.pick(some, o[i] / far, k.b[i]) for i in range(3)], far - k.b_round
        if k.shape == 'floor': return k.a, k.dot(o, k.a)
        if k.shape == 'disc':
            i = k.dot(o, k.a)
            o = [o[j] - i * k.a[j] for j in range(3)]
            far = k.sqrt(k.dot(o, o))
            gap = far - k.b_round
            flat = k.size(i) - k.b_long
            side = k.turned(k.one, i < k.zero)
            edge = (flat > k.zero) & (gap > k.zero)
            over = k.without(flat > gap, edge)
            some = far > k.zero
            way = [k.pick(some, o[j] / far, k.b[j]) for j in range(3)]
            slant = k.sqrt(flat * flat + gap * gap)
            up, out = side * (flat / slant), gap / slant
            n = [k.pick(over, side * k.a[j], k.pick(edge, out * way[j] + up * k.a[j], way[j])) for j in range(3)]
            return n, k.pick(over, flat, k.pick(edge, slant, gap))
        along = [k.dot(o, d) for d in (k.a, k.b, k.c)]
        d = [k.size(x) - half for x, half in zip(along, (k.b_long, k.b_wide, k.b_deep))]
        gap = k.pick(d[2] > d[1], d[2], d[1])
        gap = k.pick(d[0] > gap, d[0], gap)
        outside = gap > k.zero
        out = [x & (x > k.zero) for x in d]
        far = k.sqrt(k.dot(out, out))
        first = k.equal(d[0], gap)
        second = k.without(k.equal(d[1], gap), first)
        inner = [first & k.one, second & k.one, k.without(k.one, first | second)]
        d = [k.turned(k.pick(outside, out[i] / far, inner[i]), along[i] < k.zero) for i in range(3)]
        return ([d[0] * k.a[i] + d[1] * k.b[i] + d[2] * k.c[i] for i in range(3)], k.pick(outside, far, gap))

    def furthest(self, n):
        k = self
        i, j, c = k.dot(n, k.a), k.dot(n, k.b), k.dot(n, k.c)
        def end(x, half): return k.pick(x < k.zero, k.negative(half), half & (x > k.zero))
        if k.shape == 'round':
            x = k.pick(i < k.zero, k.zero, k.pick(i > k.zero, k.b_long, k.half * k.b_long)) & k.line
            x, y, z = x + k.b_round * i, k.b_round * j, k.b_round * c
        elif k.shape == 'box': x, y, z = end(i, k.b_long), end(j, k.b_wide), end(c, k.b_deep)
        else:
            x = end(i, k.b_long)
            side = k.sqrt(j * j + c * c)
            some = side > k.zero
            y, z = (k.b_round * j / side) & some, (k.b_round * c / side) & some
        return [k.middle[q] + x * k.a[q] + y * k.b[q] + z * k.c[q] for q in range(3)]


def lie(shape, faces, now, soon=False):
    """soon: the search ends as soon as it is certain that no place is as near as `far`."""
    kind = 'faces' if faces else 'threads'
    name = f'_tawami_lie_{kind}_{shape}' + ('_soon' if soon else '_now' if now else '')
    k = Lows(name, f"""
_tawami_lie for fours of {kind} near a {'ball or a capsule' if shape == 'round' else shape}{', where the points are now, whatever they felt before' if now else ''}{', and only if it is as near as `far` has it' if soon else ''}.""", shape)
    ends = range(3 if faces else 2)
    *ids, far = k.fields(0)
    p = [k.rows(8 * i, want=3) for i in ends]
    k.raw(f'mov rcx, {k.word("was")}')
    keep = [k.rows(8 * i, 'rcx')[3] for i in ends]
    if now:
        p = [[k.slot(x) for x in q] for q in p]
        keep, far = [k.slot(x) for x in keep], k.slot(far)
        f = []
        for q in p:
            n, gap = k.gap(q)
            f.append([k.slot(x) for x in n] + [k.slot(gap)])
    else:
        k.raw(f'mov rcx, {k.word("felts")}')
        f = [k.rows(8 * i, 'rcx') for i in ends]
    def fall(i, j): return f[i][0] * (p[j][0] - p[i][0]) + f[i][1] * (p[j][1] - p[i][1]) + f[i][2] * (p[j][2] - p[i][2])
    if not faces:
        thick = k.more(keep[0], keep[1])
        out = (f[0][3] + fall(0, 1) - thick > far) & (f[0][3] - thick > far)
        out = out | ((f[1][3] + fall(1, 0) - thick > far) & (f[1][3] - thick > far))
        e = [k.slot(p[1][i] - p[0][i]) for i in range(3)]
        long = k.slot(k.sqrt(k.dot(e, e)))
        more = k.slot(keep[1] - keep[0])
        a = [k.slot(x) for x in p[0]]
        ka = k.slot(keep[0])
        low, high = k.dot(f[0], e) - more, k.dot(f[1], e) - more
        good = k.without((low < k.down * long) & (high > k.six * long), out)
        m, n = [k.slot(x) for x in f[0][:3]], [k.slot(x) for x in f[1][:3]]
        low, high = k.slot(low), k.slot(high)
        wl, wh = k.slot(low), k.slot(high)
        start, to = k.slot(k.zero), k.slot(k.one)
        once, twice = k.slot(k.zero), k.slot(k.zero)     # which end has moved last
        good, live = k.slot(good), k.slot(good)
        if soon: first, last = k.slot(f[0][3] - ka), k.slot(f[1][3] - keep[1])        # how far both ends are
        k.raw('xor r8d, r8d')
        k.raw('xor r9d, r9d')
        k.label('20')
        k.raw('cmp r8d, 60')
        k.raw('jae 21f')
        moves = live & (to - start > k.twelve)
        k.node('vmovmskpd eax, {1}', [moves])
        k.raw('test eax, eax')
        k.raw('jz 21f')
        third = k.node('vpbroadcastq {0}, x{1}', [k.node('vmovq x{0}, r9', out=True)], True)
        x = start - wl * (to - start) / (wh - wl)
        fine = k.without((x > start) & (x < to), k.same_word(third, k.two))
        x = k.pick(fine, x, k.half * (start + to))
        g, away = k.gap([a[i] + x * e[i] for i in range(3)])
        slope = k.dot(g, e) - more
        falls = moves & (slope < k.zero)
        rises = k.without(moves, falls)
        new = [(start, k.pick(falls, x, start)), (to, k.pick(rises, x, to)), (low, k.pick(falls, slope, low)), (high, k.pick(rises, slope, high)),
               (wl, k.pick(falls, slope, k.pick(rises & twice, k.half * wl, wl))),
               (wh, k.pick(rises, slope, k.pick(falls & once, k.half * wh, wh))),
               (once, k.pick(moves, falls, once)), (twice, k.pick(moves, rises, twice)),
               (live, k.without(moves, k.size(slope) <= k.twelve * long))]
        new += [(m[i], k.pick(falls, g[i], m[i])) for i in range(3)] + [(n[i], k.pick(rises, g[i], n[i])) for i in range(3)]
        if soon:
            # Where the straight lines that touch the distance at both ends of what is left cross, it is nearest at most.
            away = away - ka - x * more
            ends = k.pick(falls, x, start), k.pick(rises, x, to)
            begins, stops = k.pick(falls, away, first), k.pick(rises, away, last)
            down, up = k.pick(falls, slope, low), k.pick(rises, slope, high)
            cross = (stops - begins - up * (ends[1] - ends[0])) / (down - up)
            never = moves & (begins + down * cross > far)
            new = [(at, k.without(v, never) if at is live else v) for at, v in new]
            new += [(first, begins), (last, stops), (good, k.without(good, never))]
        for at, v in new: k.store(at.at, v)
        k.raw('inc r8d')
        k.raw('inc r9d')
        k.raw('xor eax, eax')
        k.raw('cmp r9d, 3')
        k.raw('cmove r9d, eax')
        k.jump('jmp 20b')
        k.label('21')
        part = low / (low - high)
        at = start + part * (to - start)
        n = [m[i] + part * (n[i] - m[i]) for i in range(3)]
        size = k.sqrt(k.dot(n, n))
        good = good & (size > k.six)
        _, gap = k.gap([a[i] + at * e[i] for i in range(3)])
        parts = [k.one - at, at, k.zero]
        n, gap = [x / size for x in n], (gap - ka - at * more) / size
    else:
        ab, ac, ba, bc, ca, cb = fall(0, 1), fall(0, 2), fall(1, 0), fall(1, 2), fall(2, 0), fall(2, 1)
        alike = k.equal(keep[0], keep[1]) & k.equal(keep[1], keep[2])
        flat = ((ab >= k.flat) & (ac >= k.flat)) | ((ba >= k.flat) & (bc >= k.flat)) | ((ca >= k.flat) & (cb >= k.flat))
        out = alike & flat
        thick = k.more(keep[0], k.more(keep[1], keep[2]))
        for i, x, y in ((0, ab, ac), (1, ba, bc), (2, ca, cb)):
            out = out | ((f[i][3] - thick > far) & (f[i][3] + x - thick > far) & (f[i][3] + y - thick > far))
        u, v = [p[1][i] - p[0][i] for i in range(3)], [p[2][i] - p[0][i] for i in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        size = k.sqrt(k.dot(n, n))
        good = k.without((size > k.twelve) & (size < k.huge), out)
        n = [x / size for x in n]
        back = [k.negative(x) for x in n]
        one, two = k.furthest(back), k.furthest(n)
        under = k.dot([p[0][i] - one[i] for i in range(3)], back)
        over = k.dot([p[0][i] - two[i] for i in range(3)], n)
        up = over > under
        best = [k.pick(up, two[i], one[i]) for i in range(3)]
        gap = k.pick(up, over, under)
        x = [best[i] - p[0][i] for i in range(3)]
        def sum(q, r): return k.zero + q[0] * r[0] + q[1] * r[1] + q[2] * r[2]
        uu, vv, uv, us, vs = sum(u, u), sum(v, v), sum(u, v), sum(u, x), sum(v, x)
        all = uu * vv - uv * uv
        wb, wc = (vv * us - uv * vs) / all, (uu * vs - uv * us) / all
        wa = k.one - wb - wc
        good = good & (wa > k.six) & (wb > k.six) & (wc > k.six)
        _, there = k.gap([wa * p[0][i] + wb * p[1][i] + wc * p[2][i] for i in range(3)])
        good = k.without(good, (gap < k.zero) & (there > k.zero))
        sign = k.pick(up, k.one, k.negative(k.one))
        parts, n = [wa, wb, wc], [sign * x for x in n]
        gap = gap - wa * keep[0] - wb * keep[1] - wc * keep[2]
    if not faces: k.records()
    k.put_fields(32, parts + [good & k.unit])
    k.put_fields(64, n + [gap])
    return k.finish()


# ── all points ──

class Rows(Kernel):
    """A loop over the rows of points, four at a time, from `from` on: where it stopped, before less than four. Other rows
    are found by how far they are from the first, in bytes."""
    def __init__(self, name, about, numbers, others=(), step=128, more=()):
        super().__init__(name, ('rsi', 'rdx'), numbers, ('to',) + tuple(others) + more)
        self.names, self.about, self.bytes = ('from', 'desk'), about, step
        for n in numbers: setattr(self, n, self.number(n))
        self.raw(f'lea rax, [rsi+{step}]')
        self.raw(f'cmp rax, {self.word("to")}')
        self.raw('ja 9f')
        self.at = dict(zip(others, ('r8', 'r9', 'r10', 'r11', 'rdi', 'rcx')))
        for o in others: self.raw(f'mov {self.at[o]}, {self.word(o)}')

    def place(self, i, other=None): return f'[rsi+{32 * i}]' if other is None else f'[rsi+{self.at[other]}+{32 * i}]'
    def row(self, i, other=None): return self.load(self.place(i, other))
    def splat(self, v): return self.node('vpermpd {0}, {1}, 255', [v], True)      # its last one, four times

    def finish(self):
        self.raw(f'add rsi, {self.bytes}')
        self.raw('jmp 1b')
        return self


def fall():
    k = Rows('_tawami_fall_fours', """
_tawami_fall. desk: 0, a small step, and what gravity adds to a speed in it; then `to` and the rows of `was` and of the speeds.""",
             ('zero', 'h', 'g'), ('was', 'speeds'))
    for i in range(4):
        p = k.row(i)
        k.store(k.place(i, 'was'), k.with_last(p, k.row(i, 'was')))
        new = p + k.h * (k.row(i, 'speeds') + k.g)
        k.store(k.place(i), k.with_last(k.pick(k.splat(p) > k.zero, new, p), p))
    return k.finish()


def speed_up():
    k = Rows('_tawami_speed_up_fours', '_tawami_speed_up. desk: how much of a way is a speed; then `to` and the rows of `was` and of the speeds.',
             ('back',), ('was', 'speeds'))
    for i in range(4):
        k.store(k.place(i, 'speeds'), k.with_last((k.row(i) - k.row(i, 'was')) * k.back, k.row(i, 'speeds')))
    return k.finish()


def start():
    k = Rows('_tawami_start_fours', '_tawami_start_some. desk: the sum of the speeds; then `to` and the rows of `starts` and of the speeds.',
             ('sum',), ('starts', 'speeds'))
    sum = k.load(k.sum.at)
    for i in range(4):
        k.store(k.place(i, 'starts'), k.row(i))
        sum = sum + k.row(i, 'speeds')
    k.store(k.sum.at, sum)
    return k.finish()


def stirred_all():
    k = Rows('_tawami_stirred_all_fours', '_tawami_stirred_all. desk: the sum of the ways; then `to` and the row of `starts`.', ('sum',), ('starts',))
    sum = k.load(k.sum.at)
    for i in range(4): sum = sum + (k.row(i) - k.row(i, 'starts'))
    k.store(k.sum.at, sum)
    return k.finish()


def touches(k):
    """Which of four points can touch something: what keeps less than nothing away from bodies can't (src/coat.cyr)."""
    return k.turn(*[k.row(i, 'was') for i in range(4)])[3] >= k.zero


def furthest_of(name, about, numbers, others, way):
    """The largest square of a way, of those points that can touch something."""
    k = Rows(name, about + ' At the end 0, and behind the others the row of `was`.', ('most',) + numbers + ('zero',), others + ('was',))
    x = k.turn(*[way(k, i) for i in range(4)], want=3)
    k.store(k.most.at, k.more(k.load(k.most.at), k.dot(x, x) & touches(k)))
    return k.finish()


def rush(): return furthest_of('_tawami_rush_fours', '_tawami_rush_most, for the speeds. desk: the largest square that is found, and the mean; then `to`.',
                               ('mean',), (), lambda k, i: k.row(i) - k.mean)


def stirred_most(): return furthest_of('_tawami_stirred_most_fours', '_tawami_stirred_most. desk: the largest square, and the mean; then `to` and the row of `starts`.',
                                       ('mean',), ('starts',), lambda k, i: k.row(i) - k.row(i, 'starts') - k.mean)


def surprise(): return furthest_of('_tawami_surprise_fours', '_tawami_surprise. desk: the largest square, and a small step; then `to` and the rows of `starts` and of the speeds.',
                                   ('h',), ('starts', 'speeds'), lambda k, i: k.row(i) - k.row(i, 'starts') - k.h * k.row(i, 'speeds'))


def come():
    k = Rows('_tawami_come_fours', '_tawami_come. desk: how far they have come at most, and in this small step; -0 and 0; then `to` and the rows of `marks`, `was` and `load`.',
             ('most', 'step', 'sign', 'zero'), ('marks', 'was', 'loads'))
    def way(other):
        x = [k.without(a, k.sign) for a in k.turn(*[k.row(i) - k.row(i, other) for i in range(4)], want=3)]
        return x[0] + x[1] + x[2]
    can = touches(k)
    k.store(k.most.at, k.more(k.load(k.most.at), way('marks') & can))
    step = way('was')
    k.store(k.number('step').at, k.more(k.load(k.number('step').at), step & can))
    r = k.at['loads']
    k.node(f'vmovlpd [rsi+{r}], x{{1}}', [step])
    k.node(f'vmovhpd [rsi+{r}+32], x{{1}}', [step])
    high = k.node('vextractf128 x{0}, {1}, 1', [step], True)
    k.node(f'vmovlpd [rsi+{r}+64], x{{1}}', [high])
    k.node(f'vmovhpd [rsi+{r}+96], x{{1}}', [high])
    return k.finish()


def unmark():
    k = Rows('_tawami_unmark_fours', '_tawami_unmark, for the row `load`. desk: 0; then `to`.', ('zero',))
    zero = k.load(k.zero.at)
    for i in range(4): k.node(f'vmovlpd [rsi+{32 * i + 24}], x{{1}}', [zero])
    return k.finish()


def touch_again():
    k = Rows('_tawami_touch_again_fours', """
_tawami_touch_remember for one body, for the speeds. desk: a small step; then `to`, the row of places, and the contacts, of 48
bytes each, which are gone through with it.""", ('h',), ('places',), more=('touches',))
    k.raw(f'mov rcx, {k.word("touches")}')
    for i in range(4):
        f = k.h * k.splat(k.row(i, 'places'))
        v = k.row(i)
        k.store(k.place(i), k.with_last(v + f * k.load(f'[rcx+{48 * i}]'), v))
    k.raw(f'add QWORD PTR {k.word("touches")}, 192')
    return k.finish()


def touch_free():
    k = Rows('_tawami_touch_free_fours', """
_tawami_touch for one body, as long as it touches none of four points and none of them knows of it: then they only forget the
last small step. desk: 0, -0 and a point's mass to newtons; then `to`, the rows of `was`, of the speeds and of what the
points feel, the contacts, of 48 bytes each, which are gone through with it, and the row `load`, or 0 for all bodies but the first.""",
             ('zero', 'sign', 'hh'), ('was', 'speeds', 'felt'), more=('touches', 'loads'))
    k.raw(f'mov rcx, {k.word("touches")}')
    knows = [k.load(f'[rcx+{48 * i}]') for i in range(4)]
    x = k.turn(*knows, want=3)
    k.any3 = lambda v: k.differs(v[0], k.zero) | k.differs(v[1], k.zero) | k.differs(v[2], k.zero)
    rows = [k.row(i) for i in range(4)]
    p, q = k.turn(*rows), k.turn(*[k.row(i, 'was') for i in range(4)])
    n, mass = k.turn(*[k.row(i, 'felt') for i in range(4)]), k.turn(*[k.row(i, 'speeds') for i in range(4)])[3]
    gap = n[3] - q[3]
    least = k.negative(k.more(gap, k.zero))
    into = k.dot([p[i] - q[i] for i in range(3)], n)
    push = mass * k.hh * (least - into)
    free = p[3] > k.zero
    busy = k.any3(x) | (free & ((gap < k.zero) | (push > k.zero)))
    k.node('vmovmskpd eax, {1}', [busy])
    k.raw('test eax, eax')
    k.raw('jnz 9f')
    zero = k.load(k.zero.at)
    for i in range(4):
        k.store(f'[rcx+{48 * i}]', zero)
        k.node(f'vmovupd [rcx+{48 * i + 32}], x{{1}}', [zero])
        k.store(k.place(i), k.with_last(k.pick(k.splat(rows[i]) > zero, rows[i] + zero, rows[i]), rows[i]))
    k.raw(f'mov rax, {k.word("loads")}')
    k.raw('test rax, rax')
    k.raw('jz 7f')
    for i in range(4): k.node(f'vmovlpd [rsi+rax+{32 * i + 24}], x{{1}}', [zero])
    k.raw('7:')
    k.raw(f'add QWORD PTR {k.word("touches")}, 192')
    return k.finish()


def touch():
    names = ('zero', 'sign', 'hh', 'rub', 'one', 'creep', 'keep')
    k = Rows('_tawami_touch_fours', """
_tawami_touch for one body and four points at a time, as long as one of them touches it or knows of it: else
_tawami_touch_free_fours has less to do. desk: 0, -0, a point's mass to newtons, how the body rubs, 1, how far a point comes out
of a body in a small step, and all bits set, or none for the first body; then `to`, the rows of `was`, of the speeds and of what the points feel,
the contacts, of 48 bytes each, which are gone through with it, and the row `load`.""",
             names, ('was', 'speeds', 'felt'), more=('touches', 'loads'))
    k.raw(f'mov rcx, {k.word("touches")}')
    f = k.turn(*[k.load(f'[rcx+{48 * i}]') for i in range(4)], want=3)
    rows = [k.row(i) for i in range(4)]
    p, q = k.turn(*rows), k.turn(*[k.row(i, 'was') for i in range(4)])
    n, mass = k.turn(*[k.row(i, 'felt') for i in range(4)]), k.turn(*[k.row(i, 'speeds') for i in range(4)])[3]
    gap = n[3] - q[3]
    least = k.negative(k.more(gap, k.zero))
    way = [p[i] - q[i] for i in range(3)]
    into, held = k.dot(way, n), k.dot(f, n)
    stiff = mass * k.hh
    push = held + stiff * (least - into)
    moves = (p[3] > k.zero) & (mass > k.zero)
    does, sunk = moves & (push > k.zero), moves & (gap < k.zero)
    knows = k.differs(f[0], k.zero) | k.differs(f[1], k.zero) | k.differs(f[2], k.zero)
    # The same question as in touch_free, so that one of the two goes on.
    k.node('vmovmskpd eax, {1}', [knows | ((p[3] > k.zero) & ((gap < k.zero) | (push > k.zero)))])
    k.raw('test eax, eax')
    k.raw('jz 9f')
    # _tawami_meet
    side = [(f[i] - held * n[i]) - stiff * (way[i] - into * n[i]) for i in range(3)]
    most = k.rub * push
    pull = k.dot(side, side)
    part = k.pick(pull > most * most, most / k.sqrt(pull), k.one)
    new = [(side[i] * part + push * n[i]) & does for i in range(3)]
    free = p[3] > k.zero
    p = [k.pick(moves, p[i] + (new[i] - f[i]) / stiff, k.pick(free, p[i] + k.zero, p[i])) for i in range(3)] + [p[3]]
    new = [k.pick(moves, new[i], f[i]) for i in range(3)]
    for i, row in enumerate(k.turn(*new, new[2])): k.store_three('rcx', 48 * i + 24, row)
    # out of the body
    depth = k.negative(gap)
    out = k.pick(k.creep > depth, depth, k.creep)
    p = [k.pick(sunk, p[i] + out * n[i], p[i]) for i in range(3)] + [p[3]]
    q = [k.pick(sunk, q[i] + out * n[i], q[i]) for i in range(3)] + [q[3]]
    for i, row in enumerate(k.turn(*p)): k.store(k.place(i), row)
    for i, row in enumerate(k.turn(*q)): k.store(k.place(i, 'was'), row)
    # who is pressed by one of the bodies
    k.raw(f'mov rax, {k.word("loads")}')
    low = [k.gather([f'QWORD PTR [rsi+rax+{32 * i + 24}]' for i in range(4)])]
    load = k.pick(does, k.one, low[0] & k.keep)
    k.node('vmovlpd [rsi+rax+24], x{1}', [load])
    k.node('vmovhpd [rsi+rax+56], x{1}', [load])
    high = k.node('vextractf128 x{0}, {1}, 1', [load], True)
    k.node('vmovlpd [rsi+rax+88], x{1}', [high])
    k.node('vmovhpd [rsi+rax+120], x{1}', [high])
    k.raw(f'add QWORD PTR {k.word("touches")}, 192')
    return k.finish()


def touch_learn():
    k = Rows('_tawami_touch_learn_fours', """
What contacts of points with a body learn at the end of _tawami_touch, for records of 48 bytes. desk: 0, and the part that they learn;
then `to`.""", ('zero', 'learn'), step=192)
    for i in range(4):
        knows, force = k.load(f'[rsi+{48 * i}]'), k.load(f'[rsi+{48 * i + 24}]')
        # none of the three is anything but 0: the fourth isn't one of them
        some = k.differs(k.with_last(force, k.zero), k.zero)
        any = k.node('vpermpd {0}, {1}, 0', [some], True) | k.node('vpermpd {0}, {1}, 85', [some], True) | k.node('vpermpd {0}, {1}, 170', [some], True)
        new = k.pick(k.learn > k.zero, knows + k.learn * (force - knows), knows) & any
        k.store(f'[rsi+{48 * i}]', k.with_last(new, knows))
    return k.finish()


def ease(shape):
    """Four contacts whose parts are too near from the beginning of the small step."""
    numbers = LIE + ('creep', 'lows', 'wanted')
    k = Lows.__new__(Lows)
    Kernel.__init__(k, f'_tawami_ease_{shape}_fours', ('rsi', 'rdi', 'rdx'), numbers, ('closes', 'was', 'felts', 'eased'))
    k.names, k.back, k.shape = ('from', 'places', 'desk'), False, shape
    near = {'none': 'no body', 'floor': 'a floor', 'disc': 'a disc', 'box': 'a box', 'round': 'a ball or a capsule'}[shape]
    k.about = f"""
_tawami_part_ease for one four of contacts in a list, in a world with {near} in it. desk: as for _tawami_lie_all with
that body, then how far one is moved at most, how much each is too near, below 0, and which of them are meant, as masks.
`eased`: whether one was moved."""
    for n in numbers: setattr(k, 'b_' + n if n in BODY else n, k.number(n))
    k.middle = [k.b_x, k.b_y, k.b_z]
    k.a, k.b, k.c = ([getattr(k, f'b_{d}{i}') for i in 'xyz'] for d in 'abc')
    for i, r in enumerate(RECORDS):
        k.raw(f'mov {r}, [rsi+{8 * i}]')
        k.raw(f'and {r}, -2')
        k.raw(f'add {r}, {k.word("closes")}')
    parts = [k.fields(64)[3]]
    *more, nx = k.fields(96)
    parts += more
    n = [nx] + k.fields(128)[:2]
    up = k.negative(k.lows)
    out = k.pick(k.creep > up, up, k.creep)
    p = [k.rows(24 + 8 * i) for i in range(4)]
    k.raw(f'mov rcx, {k.word("was")}')
    q = [k.rows(24 + 8 * i, 'rcx') for i in range(4)]
    f = None
    if shape != 'none':
        k.raw(f'mov rcx, {k.word("felts")}')
        f = [k.rows(24 + 8 * i, 'rcx') for i in range(4)]
    gives, light = [], k.zero
    for i in range(4):
        g = parts[i] * p[i][3]
        if f: g = k.without(g, (f[i][3] - q[i][3] < out) & (parts[i] * k.dot(f[i], n) < k.zero))
        gives.append(g)
        light = light + parts[i] * g
    good = k.wanted & (light > k.zero)
    k.node('vmovmskpd eax, {1}', [good])
    k.raw(f'mov {k.word("eased")}, rax')
    for i in range(4):
        moves = good & k.differs(gives[i], k.zero)
        go = out * gives[i] / light
        way = [go * x for x in n]
        k.put_rows(24 + 8 * i, [k.pick(moves, p[i][j] + way[j], p[i][j]) for j in range(3)] + [p[i][3]])
        there = [k.pick(moves, q[i][j] + way[j], q[i][j]) for j in range(3)]
        k.raw(f'mov rcx, {k.word("was")}')
        k.put_rows(24 + 8 * i, there + [q[i][3]], 'rcx')
        if f:
            m, gap = k.gap(there)
            k.raw(f'mov rcx, {k.word("felts")}')
            k.put_rows(24 + 8 * i, [k.pick(moves, m[j], f[i][j]) for j in range(3)] + [k.pick(moves, gap, f[i][3])], 'rcx')
    return k


HOLD = LIE + ('hh', 'per', 'hair', 'rub', 'tenth', 'nines', 'small', 'level')


def feel(shape):
    k = Lows.__new__(Lows)
    Kernel.__init__(k, f'_tawami_feel_{shape}_fours', ('rsi', 'rdx'), LIE, ('to', 'felt'))
    k.names, k.back, k.shape = ('from', 'desk'), False, shape
    k.about = f"""
_tawami_feel_some for a {'ball or a capsule' if shape == 'round' else shape}, for the rows of places from `from` on, four at a time. `felt`: how far the row of what they feel is
from that, in bytes."""
    for n in LIE: setattr(k, 'b_' + n if n in BODY else n, k.number(n))
    k.middle = [k.b_x, k.b_y, k.b_z]
    k.a, k.b, k.c = ([getattr(k, f'b_{d}{i}') for i in 'xyz'] for d in 'abc')
    k.raw('lea rax, [rsi+128]')
    k.raw(f'cmp rax, {k.word("to")}')
    k.raw('ja 9f')
    k.raw(f'mov r8, {k.word("felt")}')
    n, gap = k.gap(k.turn(*[k.load(f'[rsi+{32 * i}]') for i in range(4)], want=3))
    for i, row in enumerate(k.turn(*n, gap)): k.store(f'[rsi+r8+{32 * i}]', row)
    k.raw('add rsi, 128')
    k.raw('jmp 1b')
    return k


class Holds(Lows):
    """A loop over fours of holds at one body, as TawamiHold has them. A thread is a face with its last corner at its first,
    which has no part in it. That corner is written first, and what is written after it counts."""
    def __init__(self, name, about, shape):
        Kernel.__init__(self, name, ('rsi', 'rdi', 'rdx'), HOLD,
                        ('to', 'holds', 'was', 'lows', 'speeds', 'out', 'mask', 'kind', 'body'))
        self.names, self.about, self.back, self.shape = ('from', 'places', 'desk'), about, False, shape
        for n in HOLD: setattr(self, 'b_' + n if n in BODY else n, self.number(n))
        self.middle = [self.b_x, self.b_y, self.b_z]
        self.a, self.b, self.c = ([getattr(self, f'b_{d}{i}') for i in 'xyz'] for d in 'abc')
        self.raw(f'cmp rsi, {self.word("to")}')
        self.raw('jae 9f')
        for i, r in enumerate(RECORDS):
            self.raw(f'mov {r}, [rsi+{8 * i}]')
            if i: self.raw(f'and {r}, -2')
            self.raw(f'add {r}, {self.word("holds")}')

    def lows(self):
        """The lowest places, one for each hold of the list: parts and there, way and gap."""
        self.raw(f'mov rcx, {self.word("lows")}')
        rows = [[self.load(f'[rcx+{128 * i + at}]') for i in range(4)] for at in (32, 64)]
        self.raw(f'add QWORD PTR {self.word("lows")}, 512')
        return self.turn(*rows[0]), self.turn(*rows[1])

    def same_place(self, w, v):
        far = [self.size(w[i] - v[i]) for i in range(3)]
        return self.more(far[0], self.more(far[1], far[2])) < self.tenth

    def follow(self, p, keep, parts, n):
        """_tawami_follow where the hold stays: how far it is, and the way out."""
        k = self
        at = [parts[0] * p[0][i] + parts[1] * p[1][i] + parts[2] * p[2][i] for i in range(3)]
        m, gap = k.gap(at)
        gap = gap - parts[0] * keep[0] - parts[1] * keep[1] - parts[2] * keep[2]
        fits = k.dot(m, n) > k.nines
        return [k.pick(fits, m[i], n[i]) for i in range(3)], gap


def hold(shape, now):
    k = Holds(f'_tawami_hold_{shape}_{"now" if now else "first"}', f"""
_tawami_skin_some for fours of holds at a {'ball or a capsule' if shape == 'round' else shape}: {'where they are now. lows: the lowest place for each of the list. Whether it presses is in `near`.' if now else 'where they were. The ones that press go to `out`.'}""", shape)
    *parts, sort = k.fields(64)
    *n, gap = k.fields(96)
    *knows, near = k.fields(128)
    *force, spare = k.fields(160)
    p = [k.rows(40 + 8 * i) for i in range(3)]
    k.raw(f'mov rcx, {k.word("was")}')
    q = [k.rows(40 + 8 * i, 'rcx') for i in range(3)]
    keep = [x[3] for x in q]
    if now:
        low, way = k.lows()
        there = k.same_word(low[3], k.unit) & k.same_place(parts, low)
        n2, gap2 = k.follow(p, keep, parts, n)
        n = [k.pick(there, way[i], n2[i]) for i in range(3)]
        gap = k.pick(there, way[3], gap2)
        parts = [k.pick(there, low[i], parts[i]) for i in range(3)]
    else: n, gap = k.follow(q, keep, parts, n)
    # _tawami_stop_patch, with _tawami_meet in it
    light = parts[0] * parts[0] * p[0][3] + parts[1] * parts[1] * p[1][3] + parts[2] * parts[2] * p[2][3]
    some = light > k.zero
    between = lambda r: [parts[0] * r[0][i] + parts[1] * r[1][i] + parts[2] * r[2][i] for i in range(3)]
    x, y = between(p), between(q)
    move = [x[i] - y[i] for i in range(3)]
    if now:
        stay = gap
        for i in range(3): gap = gap - move[i] * n[i]
        least = k.negative(k.more(gap, k.zero))
        deep = gap < k.hair
        more = k.less(k.hair, k.negative(gap))
        least = k.pick(deep, more, least)
        gap = k.pick(some, k.pick(deep, gap + more, gap), stay)
    else: least = k.negative(k.more(gap, k.zero))
    stiff = k.hh / light
    into, held = k.dot(move, n), k.dot(force, n)
    push = held + stiff * (least - into)
    side = [force[i] - held * n[i] - stiff * (move[i] - into * n[i]) for i in range(3)]
    most = k.rub * push
    pull = k.dot(side, side)
    less = pull > most * most
    share = most / k.sqrt(pull)
    new = [(k.pick(less, s * share, s) + push * n[i]) & (push > k.zero) for i, s in enumerate(side)]
    moved = [new[i] - force[i] for i in range(3)]
    for j in (2, 1, 0):
        f = k.per * parts[j] * p[j][3]
        k.put_rows(40 + 8 * j, [k.pick(some, p[j][i] + f * moved[i], p[j][i]) for i in range(3)] + [p[j][3]])
    force = [k.pick(some, new[i], force[i]) for i in range(3)]
    presses = k.any3(force)
    if now: k.put_fields(64, parts + [sort])
    k.put_fields(96, n + [gap])
    k.put_fields(128, knows + [presses & k.unit])
    k.put_fields(160, force + [spare])
    if not now:
        k.node('vmovmskpd eax, {1}', [k.without(presses, k.node('vpsllq {0}, {1}, 63', [k.load('[rsi]')], True))])
        k.raw('test eax, eax')
        k.raw('jz 8f')
        k.raw(f'mov r8, {k.word("out")}')
        k.raw('6:')
        k.raw('bsf ecx, eax')
        k.raw('mov r9, [rsi+rcx*8]')
        k.raw('mov [r8], r9')
        k.raw('add r8, 8')
        k.raw('lea ecx, [rax-1]')
        k.raw('and eax, ecx')
        k.raw('jnz 6b')
        k.raw(f'mov {k.word("out")}, r8')
    return k.finish()


def hold_again(shape):
    k = Holds(f'_tawami_hold_{shape}_again', f"""
_tawami_skin_remember_some for fours of holds at a {'ball or a capsule' if shape == 'round' else shape}. lows: the lowest place for each of the list. Whether it is
there now is in `near`.""", shape)
    *parts, sort = k.fields(64)
    *n, gap = k.fields(96)
    *knows, near = k.fields(128)
    *force, spare = k.fields(160)
    p = [k.rows(40 + 8 * i) for i in range(3)]
    k.raw(f'mov rcx, {k.word("was")}')
    keep = [k.rows(40 + 8 * i, 'rcx')[3] for i in range(3)]
    low, way = k.lows()
    there = k.same_word(low[3], k.unit)
    near = there & k.same_place(parts, low)
    n2, gap = k.follow(p, keep, parts, n)
    high = k.without(there, near) & (gap > way[3] + k.level)
    near = near | high
    n = [k.pick(near, way[i], n2[i]) for i in range(3)]
    gap = k.pick(near, way[3], gap)
    parts = [k.pick(near, low[i], parts[i]) for i in range(3)]
    k.raw(f'mov rcx, {k.word("speeds")}')
    v = [k.rows(40 + 8 * i, 'rcx') for i in range(3)]
    for j in (2, 1, 0):
        f = k.small * parts[j] * p[j][3]
        k.put_rows(40 + 8 * j, [v[j][i] + f * knows[i] for i in range(3)] + [v[j][3]], 'rcx')
    k.put_fields(64, parts + [sort])
    k.put_fields(96, n + [gap])
    k.put_fields(128, knows + [near & k.unit])
    k.put_fields(160, knows + [spare])
    return k.finish()


def broken():
    k = Closes.__new__(Closes)
    names = ('zero', 'half', 'unit', 'part', 'little', 'most')
    Kernel.__init__(k, '_tawami_broken_fours', ('rsi', 'rdi', 'rdx'), names, ('to', 'closes'))
    k.names, k.back = ('from', 'places', 'desk'), False
    k.about = """
_tawami_broken_some for four pairs at a time, whose numbers are in a list from `from` to `to`: it stops at the first
four of which one breaks the rule that nothing passes. desk: 0, 0.5, the word 1, 0.01, how much counts, and how much
nearer to each other two points can have come, four times each."""
    for n in names: setattr(k, n, k.number(n))
    k.raw(f'cmp rsi, {k.word("to")}')
    k.raw('jae 9f')
    for i, r in enumerate(RECORDS):
        k.raw(f'mov {r}, [rsi+{8 * i}]')
        k.raw(f'shl {r}, 8')
        k.raw(f'add {r}, {k.word("closes")}')
    kind = k.fields(0)[0]
    thick = k.fields(64)[1]
    *n, dist = k.fields(120)
    # _tawami_apart_at_least
    least = k.pick(dist > thick, k.half * thick, k.half * dist)
    low = k.part * thick
    least = k.pick(least < low, k.pick(dist < low, dist, low), least)
    asked = k.without(dist > k.zero, dist - k.most >= least)
    k.node('vmovmskpd eax, {1}', [asked])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    points = [k.rows(24 + 8 * i) for i in range(4)]
    far = [k.dot(q, n) for q in points]
    def near(i, j): return (least - (far[i] - far[j]) > k.little) & (points[i][3] + points[j][3] > k.zero)
    threads = k.same_word(kind, k.unit)
    any = near(0, 2) | near(0, 3) | k.without(near(0, 1), threads) | (threads & (near(1, 2) | near(1, 3)))
    k.node('vmovmskpd eax, {1}', [any & asked])
    k.raw('test eax, eax')
    k.raw('jnz 9f')
    return k.finish()


def by_hand(name, about, names, text, size):
    """A kernel that is written down as it is, with its registers."""
    k = Kernel(name, ('rsi', 'rdi', 'rcx', 'rdx')[:len(names) - 1] + ('rdx',))
    k.names, k.about, k.free = names, about, size
    for l in text.strip().splitlines(): k.raw(l.split('#')[0].strip())
    return k


CORNER = """
        vsubpd {0}, {0}, [rdx+64]          # a corner as a word: three whole numbers of 20 bits
        vmulpd {0}, {0}, [rdx+96]
        vmaxpd {0}, {0}, [rdx+128]
        vminpd {0}, {0}, [rdx+160]
        vcvttpd2dq x{0}, {0}
        vpmovzxdq {0}, x{0}
        vpsllvq {0}, {0}, [rdx+192]
        vextracti128 x{1}, {0}, 1
        vpor x{0}, x{0}, x{1}
        vpshufd x{1}, x{0}, 0x4E
        vpor x{0}, x{0}, x{1}"""


def corner(a, b): return CORNER.format(f'ymm{a}', f'ymm{b}').replace('xymm', 'xmm')


def ask():
    return by_hand('_tawami_ask_fours', """
_tawami_ask for whoever is between the points whose rows are at `one` and `two`: goes through the tiles whose numbers are in
the list from `from` to `to`, and notes at `out` which patches in them have boxes that meet its box, and a number above
`after`. desk: how far the box reaches around it, with no end in the fourth place, and that the other way round; where the words
begin, how fine they are, 0 and the most that they can be, by how much each of the three is moved, and the guards; then `after`,
`to`, where the lists of the tiles have what to go through, the words of the boxes, their bytes, `out`, `one` and `two`.""",
                   ('from', 'tiles', 'desk'), """
        mov rax, [rdx+304]                 # its box
        mov rcx, [rdx+312]
        vmovupd ymm6, [rax]
        vmovupd ymm7, [rcx]
        vmaxpd ymm0, ymm7, ymm6
        vminpd ymm1, ymm7, ymm6
        vaddpd ymm0, ymm0, [rdx]
        vaddpd ymm1, ymm1, [rdx+32]
        vmovapd ymm2, ymm0
        vmovapd ymm3, ymm1""" + corner(2, 6) + corner(3, 6) + """
        vpbroadcastq ymm2, xmm2
        vpbroadcastq ymm3, xmm3
        vmovupd ymm4, [rdx+224]            # the guards
        vpor ymm2, ymm2, ymm4
        vpbroadcastq ymm5, [rdx+256]       # after
        mov r9, [rdx+296]                  # out
        1:
        cmp rsi, [rdx+264]
        jae 9f
        imul rax, [rsi], 352
        add rax, rdi
        add rsi, 8
        vmovupd ymm6, [rax+128]            # do the boxes meet?
        vcmppd ymm6, ymm6, ymm0, 0x1E
        vmovupd ymm7, [rax+152]
        vcmppd ymm7, ymm7, ymm1, 0x11
        vorpd ymm6, ymm6, ymm7
        vtestpd ymm6, ymm6
        jnz 1b
        add rax, [rdx+272]
        mov r10, [rax]                     # where its list begins, and how many are in it
        mov rcx, [rax+8]
        shl r10, 3
        add r10, [rdx+280]
        mov r11, [rdx+288]
        2:
        sub rcx, 4
        jl 5f
        mov eax, 15
        3:
        vmovdqu ymm6, [r10]
        vpsubq ymm6, ymm6, ymm3            # a guard goes when the number below it is less than what is taken away
        vpsubq ymm7, ymm2, [r10+r11]
        vpand ymm6, ymm6, ymm7
        vpand ymm6, ymm6, ymm4
        vpcmpeqq ymm6, ymm6, ymm4
        vmovdqu ymm7, [r10+r11*2]
        vpcmpgtq ymm7, ymm7, ymm5
        vpand ymm6, ymm6, ymm7
        vmovmskpd r8d, ymm6
        and eax, r8d
        jz 4f
        6:
        bsf r8d, eax
        lea r8, [r10+r8*8]
        mov r8, [r8+r11*2]
        mov [r9], r8
        add r9, 8
        lea r8d, [rax-1]
        and eax, r8d
        jnz 6b
        4:
        add r10, 32
        jmp 2b
        5:
        add rcx, 4                         # the last ones, less than four
        jle 1b
        mov eax, 1
        shl eax, cl
        dec eax
        xor ecx, ecx
        jmp 3b
        9:
        mov [rdx+296], r9""", 320)


def short():
    return by_hand('_tawami_short_fours', """
_tawami_short_some for the patches whose numbers are in the list from `from` to `to`: their boxes as words. desk: as for
_tawami_ask_fours from its third number on, then `to`, the patches, how far the words are from the list, and their bytes.""",
                   ('from', 'places', 'desk'), """
        1:
        cmp rsi, [rdx+264]
        jae 9f
        imul rax, [rsi], 24
        add rax, [rdx+272]
        mov r8, [rax]
        mov r9, [rax+8]
        mov r10, [rax+16]
        shl r8, 5
        shl r9, 5
        shl r10, 5
        cmovs r10, r9                      # a thread has two points
        vmovupd ymm0, [rdi+r8]
        vmovupd ymm1, [rdi+r9]
        vmovupd ymm2, [rdi+r10]
        vmaxpd ymm3, ymm1, ymm2
        vmaxpd ymm3, ymm0, ymm3
        vminpd ymm4, ymm1, ymm2
        vminpd ymm4, ymm0, ymm4""" + corner(3, 5) + corner(4, 5) + """
        vpor xmm3, xmm3, [rdx+224]
        mov rax, [rdx+280]
        mov rcx, [rdx+288]
        lea r8, [rsi+rax]
        vmovq [r8], xmm3
        vmovq [r8+rcx], xmm4
        mov r9, [rsi]
        mov [r8+rcx*2], r9
        add rsi, 8
        jmp 1b""", 320)


def spread():
    return by_hand('_tawami_spread_fours', """
Puts each f64 from `from` to `to` on a desk four times, one after the other.""", ('from', 'to', 'desk'), """
        1:
        cmp rsi, rdi
        jae 9f
        vbroadcastsd ymm0, [rsi]
        vmovupd [rdx], ymm0
        add rsi, 8
        add rdx, 32
        jmp 1b""", 0)


def copy():
    return by_hand('_tawami_copy_fours', """
Copies the words from `from` to `end`, a multiple of four of them, to `to`.""", ('from', 'to', 'end'), """
        1:
        lea rax, [rsi+128]
        cmp rax, rdx
        ja 2f
        vmovupd ymm0, [rsi]
        vmovupd ymm1, [rsi+32]
        vmovupd ymm2, [rsi+64]
        vmovupd ymm3, [rsi+96]
        vmovupd [rdi], ymm0
        vmovupd [rdi+32], ymm1
        vmovupd [rdi+64], ymm2
        vmovupd [rdi+96], ymm3
        mov rsi, rax
        add rdi, 128
        jmp 1b
        2:
        cmp rsi, rdx
        jae 9f
        vmovupd ymm0, [rsi]
        vmovupd [rdi], ymm0
        add rsi, 32
        add rdi, 32
        jmp 2b""", 0)


def tile_near():
    return by_hand('_tawami_tile_near_fours', """
Which of the boxes after one, itself among them, are within `wide` of it, in the order in which they begin: how many places
further they are go to `out`, and how far they are to `rooms`. from: where that one begins, in the first of six rows of numbers:
where each box begins and ends in that direction, and then in the two others. desk: `wide`, four times, the bytes of a row,
`out` and `rooms`.""", ('from', 'desk'), """
        mov rcx, [rdx+32]
        mov r9, [rdx+40]
        mov r10, [rdx+48]
        vmovupd ymm6, [rdx]
        lea r8, [rsi+rcx*2]
        vbroadcastsd ymm5, [rsi+rcx]       # where it ends
        vaddpd ymm0, ymm5, ymm6
        vbroadcastsd ymm1, [r8]
        vbroadcastsd ymm2, [r8+rcx]
        lea r8, [r8+rcx*2]
        vbroadcastsd ymm3, [r8]
        vbroadcastsd ymm4, [r8+rcx]
        xor r11d, r11d
        1:
        vmovupd ymm7, [rsi]                # those that begin beyond are all others, too
        vcmppd ymm15, ymm7, ymm0, 0x1A
        vmovmskpd eax, ymm15
        test eax, eax
        jz 9f
        lea r8, [rsi+rcx*2]
        vsubpd ymm8, ymm1, [r8+rcx]
        vmovupd ymm9, [r8]
        vsubpd ymm9, ymm9, ymm2
        vmaxpd ymm8, ymm8, ymm9
        lea r8, [r8+rcx*2]
        vsubpd ymm10, ymm3, [r8+rcx]
        vmovupd ymm11, [r8]
        vsubpd ymm11, ymm11, ymm4
        vmaxpd ymm10, ymm10, ymm11
        vmaxpd ymm8, ymm8, ymm10
        vcmppd ymm9, ymm8, ymm6, 0x12
        vandpd ymm9, ymm9, ymm15
        vmovmskpd eax, ymm9
        test eax, eax
        jz 4f
        vsubpd ymm7, ymm7, ymm5
        vmaxpd ymm8, ymm8, ymm7
        vmovupd [rdx+64], ymm8
        6:
        bsf r8d, eax
        mov rdi, [rdx+r8*8+64]
        mov [r10], rdi
        add r10, 8
        add r8, r11
        mov [r9], r8
        add r9, 8
        lea r8d, [rax-1]
        and eax, r8d
        jnz 6b
        4:
        add rsi, 32
        add r11, 4
        jmp 1b
        9:
        mov [rdx+40], r9""", 96)


def scan():
    return by_hand('_tawami_scan_fours', """
Which of the slacks from `from` to `to` are not above `most`: their numbers go to `out`, the first one being that of the
one at `from`. desk: most, four times, `to`, `out`, and that number.""",
                   ('from', 'desk'), """
        vmovupd ymm0, [rdx]
        mov r9, [rdx+40]
        mov r10, [rdx+48]
        1:
        lea rax, [rsi+32]
        cmp rax, [rdx+32]
        ja 5f
        vmovupd ymm1, [rsi]
        vcmppd ymm1, ymm1, ymm0, 0x1A      # not greater
        vmovmskpd eax, ymm1
        test eax, eax
        jz 4f
        6:
        bsf r8d, eax
        add r8, r10
        mov [r9], r8
        add r9, 8
        lea r8d, [rax-1]
        and eax, r8d
        jnz 6b
        4:
        add rsi, 32
        add r10, 4
        jmp 1b
        5:
        cmp rsi, [rdx+32]                  # the last ones, one by one
        jae 9f
        vmovsd xmm1, [rsi]
        vcmpsd xmm1, xmm1, xmm0, 0x1A
        vmovmskpd eax, xmm1
        and eax, 1
        jz 7f
        mov [r9], r10
        add r9, 8
        7:
        add rsi, 8
        inc r10
        jmp 5b
        9:
        mov [rdx+40], r9""", 64)


# ── solids ──

# Where the numbers of a cube are, as words of TawamiCube (src/solid.cyr).
CUBE = dict(x=9, yz=12, shear=20, dent=23, per=24, firm=28, knows=40, light=58, ease=66, axes=69, cross=78)
# And those of the form that it has taken on, as words of TawamiDent (src/dent.cyr).
DENT = dict(a=0, rest=9, back=21, limit=27, tough=29, most=30)
BUCKLES = (3, 6, 5, 7)
CUBE_NUMBERS = ('zero', 'one', 'sign', 'half', 'eighth', 'tenth', 'flat', 'three', 'fifth', 'hundredth', 'thin', 'much', 'learn')
DENT_NUMBERS = ('low', 'high', 'thrice', 'two', 'most_form', 'four_thirds', 'two_thirds')


class Cubes(Rules):
    """A loop over fours of cubes in a list, as src/rubber.cyr does them one by one, operation by operation."""
    def __init__(self, name, about, dented=False):
        Kernel.__init__(self, name, ('rsi', 'rdi', 'rdx'), CUBE_NUMBERS + DENT_NUMBERS, ('to', 'cubes', 'speeds'))
        self.names, self.about, self.back = ('from', 'places', 'desk'), about, False
        self.dented = dented
        for n in CUBE_NUMBERS + DENT_NUMBERS: setattr(self, n, self.number(n))
        self.raw(f'cmp rsi, {self.word("to")}')
        self.raw('jae 9f')
        for i, r in enumerate(RECORDS):
            self.raw(f'mov {r}, [rsi+{8 * i}]')
            if i: self.raw(f'and {r}, -2')
            self.raw(f'add {r}, {self.word("cubes")}')

    def of(self, name, many, start=0):
        """`many` f64s of the record from `name` on."""
        out = []
        for at in range(start, many, 4): out += self.fields(8 * (CUBE[name] + at), want=min(4, many - at))
        return out

    def own(self, name, many):
        """`many` f64s of the forms that these cubes have, from `name` on."""
        out = []
        for at in range(0, many, 4):
            rows = []
            for r in RECORDS:
                self.raw(f'mov rax, [{r}+{8 * CUBE["dent"]}]')
                rows.append(self.load(f'[rax+{8 * (DENT[name] + at)}]'))
            out += self.turn(*rows, want=min(4, many - at))
        return out

    # _tawami_to_patterns and _tawami_from_patterns
    def to_patterns(self, x):
        x = list(x)
        for k in (1, 2, 4):
            for i in range(8):
                if i & k: continue
                a, b = x[i], x[i + k]
                x[i], x[i + k] = b + a, b - a
        return x

    def from_patterns(self, x):
        x = list(x)
        for k in (1, 2, 4):
            for i in range(8):
                if i & k: continue
                a, b = x[i], x[i + k]
                x[i], x[i + k] = a - b, a + b
        return x

    def form(self):
        """_tawami_cube_form: F as nine, q as twelve; and the rows of the points."""
        k = self
        k.points = [k.rows(8 * i) for i in range(8)]
        k.mx, k.my, k.mz = k.of('x', 3)
        k.yz, k.zx, k.xy = k.of('yz', 3)
        k.per = k.of('per', 3)
        f, q = [None] * 9, [None] * 12
        for c in range(3):
            x = k.to_patterns([p[c] for p in k.points])
            f[c] = k.per[0] * (x[1] + k.my * x[3] + k.mz * x[5] + k.yz * x[7])
            f[3 + c] = k.per[1] * (x[2] + k.mx * x[3] + k.mz * x[6] + k.zx * x[7])
            f[6 + c] = k.per[2] * (x[4] + k.mx * x[5] + k.my * x[6] + k.xy * x[7])
            for m, b in enumerate(BUCKLES): q[3 * m + c] = k.eighth * x[b]
        if k.dented:                                   # against the form that they have
            k.a = k.own('a', 9)
            f = k.columns_by(f, k.a, False)
        return f, q

    def push(self, tf, tq, rows, base):
        """_tawami_cube_push, for points whose rows are in `rows`."""
        k = self
        if k.dented: tf = k.columns_by(tf, k.a, True)
        out = [list(r) for r in rows]
        for c in range(3):
            a, b, d = k.per[0] * tf[c], k.per[1] * tf[3 + c], k.per[2] * tf[6 + c]
            x = [k.load(k.zero.at), a, b, k.my * a + k.mx * b + k.eighth * tq[c], d, k.mz * a + k.mx * d + k.eighth * tq[6 + c],
                 k.mz * b + k.my * d + k.eighth * tq[3 + c], k.yz * a + k.zx * b + k.xy * d + k.eighth * tq[9 + c]]
            x = k.from_patterns(x)
            for i in range(8): out[i][c] = rows[i][c] - k.much * k.points[i][3] * x[i]
        for i in range(8): k.put_rows(8 * i, out[i], base)

    def cross(self, a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    def add_cross(self, a, b, s): return [x + y for x, y in zip(s, self.cross(a, b))]

    def slope(self, f):
        """_tawami_cube_slope: J, and its slope."""
        j = self.cross(f[3:6], f[6:9]) + self.cross(f[6:9], f[0:3]) + self.cross(f[0:3], f[3:6])
        return self.dot(f[0:3], j[0:3]), j

    def turned(self, f, j, volume):
        """_tawami_cube_turned, where a rotation is near. Else the four are left to the loop in Cyrius."""
        k = self
        r = [k.half * (f[i] + j[i] / volume) for i in range(9)]
        for turn in range(4):
            all, m = k.slope(r)
            r = [k.half * (r[i] + m[i] / all) for i in range(9)]
        size = k.zero
        for i in range(9): size = size + r[i] * r[i]
        k.unless_all((volume > k.flat) & (size < k.three), '9f')
        return r

    def columns(self, a, s):
        """_tawami_columns."""
        out = [None] * 9
        for c in range(3):
            out[c] = a[c] * s[0] + a[3 + c] * s[5] + a[6 + c] * s[4]
            out[3 + c] = a[c] * s[5] + a[3 + c] * s[1] + a[6 + c] * s[3]
            out[6 + c] = a[c] * s[4] + a[3 + c] * s[3] + a[6 + c] * s[2]
        return out

    def columns_by(self, a, b, back):
        """_tawami_columns_by."""
        at = (lambda n, i: b[3 * i + n]) if back else (lambda n, i: b[3 * n + i])
        return [a[c] * at(n, 0) + a[3 + c] * at(n, 1) + a[6 + c] * at(n, 2) for n in range(3) for c in range(3)]

    def together(self, x, r): return [x[0] * r[c] + x[1] * r[3 + c] + x[2] * r[6 + c] for c in range(3)]

    def turn_by(self, f, r, spin, tf):
        """_tawami_cube_turn_by, with _tawami_solve_three."""
        k = self
        m, sum = [k.zero] * 6, k.zero
        for n in range(3):
            a, b = f[3 * n:3 * n + 3], r[3 * n:3 * n + 3]
            sum = sum + k.dot(a, b)
            for c in range(3):
                x, y = (c + 1) % 3, (c + 2) % 3
                m[c] = m[c] - a[c] * b[c]
                m[3 + c] = m[3 + c] - k.half * (a[x] * b[y] + a[y] * b[x])
        for c in range(3): m[c] = m[c] + sum
        i = [m[1] * m[2] - m[3] * m[3], m[2] * m[0] - m[4] * m[4], m[0] * m[1] - m[5] * m[5],
             m[4] * m[5] - m[0] * m[3], m[5] * m[3] - m[1] * m[4], m[3] * m[4] - m[2] * m[5]]
        all = m[0] * i[0] + m[5] * i[5] + m[4] * i[4]
        size = m[0] + m[1] + m[2]
        fine = (size > k.hundredth) & (all > k.thin * size * size * size)
        z = [(i[0] * spin[0] + i[5] * spin[1] + i[4] * spin[2]) / all, (i[5] * spin[0] + i[1] * spin[1] + i[3] * spin[2]) / all,
             (i[4] * spin[0] + i[3] * spin[1] + i[2] * spin[2]) / all]
        out = []
        for n in range(3):
            x = k.cross(z, r[3 * n:3 * n + 3])
            out += [k.pick(fine, tf[3 * n + c] + x[c], tf[3 * n + c]) for c in range(3)]
        return out

    def give(self, b, scaled):
        """_tawami_cube_give."""
        k, e = self, [None] * 9
        for n in range(3):
            m = (n + 1) % 3
            x, y, z = b[4 * n], b[3 * n + m], b[3 * m + n]
            if scaled: x, y, z = x * k.ease[n], y * k.ease[n], z * k.ease[m]
            one, two = k.shear * k.ease[n], k.shear * k.ease[m]
            e[4 * n] = x / (k.one + k.two_of(one))
            e[3 * n + m] = (y + two * y - one * z) / (k.one + one + two)
            e[3 * m + n] = (z + one * z - two * y) / (k.one + one + two)
        return e

    def two_of(self, a): return a + a                  # as 2.0 * a, bit by bit


def cube_hold(learns, dented=False):
    k = Cubes(('_tawami_dent' if dented else '_tawami_cube') + '_hold_' + ('learn' if learns else 'fours'), f"""
_tawami_cube_hold_ones, four cubes at a time{', which learn as well' if learns else ', while nothing is learned'}{'; all of them have a form of their own' if dented else ''}. desk: 0, 1, -0, 1/2, 1/8, 0.1, 0.05, 3.001, 0.05 once more, 0.01,
0.005, h² and how much is learned, and seven for forms (src/dent.cyr), four times each; `to`, the first cube, and the row of speeds.""", dented)
    f, q = k.form()
    shear, grow, shrink = k.of('shear', 3)
    k.shear = shear
    k.ease = k.of('ease', 3)
    axes = k.of('axes', 9)
    knows = k.of('knows', 18)
    # _tawami_cube_obey
    a = k.columns_by(f, axes, False)
    knew = k.columns_by(k.columns(f, knows), axes, False)
    volume, j = k.slope(a)
    r = k.turned(a, j, volume)
    b, u = [None] * 9, [None] * 9
    for n in range(3):
        out = [k.ease[n] * (knew[3 * n + c] - shear * a[3 * n + c]) for c in range(3)]
        for m in range(3):
            b[3 * n + m] = k.dot(r[3 * m:3 * m + 3], out)
            u[3 * n + m] = k.dot(r[3 * m:3 * m + 3], j[3 * n:3 * n + 3])
    free, by = k.give(b, False), k.give(u, True)
    grows = stays = k.zero
    for i in range(9): grows, stays = grows + u[i] * free[i], stays + u[i] * by[i]
    # _tawami_cube_press
    x = k.more(volume, k.tenth)
    swell = grow + shrink / (x * x)
    press = grow * x - shrink / x + swell * (volume - x)
    swell = k.more(swell - shear, k.zero)
    press = (press + swell * grows) / (k.one + swell * stays)
    free = [free[i] - press * by[i] for i in range(9)]
    t, far = [None] * 9, k.zero
    for n in range(3):
        for c in range(3):
            more = (free[3 * n] + free[n]) * r[c] + (free[3 * n + 1] + free[3 + n]) * r[3 + c]
            more = more + (free[3 * n + 2] + free[6 + n]) * r[6 + c]
            x = shear * (a[3 * n + c] + more) + press * j[3 * n + c] - knew[3 * n + c]
            way = k.ease[n] * x
            t[3 * n + c] = x
            far = far + way * way
    less = k.sqrt(k.fifth / far)
    t = [k.pick(far > k.fifth, less * x, x) for x in t]
    turned = k.columns_by(r, axes, True)
    tf = k.columns_by(t, axes, True)
    new = list(knows)
    if learns:                                         # _tawami_cube_learn
        volume, j = k.slope(f)
        spin = [k.zero] * 3
        for n in range(3): spin = k.add_cross(tf[3 * n:3 * n + 3], f[3 * n:3 * n + 3], spin)
        t = k.turn_by(f, turned, spin, tf)
        at = lambda v, n: v[3 * n:3 * n + 3]
        for n in range(3):
            x, y = (n + 1) % 3, (n + 2) % 3
            new[n] = k.pick(volume > k.flat, knows[n] + k.learn * k.dot(at(j, n), at(t, n)) / volume, knows[n])
            both = k.dot(at(j, x), at(t, y)) + k.dot(at(j, y), at(t, x))
            new[3 + n] = k.pick(volume > k.flat, knows[3 + n] + k.learn * k.half * both / volume, knows[3 + n])
    # the ways to buckle
    firm, light, cross = k.of('firm', 12), k.of('light', 8), k.of('cross', 12)
    rest = k.own('rest', 12) if dented else None
    spin, tq = [k.zero] * 3, []
    for m in range(4):
        x = []
        for c in range(3):
            far = q[3 * m + c]
            for i in range(3): far = far - cross[3 * m + i] * tf[3 * i + c]
            for n in range(m): far = far - light[BUCKLES[m] ^ BUCKLES[n]] * tq[3 * n + c]
            x.append(far)
        t = []
        for i in range(3):
            at = 3 * m + i
            t.append((firm[at] * k.dot(x, turned[3 * i:3 * i + 3]) - knows[6 + at]) / (k.one + firm[at] * light[0]))
            if dented: t[i] = t[i] - firm[at] * rest[at] / (k.one + firm[at] * light[0])
            if learns: new[6 + at] = knows[6 + at] + k.learn * t[i]
        tq += k.together(t, turned)
        spin = k.add_cross(tq[3 * m:3 * m + 3], q[3 * m:3 * m + 3], spin)
    for n in range(3): spin = k.add_cross(tf[3 * n:3 * n + 3], f[3 * n:3 * n + 3], spin)
    tf = k.turn_by(f, turned, spin, tf)
    k.push(tf, tq, k.points, 'rdi')
    if learns:
        for at in range(0, 16, 4): k.put_fields(8 * (CUBE['knows'] + at), new[at:at + 4])
        k.put_fields(8 * (CUBE['knows'] + 16), new[16:18] + light[:2])
    return k.finish()


# Where a rider has what (src/ride.cyr), in bytes.
RIDER = {'point': 0, 'ids': 32, 'parts': 96, 'size': 160}


def carry():
    k = Rows('_tawami_carry_fours', """
_tawami_carry for riders, which come one after the other from `from` on. desk: 0; then `to`, and the row that they are carried in.""",
             ('zero',), ('row',), step=4 * RIDER['size'])
    def row_at(i, field):
        k.raw(f'mov rax, [rsi+{RIDER["size"] * i + field}]')
        k.raw('shl rax, 5')
        return f'[{k.at["row"]}+rax]'
    sums = [k.zero] * 4
    for j in range(8):                         # what a rider doesn't have, has a part of 0
        for i in range(4):
            p = k.load(row_at(i, RIDER['ids'] + 8 * j))
            sums[i] = sums[i] + k.broadcast(f'[rsi+{RIDER["size"] * i + RIDER["parts"] + 8 * j}]') * p
    for i in range(4):
        at = row_at(i, RIDER['point'])
        k.store(at, k.with_last(sums[i], k.load(at)))
    return k.finish()


def ride_turn():
    k = Loop('_tawami_ride_turn_fours', """
_tawami_ride_turn_ones, one contact after the other, each with x, y and z side by side. desk: 0, -0, one over h², 1, and how far one
has moved at most; then `to`.""", ('from', 'places', 'was', 'desk'), ('zero', 'sign', 'hh', 'one', 'moved'), (), 32)
    lane = lambda v, how: k.node(f'vpermpd {{0}}, {{1}}, {how}', [v], True)
    def sum3(m): return lane(m + lane(m, 85) + lane(m, 170), 0)
    k.raw('mov r8, [rsi]')
    k.raw('mov r9, [rsi+8]')
    k.raw('mov r10, [rsi+16]')
    k.raw('mov r11, [r8]')
    k.raw('shl r11, 5')
    w = k.broadcast('[rdi+r11+24]')
    k.node('vmovmskpd eax, {1}', [w > k.zero])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    def carrier(j):
        k.raw(f'mov rax, [r8+{RIDER["ids"] + 8 * j}]')
        k.raw('shl rax, 5')
        return '[rdi+rax]'
    part = lambda j: k.broadcast(f'[r8+{RIDER["parts"] + 8 * j}]')
    p = k.zero
    for j in range(8):
        row = k.load(carrier(j))
        p = p + part(j) * row
    q, n = k.load('[rcx+r11]'), k.load('[r10]')
    old = k.load('[r9+24]')
    f = k.with_last(old, k.zero)
    gap = lane(n, 255) - lane(q, 255)
    least = k.negative(k.more(gap, k.zero))
    d = p - q
    into, held = sum3(d * n), sum3(f * n)
    stiff = k.hh / w
    push = held + stiff * (least - into)
    presses = push > k.zero
    k.node('vmovmskpd eax, {1}', [presses | k.differs(f, k.zero)])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    side = f - held * n - stiff * (d - into * n)
    most = k.broadcast('[rsi+24]') * push
    pull = sum3(side * side)
    side = side * k.pick(pull > most * most, most / k.sqrt(pull), k.one)
    new = (side + push * n) & presses
    way = (new - f) / stiff
    k.store_three('r9', 24, new)
    k.store(k.moved.at, k.more(k.load(k.moved.at), sum3(k.without(way, k.sign))))
    much = k.one / w
    for j in range(8):
        at = carrier(j)
        row = k.load(at)
        k.store(at, k.with_last(row + much * part(j) * lane(row, 255) * way, row))
    return k.finish()


def cube_remember(dented=False):
    k = Cubes(('_tawami_dent' if dented else '_tawami_cube') + '_remember_fours', f"""
_tawami_cube_remember_ones, four cubes at a time{'; all of them have a form of their own' if dented else ''}. desk: as that of _tawami_cube_hold_fours, but with h in place of h².""", dented)
    f, q = k.form()
    knows = k.of('knows', 18)
    volume, j = k.slope(f)
    r = k.turned(f, j, volume)
    tf = k.columns(f, knows)
    tq = []
    for m in range(4): tq += k.together(knows[6 + 3 * m:9 + 3 * m], r)
    spin = [k.zero] * 3
    for m in range(4): spin = k.add_cross(tq[3 * m:3 * m + 3], q[3 * m:3 * m + 3], spin)
    tf = k.turn_by(f, r, spin, tf)
    k.raw(f'mov rcx, {k.word("speeds")}')
    k.push(tf, tq, [k.rows(8 * i, 'rcx') for i in range(8)], 'rcx')
    return k.finish()


def dent_calm():
    k = Cubes('_tawami_dent_calm_fours', """
Goes past fours of cubes with a form of their own as long as none of these has to give way: up to the first four that
_tawami_dents_flow_ones has to look at. desk: as that of _tawami_cube_hold_fours.""", True)
    f, q = k.form()
    shear, grow, shrink = k.of('shear', 3)
    firm = k.of('firm', 12)
    back, (limit,), (tough,), most, rest = k.own('back', 6), k.own('limit', 1), k.own('tough', 1), k.own('most', 12), k.own('rest', 12)
    volume, j = k.slope(f)
    r = k.turned(f, j, volume)
    # _tawami_dent_pull, with _tawami_cube_press
    well = (volume > k.low) & (volume < k.high)
    x = k.more(volume, k.tenth)
    swell = grow + shrink / (x * x)
    press = grow * x - shrink / x + swell * (volume - x)
    much = shear / volume
    s = [much * k.dot(f[3 * a:3 * a + 3], f[3 * a:3 * a + 3]) + press for a in range(3)]
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s.append(much * k.dot(f[3 * b:3 * b + 3], f[3 * c:3 * c + 3]))
    # _tawami_dent_over, and _tawami_dent_near
    mean = (s[0] + s[1] + s[2]) / k.thrice
    size = k.zero
    for a in range(3):
        x, y = s[a] - mean - back[a], s[3 + a] - back[3 + a]
        size = size + x * x + k.two * y * y
    # _tawami_dent_far
    volume, j = k.slope(k.a)
    one = two = k.zero
    for i in range(9): one, two = one + k.a[i] * k.a[i], two + j[i] * j[i]
    flows = well & (size > limit * limit) & (one <= k.most_form) & (two <= k.most_form)
    near = k.sqrt(size) / limit
    near = k.pick(near > k.one, k.one, near) & well
    # _tawami_dent_room
    x = k.two * (k.one - near)
    room = k.pick(x > k.one, k.one - k.four_thirds * near, k.more(x - k.two_thirds * x * x, k.hundredth))
    # _tawami_dent_buckles
    for i in range(12):
        far = firm[i] * (k.dot(q[i // 3 * 3:i // 3 * 3 + 3], r[i % 3 * 3:i % 3 * 3 + 3]) - rest[i]) - tough * firm[i] * rest[i]
        flows = flows | (k.without(far, k.sign) - room * most[i] > k.zero)
    k.unless_none(flows, '9f')
    return k.finish()


# ── sand (src/grain.cyr) ──

def grains_rub():
    names = ('hh', 'zero', 'one', 'sunk', 'neck')
    k = Kernel('_tawami_grains_rub_fours', ('rsi', 'rdi', 'rcx', 'rdx'), names, ('to', 'deep'))
    k.names = ('from', 'places', 'were', 'desk')
    k.about = """
_tawami_grain_rub_one for four contacts at a time, which lie together from `from` to `to`. desk: h², 0, 1, below which
part of how far apart two are when they touch they are too deep in each other, and below which those that stick don't let go. The fours with such a pair are listed
from where `deep` says, which then says where that ended."""
    hh, zero, one, sunk, neck = [k.number(n) for n in names]
    k.raw(f'cmp rsi, {k.word("to")}')
    k.raw('jae 9f')
    def rows(base, at, want):
        out = []
        for i in range(4):
            k.raw(f'mov rax, [rsi+{at + 8 * i}]')
            out.append(k.load(f'[{base}+rax]'))
        return k.turn(*out, want=want)
    def put(at, v):
        for i, row in enumerate(k.turn(*v)):
            k.raw(f'mov rax, [rsi+{at + 8 * i}]')
            k.store(f'[rdi+rax]', row)
    field = lambda i: Value(k, f'[rsi+{32 * i}]')
    a, b = rows('rcx', 0, 3), rows('rcx', 32, 3)
    n = [a[i] - b[i] for i in range(3)]
    far = k.sqrt(k.dot(n, n))
    each = one / far
    n = [x * each for x in n]
    p, q = rows('rdi', 0, 4), rows('rdi', 32, 4)
    way = [(p[i] - a[i]) - (q[i] - b[i]) for i in range(3)]
    light = p[3] + q[3]
    near, rub = field(2), field(3)
    gap = far - near
    stiff = one / (hh * light)
    f = [k.load(f'[rsi+{128 + 32 * i}]') for i in range(3)]
    into, held = k.dot(way, n), k.dot(f, n)
    # those that stick and have touched
    stick = field(7)
    bound = (stick > zero) & (gap < neck * near)
    bound = bound & ((gap <= zero) | k.differs(f[0], zero) | k.differs(f[1], zero) | k.differs(f[2], zero))
    pull = stick & bound
    push = held - stiff * (into + k.without(k.more(gap, zero), bound))
    side = [(f[i] - held * n[i]) - stiff * (way[i] - into * n[i]) for i in range(3)]
    most = rub * (push + pull)
    long = k.dot(side, side)
    part = k.pick(long > most * most, most / k.sqrt(long), one)
    fine = (light > zero) & (far > zero)
    does = push > zero - pull
    g = [k.pick(fine, (side[i] * part + push * n[i]) & does, f[i]) for i in range(3)]
    for i in range(3): k.store(f'[rsi+{128 + 32 * i}]', g[i])
    d = [hh * (g[i] - f[i]) for i in range(3)]
    put(0, [p[i] + p[3] * d[i] for i in range(3)] + [p[3]])
    put(32, [q[i] - q[3] * d[i] for i in range(3)] + [q[3]])
    k.node('vmovmskpd eax, {1}', [(gap < sunk * near) & fine])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    k.raw(f'mov rax, {k.word("deep")}')
    k.raw('mov [rax], rsi')
    k.raw('add rax, 8')
    k.raw(f'mov {k.word("deep")}, rax')
    k.raw('8:')
    k.raw('add rsi, 256')
    k.raw('jmp 1b')
    return k


def grains_meet():
    names = ('zero', 'tiny', 'early', 'time', 'slack')
    k = Kernel('_tawami_grains_meet_fours', ('rsi', 'rdi', 'rcx', 'rdx'), names, ('to', 'found'))
    k.names = ('from', 'ways', 'one', 'desk')
    k.about = """
_tawami_grain_meets for four grains at a time, whose places are the rows from `from` to `to`; their speeds are `ways`
bytes further on. one: the row of the other's place. Of those it may meet it notes where their rows are, one after the
other from where `found` says on the desk, which then says where that ended. desk: 0, a speed too small to matter,
squared, from when, until when, and the slack."""
    zero, tiny, early, time, slack = [k.number(n) for n in names]
    k.raw(f'cmp rsi, {k.word("to")}')
    k.raw('jae 9f')
    q = k.turn(*[k.load(f'[rsi+{32 * i}]') for i in range(4)])
    p = [k.broadcast(f'[rcx+{8 * i}]') for i in range(4)]
    d = [q[i] - p[i] for i in range(3)]
    u = k.turn(*[k.load(f'[rsi+rdi+{32 * i}]') for i in range(4)], want=3)
    v = [k.broadcast(f'[rcx+rdi+{8 * i}]') for i in range(3)]
    c = [u[i] - v[i] for i in range(3)]
    when = k.less(k.more((zero - k.dot(d, c)) / (k.dot(c, c) + tiny), early), time)
    d = [d[i] + when * c[i] for i in range(3)]
    far = p[3] + q[3] + slack
    k.node('vmovmskpd eax, {1}', [k.dot(d, d) < far * far])
    k.raw('test eax, eax')
    k.raw('jz 8f')
    k.raw(f'mov r8, {k.word("found")}')
    k.raw('7:')
    k.raw('bsf r9d, eax')
    k.raw('lea r10d, [rax-1]')
    k.raw('shl r9, 5')
    k.raw('add r9, rsi')
    k.raw(f'cmp r9, {k.word("to")}')
    k.raw('jae 6f')
    k.raw('mov [r8], r9')
    k.raw('add r8, 8')
    k.raw('and eax, r10d')
    k.raw('jnz 7b')
    k.raw('6:')
    k.raw(f'mov {k.word("found")}, r8')
    k.raw('8:')
    k.raw('sub rsi, -128')
    k.raw('jmp 1b')
    return k


def grains_lean(after):
    name = '_tawami_grains_learn_fours' if after else '_tawami_grains_lean_fours'
    k = Rows(name, f"""
_tawami_grains_lean {'after' if after else 'before'} the contacts for the rows of four grains at a time from `from` on; it stops
before less than four.""", (), ('pushes',))
    for i in range(4):
        p, q = k.row(i), k.row(i, 'pushes')
        if after: k.store(k.place(i, 'pushes'), p - q)
        else:
            k.store(k.place(i), p + q)
            k.store(k.place(i, 'pushes'), p)
    return k.finish()


def grains_stray():
    k = Rows('_tawami_grains_stray_fours', """
_tawami_grains_stray for the rows of four grains at a time from `from` on: it stops before four of which one has
strayed, or before less than four. desk: h, how far gravity brings one in a small step, how long ago the search will be
at its end, and how far is too far, squared.""", ('h', 'fall', 'time', 'most'), ('speeds', 'bases', 'paces'))
    d = k.turn(*[k.row(i) + k.h * k.row(i, 'speeds') + k.fall - (k.row(i, 'bases') + k.time * k.row(i, 'paces'))
                 for i in range(4)], want=3)
    k.unless_all(k.dot(d, d) <= k.most, '9f')
    return k.finish()


# ── strands (src/strand.cyr) ──

KNOT = {n: 32 * i for i, n in enumerate(('w', 'x', 'y', 'z', 'length', 'full', 'soft', 'pull', 'spun', 'rest_x', 'rest_y', 'rest_z',
                                         'bend', 'twist', 'bears', 'leap', 'late_x', 'late_y', 'late_z', 'heavy', 'broad'))}
COMB = {n: 32 * i for i, n in enumerate(('x', 'y', 'z', 'light', 'vx', 'vy', 'vz', 'w', 'i', 'j', 'k', 'ax', 'ay', 'az', 'near',
                                         'spun', 'one', 'way', 'off', 'fx', 'fy', 'fz'))}
KNOTS, COMBS = 32 * len(KNOT), 32 * len(COMB)


class Strands(Kernel):
    """Four strands at a time, from knot to knot. All these kernels have one desk: its first numbers are the same for all
    strands that take as many steps of their own, and then come those of a tress."""
    NUMBERS = ('zero', 'one', 'two', 'half', 'minus', 'four', 'quarter', 'tiny', 'sign', 'short', 'long',
               'world', 'keep', 'gx', 'gy', 'gz', 'h', 'hh', 'back', 'backs', 'others', 'share', 'part', 'bx', 'by', 'bz',
               'firm', 'quick', 'faint', 'whole', 'knows', 'gone') + tuple(f'm{i}' for i in range(9)) + ('qw', 'qx', 'qy', 'qz',
               'ux', 'uy', 'uz', 'round', 'skin')
    WORDS = ('a', 'b', 'c', 'd', 'speeds', 'off', 'own', 'pushes')

    def __init__(self, name, about, rows=False):
        super().__init__(name, ('rsi', 'rdi', 'rcx', 'rdx'), self.NUMBERS, self.WORDS)
        self.names, self.about = ('from', 'comb', 'to', 'desk'), about
        for n in self.NUMBERS: setattr(self, n, self.number(n))
        self.rows = rows
        if rows:
            for r, n in zip(RECORDS, 'abcd'): self.raw(f'mov {r}, {self.word(n)}')
            self.raw(f'mov rax, {self.word("speeds")}')

    def knot(self, name, on=0): return Value(self, f'[rsi{KNOT[name] + on * KNOTS:+d}]')
    def comb(self, name, on=0): return Value(self, f'[rdi{COMB[name] + on * COMBS:+d}]')
    def lay(self, name, v, on=0): self.store(self.comb(name, on).at, v)
    def tie(self, name, v, on=0): self.store(self.knot(name, on).at, v)

    def on(self, back=False):
        """On to the next knot, or the one before."""
        self.raw(f'{"sub" if back else "add"} rsi, {KNOTS}')
        self.raw(f'{"sub" if back else "add"} rdi, {COMBS}')
        if self.rows:
            for r in RECORDS: self.raw(f'add {r}, 32')
        self.raw('cmp rsi, rcx')

    def across(self, extra='', want=4): return self.turn(*[self.load(f'[{r}{extra}]') for r in RECORDS], want=want)

    def fine(self, bad):
        """Notes who has a link here that is off by a tenth."""
        e = [self.comb(n, 1) - self.comb(n) for n in 'xyz']
        far, length = self.dot(e, e), self.knot('length')
        full = length * length
        fine = (far > self.short * full) & (far < self.long * full)
        free = self.comb('light') + self.comb('light', 1) > self.zero
        self.store(bad.at, bad | self.without(self.differs(self.whole, self.zero) & free, fine))

    def tell(self, bad):
        self.node('vmovmskpd eax, {1}', [bad])
        self.raw(f'mov {self.word("off")}, rax')

    def down(self, v, extra=''):
        """Where there is no strand its place stands for the first one, so that one goes last."""
        for r, row in reversed(list(zip(RECORDS, self.turn(*v)))): self.store(f'[{r}{extra}]', row)

    def cross(self, a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def strand_load(speeds):
    k = Strands('_tawami_strand_' + ('load' if speeds else 'place') + '_fours', f"""
Four strands at a time as in _tawami_strand_{'load' if speeds else 'pull'}: where their points are, how heavy{', and how fast' if speeds else ''}.""", True)
    k.label('2')
    for n, v in zip(('x', 'y', 'z', 'light'), k.across()): k.lay(n, v)
    v = k.across('+rax', 3) if speeds else [k.zero] * 3
    for a, x in zip('xyz', v): k.lay('v' + a, x + k.knot('late_' + a) if speeds else x)
    if speeds: k.lay('way', k.one)
    k.on()
    k.jump('jbe 2b')
    return k


def strand_along():
    k = Strands('_tawami_strand_along_fours', '_tawami_strand_along for four strands, with a guess of 1. What that returns is on the desk afterwards.')
    k.store(k.gone.at, k.zero)
    k.label('2')
    c, d = k.comb, lambda n: k.comb(n, 1)
    g = [d(n) - c(n) for n in ('vx', 'vy', 'vz')]
    far = k.dot(g, g)
    k.store(k.gone.at, k.pick(far > k.gone, far, k.gone))
    e = [d(n) - c(n) for n in 'xyz']
    far = k.sqrt(k.dot(e, e))
    near = (k.one / far) & (far > k.zero)
    e = [x * near for x in e]
    kw, kx, ky, kz = [k.knot(n) for n in 'wxyz']
    a = [k.two * (kx * kz + kw * ky), k.two * (ky * kz - kw * kx), kw * kw + kz * kz - kx * kx - ky * ky]
    s = k.one + k.dot(a, e)
    x = k.cross(a, e)
    spun = k.knot('spun')
    spun = k.pick(spun > k.half, k.half, spun)
    spun = k.pick(spun < k.minus, k.minus, spun) & (c('light') + d('light') > k.zero)
    half = k.half * spun
    turn = k.cross(e, x)
    i = [x[n] + half * (s * e[n] + turn[n]) for n in range(3)]
    q = [kx, ky, kz]
    turn = k.cross(i, q)
    v = [s * kw - k.dot(i, q)] + [s * q[n] + kw * i[n] + turn[n] for n in range(3)]
    back = s < k.tiny
    v = [k.pick(back, y, x) for x, y in zip(v, (k.negative(kx), kw, kz, k.negative(ky)))]
    one = k.one / k.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2] + v[3] * v[3])
    for n, x in zip('wijk', v): k.lay(n, x * one)
    for n, x in zip(('ax', 'ay', 'az'), e): k.lay(n, x)
    k.lay('near', near)
    k.lay('spun', spun)
    k.on()
    k.jump('jb 2b')
    return k


def strand_forces():
    k = Strands('_tawami_strand_forces_fours', '_tawami_strand_forces for four strands. to: their last link.')
    names = ('tx', 'ty', 'tz', 'fx', 'fy', 'fz', 'both', 'off', 'one', 'way')
    s = {n: k.slot(k.zero) for n in names}
    def link(last):
        c, d = k.comb, lambda n: k.comb(n, 1)
        a, v = [c(n) for n in 'ijk'], [d(n) for n in 'ijk']
        pull, zero = k.knows * k.knot('pull'), k.zero
        m, stiff, held = [zero] * 3, zero, zero
        if not last:
            w, u = c('w'), d('w')
            r = w * u + k.dot(a, v)
            x = k.cross(a, v)
            x = [w * v[n] - u * a[n] - x[n] for n in range(3)]
            flip = (r < zero) & k.sign
            r = k.op('vxorpd', r, flip)
            x = [k.op('vxorpd', y, flip) for y in x]
            one = k.one / (k.one + r)
            by = k.four * one
            b = [by * y for y in x]
            bend, twist = k.firm * k.knot('bend', 1), k.firm * k.knot('twist', 1)
            rest = [k.knot('rest_' + n, 1) for n in 'xyz']
            g = [bend * (b[0] - rest[0]), bend * (b[1] - rest[1]), twist * (b[2] - rest[2])]
            along = one * k.dot(x, g)
            twice = k.two * one
            q = k.cross(x, g)
            h = [twice * (r * g[n] + q[n] + along * x[n]) for n in range(3)]
            q = [k.two * y for y in k.cross(a, h)]
            z = k.cross(a, q)
            m = [h[n] + w * q[n] + z[n] for n in range(3)]
            bent = b[0] * b[0] + b[1] * b[1]
            held = k.quarter * bend * k.sqrt(bent * (rest[0] * rest[0] + rest[1] * rest[1]))
            z = one * x[2]
            stiff = twist * (twice * twice * (r * r + x[2] * x[2])) + k.quarter * bend * (bent * (z * z))
        t = [s[n] + y for n, y in zip(('tx', 'ty', 'tz'), m)]
        e = [c(n) for n in ('ax', 'ay', 'az')]
        turns = k.dot(t, e)
        near = c('near')
        q = k.cross(t, e)
        f = [near * q[n] + pull * e[n] for n in range(3)]
        was = [s[n] for n in ('fx', 'fy', 'fz')]
        there = [was[n] - f[n] for n in range(3)]
        both = stiff + held
        kept = s['off'] * s['one']
        low = s['both'] + both - s['off'] * kept
        way = turns - kept * s['way']
        one = (k.one / low) & ((c('light') + d('light') > zero) & (low > k.faint))
        k.lay('off', s['off'])
        for n, y in zip(('fx', 'fy', 'fz'), there): k.lay(n, y)
        k.lay('one', one)
        k.lay('way', way)
        new = dict(zip(names, [k.negative(y) for y in m] + f + [both, held - stiff, one, way]))
        if last:
            for n in ('fx', 'fy', 'fz'): k.lay(n, new[n], 1)
            k.lay('off', zero, 1)
            return
        for n in names: k.store(s[n].at, new[n])
    k.raw('cmp rsi, rcx')
    k.raw('jae 3f')
    k.label('2')
    link(False)
    k.on()
    k.jump('jb 2b')
    k.label('3')
    link(True)
    return k


def strand_spin():
    k = Strands('_tawami_strand_spin_fours', '_tawami_strand_spin for four strands, from their last knots down to `to`.')
    over = k.gone * k.quick * k.hh
    calm = k.one / over
    calm = k.slot(k.pick(over > k.one, k.pick(calm < k.half, k.half, calm), k.one))
    more = k.slot(k.zero)
    def speed():
        c = k.comb
        light = c('light')
        f = k.h * light
        for n in 'xyz':
            v = c('v' + n)
            k.lay('v' + n, k.pick(light > k.zero, calm * v + f * c('f' + n) + getattr(k, 'b' + n), v))
    k.label('2')
    speed()
    c = lambda n: k.comb(n, -1)
    by = c('one') * (c('way') - k.comb('off') * more)
    by = k.pick(by > k.one, k.one, by)
    by = k.pick(by < k.negative(k.one), k.negative(k.one), by)
    half = k.half * by
    x = [half * c(n) for n in ('ax', 'ay', 'az')]
    w, q = c('w'), [c(n) for n in 'ijk']
    turn = k.cross(x, q)
    v = [w - k.dot(x, q)] + [q[n] + w * x[n] + turn[n] for n in range(3)]
    one = k.one / k.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2] + v[3] * v[3])
    for n, y in zip('wxyz', v): k.tie(n, y * one, -1)
    k.tie('spun', (c('spun') + by) & (c('one') > k.zero), -1)
    k.store(more.at, by)
    k.on(True)
    k.jump('ja 2b')
    k.label('3')
    speed()
    return k


def strand_move():
    k = Strands('_tawami_strand_move_fours', '_tawami_strand_move for four strands.')
    k.label('2')
    for n in 'xyz': k.lay(n, k.comb(n) + k.h * k.comb('v' + n))
    k.on()
    k.jump('jbe 2b')
    return k


def strand_lengths():
    k = Strands('_tawami_strand_lengths_fours', '_tawami_strand_lengths for four strands. to: their last knots.')
    k.raw('push rsi')
    a, one, way = [k.slot(k.zero) for _ in range(3)], k.slot(k.zero), k.slot(k.zero)
    more = k.slot(k.zero)
    k.label('2')
    c, d = k.comb, lambda n: k.comb(n, 1)
    e = [d(n) - c(n) for n in 'xyz']
    far = k.sqrt(k.dot(e, e))
    near = (k.one / far) & (far > k.zero)
    e = [x * near for x in e]
    light, soft = c('light'), k.knot('soft')
    off = k.negative(light * k.dot(e, a))
    kept = off * one
    new = k.knot('length') - far - soft * (k.knows * k.knot('pull')) - kept * way
    next = k.one / (light + d('light') + soft * k.backs - off * kept)
    for n, x in zip(('ax', 'ay', 'az'), e): k.lay(n, x)
    k.lay('off', off)
    k.lay('one', next)
    k.lay('way', new)
    for i in range(3): k.store(a[i].at, e[i])
    k.store(one.at, next)
    k.store(way.at, new)
    k.on()
    k.jump('jb 2b')
    # And back. The point behind the last link has nobody who pushes it from behind.
    k.label('3')
    k.lay('off', k.zero)
    for i in range(3): k.store(a[i].at, k.zero)
    k.raw('pop rcx')
    def point(x, link):
        g = [k.comb('light') * (x[i] - a[i]) for i in range(3)]
        far, leap = k.dot(g, g), k.knot('leap', link)
        part = leap / far
        g = [k.pick(far > leap, part * y, y) for y in g]
        for i, n in enumerate('xyz'):
            k.lay(n, k.comb(n) + g[i])
            k.lay('v' + n, k.comb('v' + n) + k.back * g[i])
        for i in range(3): k.store(a[i].at, x[i])
    k.label('4')
    c = lambda n: k.comb(n, -1)
    old = k.knot('pull', -1)
    pull = k.knows * old
    by = c('one') * (c('way') - k.comb('off') * more)
    x = [by * c(n) for n in ('ax', 'ay', 'az')]
    new = pull + (k.one - k.others * k.knows) * (by * k.backs)
    bears = k.firm * k.knot('bears', -1)
    new = k.pick(new > bears, bears, new)
    new = k.pick(k.comb('light') + c('light') > k.zero, new, old)
    point(x, -1)
    k.store(more.at, by)
    k.tie('pull', new, -1)
    k.on(True)
    k.jump('ja 4b')
    k.label('5')
    point([k.zero] * 3, 0)
    return k


def strand_push():
    k = Strands('_tawami_strand_push_fours', '_tawami_strand_push for four strands, in a small step.', True)
    k.raw(f'mov rax, {k.word("pushes")}')
    k.label('2')
    k.lay('way', k.across('+rax')[3])
    k.on()
    k.jump('jbe 2b')
    return k


def strand_blow():
    k = Strands('_tawami_strand_blow_fours', '_tawami_strand_blow for four strands, in a small step.')
    before = [k.slot(k.zero) for _ in range(3)]
    def point(g):
        for i, n in enumerate(('vx', 'vy', 'vz')): k.lay(n, k.comb(n) + k.comb('light') * (before[i] + g[i]))
    k.label('2')
    c, d = k.comb, lambda n: k.comb(n, 1)
    e = [d(n) - c(n) for n in 'xyz']
    far = k.sqrt(k.dot(e, e))
    near = (k.one / far) & (far > k.zero)
    a = [x * near for x in e]
    u = [k.number(n) - k.half * (c('v' + m) + d('v' + m)) for n, m in zip(('ux', 'uy', 'uz'), 'xyz')]
    fast = k.sqrt(k.dot(u, u))
    meets = k.dot(u, a)
    s = [u[i] - meets * a[i] for i in range(3)]
    size, heavy = k.knot('broad') * far * (k.half * (c('way') + d('way'))), k.knot('heavy')
    beside = k.number('round') * size * k.sqrt(k.dot(s, s))
    into = k.number('skin') * size * fast
    beside = k.pick(beside > heavy, heavy, beside)
    into = k.pick(into > heavy, heavy, into) * meets
    g = [k.half * (into * a[i] + beside * s[i]) for i in range(3)]
    point(g)
    for i in range(3): k.store(before[i].at, g[i])
    k.on()
    k.jump('jb 2b')
    point([k.zero] * 3)
    return k


def strand_turn():
    k = Strands('_tawami_strand_turn_fours', '_tawami_strand_turn for four strands.')
    m = [k.number(f'm{i}') for i in range(9)]
    def late():
        v = [k.load(k.knot('late_' + n).at) for n in 'xyz']
        for i, n in enumerate('xyz'): k.tie('late_' + n, m[3 * i] * v[0] + m[3 * i + 1] * v[1] + m[3 * i + 2] * v[2])
    k.label('2')
    late()
    free = k.comb('light') + k.comb('light', 1) > k.zero
    q = [k.number(n) for n in ('qw', 'qx', 'qy', 'qz')]
    r, x, y, z = [k.load(k.knot(n).at) for n in 'wxyz']
    new = [q[0] * r - (q[1] * x + q[2] * y + q[3] * z), q[0] * x + r * q[1] + (q[2] * z - q[3] * y),
           q[0] * y + r * q[2] + (q[3] * x - q[1] * z), q[0] * z + r * q[3] + (q[1] * y - q[2] * x)]
    for n, a, b in zip('wxyz', new, (r, x, y, z)): k.tie(n, k.pick(free, a, b))
    k.on()
    k.jump('jb 2b')
    late()
    return k


def turn_speeds():
    k = Rows('_tawami_turn_speeds_fours', '_tawami_turn_speeds. desk: the numbers of the TawamiTurn; then `to` and the row of places.',
             tuple(f'm{i}' for i in range(9)) + tuple(f'n{i}' for i in range(9)) + ('c0', 'c1', 'c2'), ('places',))
    v = k.turn(*[k.row(i) for i in range(4)])
    p = k.turn(*[k.row(i, 'places') for i in range(4)], want=3)
    n = k.number
    new = [n(f'm{3 * i}') * v[0] + n(f'm{3 * i + 1}') * v[1] + n(f'm{3 * i + 2}') * v[2]
           + (n(f'n{3 * i}') * p[0] + n(f'n{3 * i + 1}') * p[1] + n(f'n{3 * i + 2}') * p[2]) + n(f'c{i}') for i in range(3)]
    for i, row in enumerate(k.turn(*new, v[3])): k.store(k.place(i), row)
    return k.finish()


def strand_store():
    k = Strands('_tawami_strand_store_fours', '_tawami_strand_store for four strands.', True)
    k.label('2')
    c = k.comb
    v = [c('v' + n) for n in 'xyz']
    *old, mass = k.across('+rax')
    free = c('light') > k.zero
    *p, _ = k.across()
    x = [k.world * (c(n) - p[i]) + k.share * v[i] for i, n in enumerate('xyz')]
    for i, n in enumerate('xyz'): k.tie('late_' + n, k.pick(free, v[i] - x[i], k.knot('late_' + n)))
    v = [x[i] - g for i, g in enumerate((k.gx, k.gy, k.gz))]
    k.down([k.pick(free, v[i], old[i]) for i in range(3)] + [mass], '+rax')
    k.on()
    k.jump('jbe 2b')
    return k


def strand_put(ends):
    k = Strands('_tawami_strand_put_' + ('ends' if ends else 'fours'), f"""
What _tawami_strand_pull does for four strands{' at the end of their own steps,' if ends else ''} when they have their lengths. `off` on the desk says then which of them has a link that is off by a tenth, a
bit for each.""", True)
    bad = k.slot(k.zero)
    def point():
        c = k.comb
        k.down([c('x'), c('y'), c('z'), c('light')])
        if ends:
            for n in 'xyz': k.tie('late_' + n, k.keep * (k.knot('late_' + n) + k.part * c('v' + n)))
    k.label('2')
    k.fine(bad)
    point()
    k.on()
    k.jump('jb 2b')
    k.label('3')
    point()
    k.tell(bad)
    return k


# ── hair among hair (src/among.cyr) ──

class Grid(Kernel):
    """A loop over rows of 32 bytes from `from` on: where it stopped."""
    def __init__(self, name, about, numbers, words, regs):
        super().__init__(name, ('rsi', 'rdx'), numbers, ('to',) + words)
        self.names, self.about = ('from', 'desk'), about
        for n in numbers: setattr(self, n, self.number(n))
        for r, n in regs.items(): self.raw(f'mov {r}, {self.word(n)}')

    def part(self, a, b, which): return self.node(f'vblendpd {{0}}, {{1}}, {{2}}, {which}', [a, b], True)
    def last(self, v): return self.node('vpermpd {0}, {1}, 255', [v], True)
    def zeroes(self): return self.node('vxorpd {0}, {0}, {0}', out=True)

    def begin(self, bytes):
        self.label('2')
        self.raw(f'lea rax, [rsi+{bytes}]')
        self.raw(f'cmp rax, {self.word("to")}')
        self.raw('ja 9f')

    def on(self, bytes):
        self.raw(f'add rsi, {bytes}')
        self.jump('jmp 2b')


def feel_others():
    k = Rows('_tawami_feel_others_fours', '_tawami_feel_others, for the speeds. desk: a small step; then `to` and the rows of `pushes` and of `drifts`.',
             ('h',), ('pushes', 'drifts'))
    for i in range(4):
        v, d = k.row(i), k.row(i, 'drifts')
        k.store(k.place(i), k.with_last(v + k.h * (k.row(i, 'pushes') + k.splat(d) * (d - v)), v))
    return k.finish()


def stall():
    k = Grid('_tawami_stall_fours', """
_tawami_stall_some for four points at a time, for the rows of their stalls. It stops before four of which one has left
the grid, or before less than four. desk: where the grid begins, one over a cell, 0, how many cells there are along
each side, how many corners along y and z, a half, and the sum of the speeds.""",
             ('x', 'y', 'z', 'back', 'zero', 'mx', 'my', 'mz', 'high', 'deep', 'half', 'sum'), ('places', 'speeds'),
             {'r8': 'places', 'r9': 'speeds'})
    k.begin(128)
    p = k.turn(*[k.load(f'[rsi+r8+{32 * i}]') for i in range(4)], want=3)
    x = [(p[i] - k.number('xyz'[i])) * k.back for i in range(3)]
    fine = None
    for v, m in zip(x, 'xyz'):
        here = (v >= k.zero) & (v < k.number('m' + m))
        fine = here if fine is None else fine & here
    k.unless_all(fine, '9f')
    n = [k.node('vroundpd {0}, {1}, 3', [v], True) for v in x]
    cell = (n[0] * k.high + n[1]) * k.deep + n[2]
    cell = k.node('vpmovsxdq {0}, x{1}', [k.node('vcvttpd2dq x{0}, {1}', [cell], True)], True)
    for i, row in enumerate(k.turn(*[x[i] - n[i] - k.half for i in range(3)], cell)): k.store(f'[rsi+{32 * i}]', row)
    sum = k.load(k.sum.at)
    for i in range(4): sum = sum + k.load(f'[rsi+r9+{32 * i}]')
    k.store(k.sum.at, sum)
    k.on(128)
    return k


def spline(k, x):
    """_tawami_parts."""
    low, high = k.half - x, k.half + x
    return [k.half * low * low, k.most - x * x, k.half * high * high]


def tell():
    k = Grid('_tawami_tell_fours', """
_tawami_tell_corners, for the stalls of all points. desk: 1, hairs over the mass of a metre, 1/2 and 3/4; then `to`, the row of
speeds, that of corners, where in that the layers begin and end that are to be told, and how far it is from one layer to
the next, and from one row, in bytes.""", ('one', 'per', 'half', 'most'), ('speeds', 'cells', 'low', 'end', 'layer', 'deep'),
             {'r8': 'speeds', 'rdi': 'cells', 'r9': 'low', 'r10': 'end', 'r11': 'deep'})
    sides = [[k.slot() for _ in range(3)] for _ in range(3)]
    row = k.slot()
    k.begin(32)
    k.raw('mov rax, [rsi+24]')
    k.raw('shl rax, 5')
    k.raw('add rax, rdi')
    k.raw(f'mov rcx, {k.word("layer")}')               # none of its layers is to be told
    k.raw('lea rcx, [rax+2*rcx]')
    k.raw('cmp rcx, r9')
    k.raw('jb 6f')
    k.raw('cmp rax, r10')
    k.raw('jae 6f')
    v = k.load('[rsi+r8]')
    hair = k.last(v) * k.per
    k.store(row.at, k.with_last(v, k.one))
    for i in range(3):
        for slot, x in zip(sides[i], spline(k, k.broadcast(f'[rsi+{8 * i}]'))): k.store(slot.at, x * hair if i == 0 else x)
    for i, skip in enumerate('345'):
        k.jump('cmp rax, r9')
        k.raw(f'jb {skip}f')
        k.raw('cmp rax, r10')
        k.raw(f'jae {skip}f')
        a, r, c = k.load(sides[0][i].at), k.load(row.at), [k.load(s.at) for s in sides[2]]
        for j, at in enumerate(('rax', 'rax+r11', 'rax+2*r11')):
            b = a * k.load(sides[1][j].at)
            for l in range(3): k.store(f'[{at}+{32 * l}]', k.load(f'[{at}+{32 * l}]') + b * c[l] * r)
        k.label(skip)
        if i < 2: k.raw(f'add rax, {k.word("layer")}')
    k.label('6')
    k.on(32)
    return k


def think():
    k = Grid('_tawami_think_fours', """
_tawami_corners_think for four corners at a time. desk: 0, 1, one over a cell's volume, and how dense hair is when it begins to
push; then `to`, and the row of shades, which is gone through with it.""", ('zero', 'one', 'back', 'sparse'), ('shades',), {'rcx': 'shades'})
    k.begin(128)
    *v, hair = k.turn(*[k.load(f'[rsi+{32 * i}]') for i in range(4)])
    some = hair > k.zero
    one = k.one / hair
    dense = (hair * k.back) & some
    crowd = (k.one - k.sqrt(k.sparse / dense)) & (dense > k.sparse)
    for i, r in enumerate(k.turn(*[(x * one) & some for x in v], crowd)): k.store(f'[rsi+{32 * i}]', r)
    pairs = [k.node(f'vunpck{h}pd {{0}}, {{1}}, {{2}}', [dense, k.one], True) for h in 'lh']
    for i, how in enumerate((0x20, 0x31)): k.store(f'[rcx+{32 * i}]', k.node(f'vperm2f128 {{0}}, {{1}}, {{2}}, {how}', pairs, True))
    k.raw('add rcx, 64')
    k.on(128)
    return k


def hear():
    k = Grid('_tawami_hear_fours', """
_tawami_hear_corners, for the stalls of some points. desk: 1, 1/2, how hard energy pushes, how much others slow down, how much hair
weighs, how thick a layer gets, how far all stay away, 3/4 and -2; then `to`, the rows of drifts, of pushes and of `was`, the corners and
their shades, how far it is from one layer to the next in both, and from one row, in bytes, and the ranks.""",
             ('one', 'half', 'push', 'slow', 'weigh', 'thick', 'away', 'most', 'minus'),
             ('drifts', 'pushes', 'was', 'cells', 'shades', 'layer', 'layer8', 'deep', 'deep8', 'ranks'),
             {'r8': 'drifts', 'r9': 'pushes', 'r10': 'deep', 'r11': 'deep8', 'rdi': 'was'})
    k.begin(32)
    k.raw('mov rax, [rsi+24]')
    k.raw('mov rcx, rax')
    k.raw('shl rcx, 5')
    k.raw(f'add rcx, {k.word("cells")}')
    k.raw('shl rax, 4')
    k.raw(f'add rax, {k.word("shades")}')
    ways = []
    for i in range(3):
        x = k.broadcast(f'[rsi+{8 * i}]')
        ways.append([k.part(a, b, 1 << i) for a, b in zip(spline(k, x), (x - k.half, k.minus * x, x + k.half))])
    slope = sum = dense = None
    for i in range(27):
        a, b, c = i // 9, i // 3 % 3, i % 3
        if i and i % 9 == 0:
            k.raw(f'add rcx, {k.word("layer")}')
            k.raw(f'add rax, {k.word("layer8")}')
        at = ('', '+r10', '+2*r10')[b] + f'+{32 * c}'
        at8 = ('', '+r11', '+2*r11')[b] + f'+{16 * c}'
        part = ways[0][a] * ways[1][b] * ways[2][c]
        q = k.load(f'[rcx{at}]')
        a = part * k.with_last(k.last(q), k.broadcast(f'[rax{at8}+8]'))
        part = k.last(part)
        b, c = part * q, part * k.broadcast(f'[rax{at8}]')
        if slope is None: slope, sum, dense = [k.zeroes() + x for x in (a, b, c)]
        else: slope, sum, dense = slope + a, sum + b, dense + c
    k.store('[rsi+r9]', k.with_last(k.push * slope, slope))
    k.store('[rsi+r8]', k.with_last(sum, k.slow * sum))
    k.raw(f'mov rax, {k.word("ranks")}')
    load = k.weigh * dense
    far = k.away + k.thick * (k.one / (k.one + load * k.broadcast('[rax]')) - k.one / (k.one + load))
    k.node('vmovlpd [rsi+rdi+24], x{1}', [far])
    k.raw(f'add QWORD PTR {k.word("ranks")}, 8')
    k.on(32)
    return k



def draw():
    k = Grid('_tawami_draw_fours', """
The points of one hair of _tawami_draw_some, from the first row of its strand on. desk: how much of its two mates is in it, its curl and how
it strays; then `to`, how far it is from its strand's rows to those of either mate, where their fades are, how far it is to the rows
of the directions across, in bytes, the rows that all hairs share, and where it is written.""",
             ('pb', 'pc', 'curl_c', 'curl_s', 'to_x', 'to_y'), ('b', 'c', 'fb', 'fc', 'all', 'downs', 'out'),
             {'r8': 'b', 'r9': 'c', 'r10': 'all', 'r11': 'fb', 'rdi': 'fc', 'rax': 'downs', 'rcx': 'out'})
    k.label('2')
    k.raw(f'cmp rsi, {k.word("to")}')
    k.raw('jae 9f')
    p = k.load('[rsi]')
    qb, qc = k.pb * k.broadcast('[r11]'), k.pc * k.broadcast('[rdi]')
    at = p + qb * (k.load('[rsi+r8]') - p) + qc * (k.load('[rsi+r9]') - p)
    part, c, s = [k.broadcast(f'[rax+{8 * i}]') for i in range(3)]
    sx = k.curl_c * c - k.curl_s * s + k.to_x * part
    sy = k.curl_s * c + k.curl_c * s + k.to_y * part
    at = at + sx * k.load('[rsi+r10]') + sy * k.load('[rsi+2*r10]')
    k.node('vmovups [rcx], x{1}', [k.node('vcvtpd2ps x{0}, {1}', [k.with_last(at, k.load('[rax]'))], True)])
    for r in ('r11', 'rdi'): k.raw(f'add {r}, 8')
    k.raw('add rax, 32')
    k.raw('add rcx, 16')
    k.on(32)
    return k


KERNELS = (pull, pull_back, remember, straighten, bend_remember, flatten, twist_remember, sag, dip,
           lambda: tile_moves(0), lambda: tile_moves(1), tile_begin, lambda: tile_steps(0), lambda: tile_steps(1), room, block, pair,
           lambda: part(0, 0), lambda: part(0, 1), lambda: part(1, 0), lambda: part(1, 1),
           lambda: look(0), lambda: look(1), lambda: near(0), lambda: near(1), ask, short, spread, copy, tile_near, scan, broken) + tuple(
    (lambda s=s, f=f, n=n: lie(s, f, n)) for s in ('disc', 'round', 'box') for f in (0, 1) for n in (0, 1)) + tuple(
    (lambda s=s: lie(s, 0, 1, True)) for s in ('disc', 'round', 'box')) + tuple(
    (lambda s=s, n=n: hold(s, n)) for s in ('disc', 'round', 'box') for n in (0, 1)) + tuple(
    (lambda s=s: hold_again(s)) for s in ('disc', 'round', 'box')) + tuple(
    (lambda s=s: feel(s)) for s in ('floor', 'disc', 'round', 'box')) + (
    lambda: ease('none'), lambda: ease('floor'), lambda: ease('disc'), lambda: ease('round'), lambda: ease('box'),
    fall, speed_up, start, stirred_all, rush, stirred_most, surprise, come, unmark, touch_again, touch_free, touch, touch_learn)

HEAD = """# fours.cyr — the hottest loops, four things at a time, as machine code for processors with AVX2 (ADR 0026).
#
# Written by scripts/fours.py, which has the same in a form that can be read, and shows any of them as an assembler
# would. Don't change it here.
#
# Each does what the loop in Cyrius does that it is named after, with the same operations in the same order for each of
# the four, so the bits are the same (tests/fours.tcyr). It begins at `from` in a list, and returns where it stopped:
# at the end, or before four of which one is out of the ordinary. These are then done by the loop in Cyrius. So is
# everything where there is no AVX2.

"""


SOLIDS = (lambda: cube_hold(False), lambda: cube_hold(True), cube_remember, carry, ride_turn, lambda: cube_hold(False, True),
          lambda: cube_hold(True, True), lambda: cube_remember(True), dent_calm, grains_rub, grains_meet,
          lambda: grains_lean(False), lambda: grains_lean(True), grains_stray,
          lambda: strand_load(True), lambda: strand_load(False), strand_along, strand_forces, strand_spin, strand_move, strand_lengths,
          strand_store, lambda: strand_put(False), lambda: strand_put(True),
          strand_blow, strand_turn, strand_push, turn_speeds,
          stall, tell, think, hear, feel_others, draw)

MORE = """# more.cyr — the kernels of soft solids, of sand and of strands: four of them at a time, as machine code for processors
# with AVX2 (ADR 0026).
#
# Written by scripts/fours.py, like src/fours.cyr, and a file of its own only because that one is full: cyrius distlib
# takes no more than a megabyte. Don't change it here.

"""


def main():
    kernels = [make() for make in KERNELS]
    solids = [make() for make in SOLIDS]
    if '--show' in sys.argv:
        for k in kernels + solids:
            if k.name.endswith(sys.argv[sys.argv.index('--show') + 1]): print(k.name + '\n' + shown(k))
        return 0
    text = '\n'.join(written(k) for k in kernels)
    more = '\n'.join(written(k) for k in solids)
    size = max(k.size for k in kernels + solids)
    head = f"""{HEAD}# How many words the desk of a kernel has, where its numbers lie four times each, and what it puts aside.
const _TAWAMI_DESK = {(size + 7) // 8};

"""
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
    wrong = 0
    for name, all in (('fours.cyr', head + text), ('more.cyr', MORE + more)):
        path = os.path.join(source, name)
        if '--check' not in sys.argv: open(path, 'w').write(all)
        elif not os.path.exists(path) or open(path).read() != all:
            print(f'src/{name} is not what scripts/fours.py writes')
            wrong = 1
    if '--check' not in sys.argv: print(f'{len(kernels) + len(solids)} kernels')
    return wrong


if __name__ == '__main__': sys.exit(main())
