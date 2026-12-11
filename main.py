# 64-Maze Blitz — v1. Fast exact shortest-path solver (Python 3.13 stdlib only).
# Reads the single batch from /input/<id>.in, writes answers to /output/<id>.out.
# (Bench hook: MAZE_IN / MAZE_OUT env override the directories; unset in grading.)
# Method: bitboard BFS over the whole grid as one big int (1 bit per cell),
# one BFS layer = a few big-int shifts. A probe watches the frontier: if it
# stays narrow (<=8 bits) for 6 straight layers the maze is corridor-like,
# where a flat BFS over cells beats big-int layers, so we restart flat.
import os

TAB_BITS = bytes.maketrans(b'#.SE', b'0111')
TAB_01 = bytes.maketrans(b'#.SE', b'\x00\x01\x01\x01')

_masks = {}


def col_masks(R, C):
    m = _masks.get((R, C))
    if m is None:
        a = 0
        for r in range(R):
            a |= 1 << (r * C)
        b = a << (C - 1)
        m = (a, b)
        _masks[(R, C)] = m
    return m


def flat_bfs(R, C, rows, sr, sc, er, ec):
    # g doubles as the visited map: a cell's byte is 1 while open+unvisited,
    # 0 once visited (or a wall). One lookup per neighbour, no vis array.
    W = C + 2
    g = bytearray((R + 2) * W)
    for r, row in enumerate(rows):
        base = (r + 1) * W + 1
        g[base:base + C] = row.translate(TAB_01)
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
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


def bit_bfs(R, C, open_, sr, sc, er, ec):
    # Bit layout (from int(b'01..', 2) over rows in order): bit p holds cell
    # r = R-1-(p//C), c = C-1-(p%C). So right = >>1, left = <<1, up = <<C,
    # down = >>C. ma = bits with p%C==0 (c==C-1, right edge); mb = bits with
    # p%C==C-1 (c==0, left edge). A right step wraps off the right edge into
    # mb positions, so right clears ~mb; a left step wraps into ma positions,
    # so left clears ~ma.
    s = (R - 1 - sr) * C + (C - 1 - sc)
    e = (R - 1 - er) * C + (C - 1 - ec)
    if s == e:
        return 0
    ma, mb = col_masks(R, C)
    eb = 1 << e
    F = 1 << s
    V = F
    d = 0
    narrow = 0
    while True:
        d += 1
        N = (((F >> 1) & ~mb) | ((F << 1) & ~ma) | (F << C) | (F >> C)) & open_ & ~V
        if N & eb:
            return d
        if not N:
            return -1
        # corridor probe: frontier narrow for 6 straight layers -> flat wins.
        # A brief narrowing (a door into a room) does not trigger it.
        if N.bit_count() <= 8:
            narrow += 1
        else:
            narrow = 0
        if d >= 12 and narrow >= 6:
            return None
        V |= N
        F = N


def solve_maze(R, C, rows, trows, sr, sc, er, ec):
    if R * C <= 600:
        return flat_bfs(R, C, rows, sr, sc, er, ec)
    open_ = int(b''.join(trows), 2)
    a = bit_bfs(R, C, open_, sr, sc, er, ec)
    if a is None:
        return flat_bfs(R, C, rows, sr, sc, er, ec)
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
        out.append(str(solve_maze(R, C, rows, trows, sr, sc, er, ec)))
    os.makedirs(outd, exist_ok=True)
    stem = fn[:-3] if fn.endswith('.in') else fn
    fd = os.open(os.path.join(outd, stem + '.out'),
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, ('\n'.join(out) + '\n').encode())
    os.close(fd)
    os._exit(0)


main()
