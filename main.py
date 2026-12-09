"""64-Maze Blitz solver.

Bit-parallel breadth-first search for most mazes: the whole grid is one
Python int (one bit per cell, a wall column of padding on each side so
left/right shifts cannot wrap), and each BFS layer is a handful of
big-int shifts/ands done in C.  Mazes whose sampled wall density is at
least 46% (perfect/serpentine corridors, where the answer can be
thousands of steps and the frontier stays tiny) go to a flat padded
bytearray BFS instead, which walks those corridors cell by cell faster
than thousands of big-int layers.
"""
import os
import sys

# '.' (46), 'S' (83), 'E' (69) -> '1'; everything else (walls) -> '0'.
_TABLE = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))


def _flat(r, c, rows):
    """Layer BFS over a flat grid padded with walls."""
    w = c + 2
    g = bytearray(b"#" * w * (r + 2))
    for ri, row in enumerate(rows):
        o = (ri + 1) * w + 1
        g[o:o + c] = row
    s = g.find(83)
    e = g.find(69)
    g[s] = 35
    q = [s]
    ap = q.append
    head = 0
    dist = 0
    while head < len(q):
        dist += 1
        end = len(q)
        while head < end:
            p = q[head]
            head += 1
            x = p + 1
            if g[x] != 35:
                if x == e:
                    return dist
                g[x] = 35
                ap(x)
            x = p - 1
            if g[x] != 35:
                if x == e:
                    return dist
                g[x] = 35
                ap(x)
            x = p + w
            if g[x] != 35:
                if x == e:
                    return dist
                g[x] = 35
                ap(x)
            x = p - w
            if g[x] != 35:
                if x == e:
                    return dist
                g[x] = 35
                ap(x)
    return -1


def solve(data):
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    i = 1
    out = []
    ap = out.append
    table = _TABLE
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        rows = toks[i:i + r]
        i += r
        if r * c >= 3000:
            # Sample two blocks of four consecutive rows: alternating
            # wall/open rows (serpentine, perfect maze) still average
            # out, unlike spread-out single rows.
            a = r // 3
            b = 2 * r // 3
            walls = (rows[a].count(35) + rows[a + 1].count(35)
                     + rows[a + 2].count(35) + rows[a + 3].count(35)
                     + rows[b].count(35) + rows[b + 1].count(35)
                     + rows[b + 2].count(35) + rows[b + 3].count(35))
            if walls * 100 >= 46 * 8 * c:
                ap(str(_flat(r, c, rows)))
                continue
        w = c + 2
        # Measured faster than padding each row separately: one leading
        # and trailing wall bit, two wall bits between rows.
        bits = b"0" + b"00".join(row.translate(table) for row in rows) + b"0"
        unvis = int(bits, 2)
        joined = b"".join(rows)
        sr, sc = divmod(joined.find(83), c)
        er, ec = divmod(joined.find(69), c)
        n = r * w
        sbit = 1 << (n - 1 - (sr * w + sc + 1))
        ebit = 1 << (n - 1 - (er * w + ec + 1))
        unvis ^= sbit | ebit
        f = sbit
        dist = 0
        ans = -1
        while f:
            dist += 1
            ex = (f << 1) | (f >> 1) | (f << w) | (f >> w)
            if ex & ebit:
                ans = dist
                break
            f = ex & unvis
            unvis ^= f
        ap(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
