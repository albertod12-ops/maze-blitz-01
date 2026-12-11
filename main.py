# 64-Maze Blitz — v2 prototype (stage 2: padded bitboard + snake jump).
# Padded layout: (R+2)x(C+2), border walls, no edge masks.
# Probe: frontier <=8 for 6 straight layers from layer 6 -> corridor-like.
# On trigger, count junctions via bitboards (~19 ops): if 0, the maze is a
# single path/cycle (snake) -> snake_jump (two linear walks, run-length
# jumps, no precompute). Else continue the bitboard (flat was a mistake).
import os

TAB_BITS = bytes.maketrans(b'#.SE', b'0111')
TAB_01 = bytes.maketrans(b'#.SE', b'\x00\x01\x01\x01')
SNAKE = -2


def flat_bfs(R, C, rows, sr, sc, er, ec):
    W = C + 2
    g = bytearray((R + 2) * W)
    for r, row in enumerate(rows):
        base = (r + 1) * W + 1
        g[base:base + C] = row.translate(TAB_01)
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
    if s == e:
        return 0
    g[s] = 0
    q = [s]
    head = 0
    d = 0
    while head < len(q):
        d += 1
        end = len(q)
        while head < end:
            i = q[head]
            head += 1
            nb = i - 1
            if g[nb]:
                if nb == e:
                    return d
                g[nb] = 0
                q.append(nb)
            nb = i + 1
            if g[nb]:
                if nb == e:
                    return d
                g[nb] = 0
                q.append(nb)
            nb = i - W
            if g[nb]:
                if nb == e:
                    return d
                g[nb] = 0
                q.append(nb)
            nb = i + W
            if g[nb]:
                if nb == e:
                    return d
                g[nb] = 0
                q.append(nb)
    return -1


def count_junctions(open_, Cp):
    # cells with >=3 open neighbours (padded layout; border is 0 in open_).
    up = (open_ >> Cp) & open_
    dn = (open_ << Cp) & open_
    lf = (open_ >> 1) & open_
    rt = (open_ << 1) & open_
    j = (up & dn & lf) | (up & dn & rt) | (up & lf & rt) | (dn & lf & rt)
    return j.bit_count()


def snake_jump(R, C, rows, sr, sc, er, ec):
    # Maze is a single path/cycle (no junctions). Two linear walks from S,
    # each jumping whole runs (bytes.find) and stepping 1 cell at each turn.
    # A walk can only revisit a cell by completing a cycle through S, so the
    # S-in-run check replaces a visited set; d > R*C is a safety bound.
    joined = b''.join(rows)
    cols = [joined[c::C] for c in range(C)]
    RC = R * C

    def walk(dr0, dc0):
        r, c, d = sr, sc, 0
        dr, dc = dr0, dc0
        while True:
            if dc:  # horizontal run
                row = rows[r]
                if dc > 0:
                    w = row.find(b'#', c + 1)
                    end = (w - 1) if w != -1 else C - 1
                    if er == r and c < ec <= end:
                        return d + (ec - c)
                    if sr == r and c < sc <= end:
                        return None
                    d += end - c
                    c = end
                else:
                    w = row.rfind(b'#', 0, c)
                    end = (w + 1) if w != -1 else 0
                    if er == r and end <= ec < c:
                        return d + (c - ec)
                    if sr == r and end <= sc < c:
                        return None
                    d += c - end
                    c = end
                if d > RC:
                    return None
                if r > 0 and rows[r - 1][c] != 35:
                    dr, dc = -1, 0
                elif r < R - 1 and rows[r + 1][c] != 35:
                    dr, dc = 1, 0
                else:
                    return None
            else:  # vertical run
                col = cols[c]
                if dr > 0:
                    w = col.find(b'#', r + 1)
                    end = (w - 1) if w != -1 else R - 1
                    if ec == c and r < er <= end:
                        return d + (er - r)
                    if sc == c and r < sr <= end:
                        return None
                    d += end - r
                    r = end
                else:
                    w = col.rfind(b'#', 0, r)
                    end = (w + 1) if w != -1 else 0
                    if ec == c and end <= er < r:
                        return d + (r - er)
                    if sc == c and end <= sr < r:
                        return None
                    d += r - end
                    r = end
                if d > RC:
                    return None
                if c > 0 and rows[r][c - 1] != 35:
                    dr, dc = 0, -1
                elif c < C - 1 and rows[r][c + 1] != 35:
                    dr, dc = 0, 1
                else:
                    return None

    best = None
    for (dr0, dc0) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        rr, cc = sr + dr0, sc + dc0
        if 0 <= rr < R and 0 <= cc < C and rows[rr][cc] != 35:
            ans = walk(dr0, dc0)
            if ans is not None and (best is None or ans < best):
                best = ans
    return -1 if best is None else best


