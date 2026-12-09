"""64-Maze Blitz solver: hybrid bit-parallel BFS / cell BFS.

Reads one batch file /input/<id>.in and writes /output/<id>.out with the
minimum 4-directional step count from S to E per maze (or -1).

Strategy per maze (chosen from measured junction density):
  - junction fraction < 0.04  -> unidirectional cell BFS (corridors)
  - junction fraction < 0.06  -> bidirectional cell BFS (perfect mazes)
  - otherwise                 -> bit-parallel BFS over one big int,
                                 preceded by a short probe from E that
                                 detects small walled pockets early.
A layer budget restarts pathological bitset runs as cell BFS.
Standard library only.
"""
import os
import sys

_TBL_BITS = bytes(49 if c != 35 else 48 for c in range(256))  # '#'->'0', else '1'
_TBL_CELL = bytes(1 if c == 35 else 0 for c in range(256))   # '#'->1, else 0


def _cell_uni(W, st, sidx, eidx):
    st[sidx] = -1  # distance d encoded as -(d+1); 0=open, 1=wall
    q = [sidx]
    head = 0
    ap = q.append
    while head < len(q):
        u = q[head]
        head += 1
        du = -st[u]
        v = u - 1
        if st[v] == 0:
            if v == eidx:
                return du
            st[v] = -du - 1
            ap(v)
        v = u + 1
        if st[v] == 0:
            if v == eidx:
                return du
            st[v] = -du - 1
            ap(v)
        v = u - W
        if st[v] == 0:
            if v == eidx:
                return du
            st[v] = -du - 1
            ap(v)
        v = u + W
        if st[v] == 0:
            if v == eidx:
                return du
            st[v] = -du - 1
            ap(v)
    return -1


def _cell_bi(W, state, sidx, eidx):
    da = state[:]
    db = state[:]
    da[sidx] = -1
    db[eidx] = -1
    fa = [sidx]
    fb = [eidx]
    la = lb = 0
    best = -1
    while fa and fb:
        if len(fa) <= len(fb):
            la += 1
            enc = -la - 1
            new = []
            ap = new.append
            for u in fa:
                v = u - 1
                if da[v] == 0:
                    da[v] = enc
                    o = db[v]
                    if o < 0:
                        cand = la - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
                v = u + 1
                if da[v] == 0:
                    da[v] = enc
                    o = db[v]
                    if o < 0:
                        cand = la - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
                v = u - W
                if da[v] == 0:
                    da[v] = enc
                    o = db[v]
                    if o < 0:
                        cand = la - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
                v = u + W
                if da[v] == 0:
                    da[v] = enc
                    o = db[v]
                    if o < 0:
                        cand = la - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
            fa = new
        else:
            lb += 1
            enc = -lb - 1
            new = []
            ap = new.append
            for u in fb:
                v = u - 1
                if db[v] == 0:
                    db[v] = enc
                    o = da[v]
                    if o < 0:
                        cand = lb - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
                v = u + 1
                if db[v] == 0:
                    db[v] = enc
                    o = da[v]
                    if o < 0:
                        cand = lb - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
                v = u - W
                if db[v] == 0:
                    db[v] = enc
                    o = da[v]
                    if o < 0:
                        cand = lb - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
                v = u + W
                if db[v] == 0:
                    db[v] = enc
                    o = da[v]
                    if o < 0:
                        cand = lb - o - 1
                        if best < 0 or cand < best:
                            best = cand
                    else:
                        ap(v)
            fb = new
        if best >= 0 and la + lb >= best:
            return best
    return best


def _prep_cell(R, C, rows):
    W = C + 2
    grid = bytearray(b"\x01" * (W * (R + 2)))
    sidx = eidx = -1
    for r, row in enumerate(rows):
        base = (r + 1) * W + 1
        grid[base:base + C] = row.translate(_TBL_CELL)
        sc = row.find(b"S")
        if sc >= 0:
            sidx = base + sc
        ec = row.find(b"E")
        if ec >= 0:
            eidx = base + ec
    return W, list(grid), sidx, eidx


def _solve_maze(R, C, rows):
    W = C + 1  # one pad bit per row stops horizontal wrap
    open_bits = 0
    spos = epos = -1
    for r, row in enumerate(rows):
        open_bits |= int(row.translate(_TBL_BITS), 2) << (r * W)
        sc = row.find(b"S")
        if sc >= 0:
            spos = r * W + (C - 1 - sc)
        ec = row.find(b"E")
        if ec >= 0:
            epos = r * W + (C - 1 - ec)
    o = open_bits
    p = (o << 1) & o
    q = (o >> 1) & o
    rr = (o << W) & o
    ss = (o >> W) & o
    jc = ((p & q & rr) | (p & q & ss) | (p & rr & ss) | (q & rr & ss)).bit_count()
    oc = o.bit_count()
    sbit = 1 << spos
    ebit = 1 << epos
    # Probe E's component first: small walled pockets exhaust within a few
    # layers, and short S-E paths are found from the E side immediately.
    fb = ebit
    avb = o ^ ebit
    seen = 1
    for lv in range(1, 17):
        fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & avb
        if not fb:
            return -1
        if fb & sbit:
            return lv
        avb ^= fb
        seen += fb.bit_count()
        if seen > 512:
            break
    if jc * 25 < oc:  # junction fraction < 0.04: corridor maze
        W2, st, si, ei = _prep_cell(R, C, rows)
        return _cell_uni(W2, st, si, ei)
    if jc * 50 < oc * 3:  # junction fraction < 0.06: perfect-maze like
        W2, st, si, ei = _prep_cell(R, C, rows)
        return _cell_bi(W2, st, si, ei)
    # Bit-parallel BFS from S.
    avail = o ^ sbit
    f = sbit
    d = 0
    while f:
        d += 1
        f = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & avail
        if f & ebit:
            return d
        avail ^= f
        if d > 700 and f.bit_count() <= 20:
            # Pathological corridor misclassification: restart as cell BFS.
            W2, st, si, ei = _prep_cell(R, C, rows)
            return _cell_bi(W2, st, si, ei)
    return -1


def solve(data: bytes) -> bytes:
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n")
    lines = data.split(b"\n")
    t = int(lines[0].split()[0])
    idx = 1
    out = []
    ap = out.append
    for _ in range(t):
        r_s, c_s = lines[idx].split()
        idx += 1
        R = int(r_s)
        C = int(c_s)
        rows = lines[idx:idx + R]
        idx += R
        ap(str(_solve_maze(R, C, rows)))
    return ("\n".join(out) + "\n").encode()


def main() -> None:
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as fh:
            data = fh.read()
        result = solve(data)
        if len(sys.argv) > 2:
            with open(sys.argv[2], "wb") as fh:
                fh.write(result)
        else:
            sys.stdout.buffer.write(result)
        return
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    name = None
    for entry in sorted(os.listdir(in_dir)):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    result = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
