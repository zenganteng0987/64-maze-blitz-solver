"""64-Maze Blitz solver.

The batch is parsed by byte offsets, so each maze stays one block of
the original input: its newline bytes double as the wall column that
keeps left/right steps from wrapping between rows.

Two searches, chosen per maze by sampled wall density:

- Bit-parallel BFS (default). Translating the block to '0'/'1' bytes
  and parsing it as a binary number gives one Python int with a bit
  per cell; each BFS layer is a few big-int shifts/ands done in C,
  however wide the frontier is. If the search is still going after
  256 layers with a narrow frontier (a long corridor the density
  sample missed), it converts the unvisited bits back to a flat grid
  and finishes cell by cell instead of paying for thousands of
  whole-grid layers.
- Flat BFS (dense corridors). Perfect/serpentine mazes answer in the
  thousands with a frontier of a cell or two; walking cells over a
  flat list grid (newline column turned to walls) beats big-int
  layers there.
"""
import os
import sys

# '.' (46), 'S' (83), 'E' (69) -> '1'; everything else -> '0'.
_BITS = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))
# Newline -> '#', everything else unchanged.
_NL = bytes(35 if i == 10 else i for i in range(256))
# '1' -> '.', '0' -> '#'.
_CELLS = bytes(46 if i == 49 else 35 for i in range(256))


def _flat(w, block):
    """Layer BFS over the block as a flat grid, wall row top/bottom."""
    g = list(bytearray(b"#" * w + block.translate(_NL) + b"#" * w))
    s = g.index(83)
    e = g.index(69)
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


def _finish_flat(w, n, unvis, f, dist, epos):
    """Continue a bit BFS on a flat grid from its frontier cells."""
    bs = format(unvis | f, "b").rjust(n, "0").encode()
    g = list(bytearray(b"#" * w) + bytearray(bs.translate(_CELLS))
             + bytearray(b"#" * w))
    q = []
    while f:
        lsb = f & -f
        p = n - lsb.bit_length() + w
        q.append(p)
        g[p] = 35
        f ^= lsb
    ap = q.append
    head = 0
    while head < len(q):
        dist += 1
        end = len(q)
        while head < end:
            p = q[head]
            head += 1
            x = p + 1
            if g[x] != 35:
                if x == epos:
                    return dist
                g[x] = 35
                ap(x)
            x = p - 1
            if g[x] != 35:
                if x == epos:
                    return dist
                g[x] = 35
                ap(x)
            x = p + w
            if g[x] != 35:
                if x == epos:
                    return dist
                g[x] = 35
                ap(x)
            x = p - w
            if g[x] != 35:
                if x == epos:
                    return dist
                g[x] = 35
                ap(x)
    return -1


def solve(data):
    if not data:
        return b""
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n")
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    ap = out.append
    bits_table = _BITS
    for _ in range(t):
        nl = data.find(b"\n", pos)
        hdr = data[pos:nl].split()
        r = int(hdr[0])
        c = int(hdr[1])
        pos = nl + 1
        w = c + 1
        blen = r * w
        block = data[pos:pos + blen]
        pos += blen
        if r * c >= 3000:
            # Sample two blocks of four consecutive rows: alternating
            # wall/open rows (serpentine, perfect maze) still average
            # out, unlike spread-out single rows.
            a = r // 3
            b = 2 * r // 3
            walls = (block[a * w:a * w + c].count(35)
                     + block[(a + 1) * w:(a + 1) * w + c].count(35)
                     + block[(a + 2) * w:(a + 2) * w + c].count(35)
                     + block[(a + 3) * w:(a + 3) * w + c].count(35)
                     + block[b * w:b * w + c].count(35)
                     + block[(b + 1) * w:(b + 1) * w + c].count(35)
                     + block[(b + 2) * w:(b + 2) * w + c].count(35)
                     + block[(b + 3) * w:(b + 3) * w + c].count(35))
            if walls * 100 >= 46 * 8 * c:
                ap(str(_flat(w, block)))
                continue
        unvis = int(block.translate(bits_table), 2)
        n = len(block)
        epos = block.find(69)
        sbit = 1 << (n - 1 - block.find(83))
        ebit = 1 << (n - 1 - epos)
        unvis ^= sbit
        f = sbit
        dist = 0
        ans = -1
        while f:
            f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & unvis
            dist += 1
            if f & ebit:
                ans = dist
                break
            unvis ^= f
            if dist == 256 and f and f.bit_count() <= 48:
                ans = _finish_flat(w, n, unvis, f, dist, epos + w)
                break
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