def bit_bfs(R, C, open_, sr, sc, er, ec):
    Cp = C + 2
    s = (R - sr) * Cp + (C - sc)
    e = (R - er) * Cp + (C - ec)
    if s == e:
        return 0
    eb = 1 << e
    F = 1 << s
    V = F
    d = 0
    narrow = 0
    probing = True
    while True:
        d += 1
        N = (((F >> 1) | (F << 1) | (F << Cp) | (F >> Cp)) & open_ & ~V)
        if N & eb:
            return d
        if not N:
            return -1
        if probing and d >= 6:
            if d > 20:
                probing = False
            else:
                if N.bit_count() <= 8:
                    narrow += 1
                else:
                    narrow = 0
                if narrow >= 6:
                    if count_junctions(open_, Cp) == 0:
                        return SNAKE
                    probing = False
                    narrow = 0
        V |= N
        F = N


def solve_maze(R, C, rows, trows, sr, sc, er, ec):
    if R * C <= 600:
        return flat_bfs(R, C, rows, sr, sc, er, ec)
    Cp = C + 2
    pad = b'0' * Cp
    open_ = int(pad + b''.join(b'0' + t + b'0' for t in trows) + pad, 2)
    a = bit_bfs(R, C, open_, sr, sc, er, ec)
    if a == SNAKE:
        return snake_jump(R, C, rows, sr, sc, er, ec)
    return a


def main():
    ind = os.environ.get('MAZE_IN', '/input')
    outd = os.environ.get('MAZE_OUT', '/output')
    names = os.listdir(ind)
    fn = None
    for n in names:
        if n.endswith('.in'):
            fn = n
            break
    if fn is None:
        fn = names[0]
    data = open(os.path.join(ind, fn), 'rb').read()
    lines = data.split(b'\n')
    tlines = data.translate(TAB_BITS).split(b'\n')
    if lines and lines[-1] == b'':
        lines.pop()
        tlines.pop()
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        R, C = map(int, lines[idx].split())
        idx += 1
        rows = lines[idx:idx + R]
        trows = tlines[idx:idx + R]
        idx += R
        sr = sc = er = ec = -1
        joined = b''.join(rows)
        j = joined.find(b'S')
        if j >= 0:
            sr, sc = divmod(j, C)
        j = joined.find(b'E')
        if j >= 0:
            er, ec = divmod(j, C)
        if sr < 0 or er < 0:
            out.append('-1')
            continue
        out.append(str(solve_maze(R, C, rows, trows, sr, sc, er, ec)))
    os.makedirs(outd, exist_ok=True)
    # §13: clear only the output dir's CONTENTS (never the dir itself, which
    # is a bind mount on the grader); stale files from a prior run must go.
    for _n in os.listdir(outd):
        _p = os.path.join(outd, _n)
        if os.path.isfile(_p):
            os.unlink(_p)
    stem = fn[:-3] if fn.endswith('.in') else fn
    fd = os.open(os.path.join(outd, stem + '.out'),
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, ('\n'.join(out) + '\n').encode())
    os.close(fd)
    os._exit(0)


if __name__ == '__main__':
    main()
