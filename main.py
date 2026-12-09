"""64-Maze Blitz solver (solver-b candidate): hybrid bit-parallel / cell BFS.

Reads one batch file /input/<id>.in and writes /output/<id>.out with the
minimum 4-directional step count from S to E per maze (or -1).

Design vs solver-a v1:
  - single int(x, 2) mask build over the joined grid (one translate)
  - token-stream parsing (one whitespace split)
  - junction-density routing computed before any probe; the E-probe runs
    only on the bitset route and its visited set is reused by the S-side
    BFS (first frontier contact with the E-visited set gives the exact
    distance), so probe layers are never wasted
  - cell BFS: level-synchronous single-queue unidirectional, and
    single-array signed-encoding bidirectional (no state copies)
  - layer-budget restart of pathological bitset runs as cell BFS
Standard library only.
"""
import os
import sys

_TBL_BITS = bytes(49 if c != 35 else 48 for c in range(256))  # '#'->'0', else '1'
_TBL_CELL = bytes(1 if c == 35 else 0 for c in range(256))   # '#'->1, else 0


def _cell_uni(W, st, sidx, eidx):
    # Level BFS; a single-cell frontier is walked as a chain without
    # queue traffic until it branches, dies, or reaches E.
    st[sidx] = 1
    front = [sidx]
    d = 0
    while front:
        if len(front) == 1:
            u = front[0]
            while True:
                d += 1
                nxt = -1
                nb = None
                v = u - 1
                if st[v] == 0:
                    if v == eidx:
                        return d
                    st[v] = 1
                    nxt = v
                v = u + 1
                if st[v] == 0:
                    if v == eidx:
                        return d
                    st[v] = 1
                    if nxt < 0:
                        nxt = v
                    elif nb is None:
                        nb = [nxt, v]
                    else:
                        nb.append(v)
                v = u - W
                if st[v] == 0:
                    if v == eidx:
                        return d
                    st[v] = 1
                    if nxt < 0:
                        nxt = v
                    elif nb is None:
                        nb = [nxt, v]
                    else:
                        nb.append(v)
                v = u + W
                if st[v] == 0:
                    if v == eidx:
                        return d
                    st[v] = 1
                    if nxt < 0:
                        nxt = v
                    elif nb is None:
                        nb = [nxt, v]
                    else:
                        nb.append(v)
                if nb is not None:
                    front = nb
                    break
                if nxt < 0:
                    return -1
                u = nxt
            continue
        d += 1
        new = []
        ap = new.append
        for u in front:
            v = u - 1
            if st[v] == 0:
                if v == eidx:
                    return d
                st[v] = 1
                ap(v)
            v = u + 1
            if st[v] == 0:
                if v == eidx:
                    return d
                st[v] = 1
                ap(v)
            v = u - W
            if st[v] == 0:
                if v == eidx:
                    return d
                st[v] = 1
                ap(v)
            v = u + W
            if st[v] == 0:
                if v == eidx:
                    return d
                st[v] = 1
                ap(v)
        front = new
    return -1


def _cell_bi(W, st, sidx, eidx):
    # st: 0 = open unvisited, 1 = wall; S side encodes -(d+1), E side d+2.
    st[sidx] = -1
    st[eidx] = 2
    qa = [sidx]
    qb = [eidx]
    apa = qa.append
    apb = qb.append
    ha = hb = 0
    la = lb = 0
    best = -1
    while ha < len(qa) and hb < len(qb):
        if len(qa) - ha <= len(qb) - hb:
            la += 1
            enc = -la - 1
            end = len(qa)
            while ha < end:
                u = qa[ha]
                ha += 1
                v = u - 1
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apa(v)
                elif sv >= 2:
                    cand = la + sv - 2
                    if best < 0 or cand < best:
                        best = cand
                v = u + 1
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apa(v)
                elif sv >= 2:
                    cand = la + sv - 2
                    if best < 0 or cand < best:
                        best = cand
                v = u - W
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apa(v)
                elif sv >= 2:
                    cand = la + sv - 2
                    if best < 0 or cand < best:
                        best = cand
                v = u + W
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apa(v)
                elif sv >= 2:
                    cand = la + sv - 2
                    if best < 0 or cand < best:
                        best = cand
        else:
            lb += 1
            enc = lb + 2
            end = len(qb)
            while hb < end:
                u = qb[hb]
                hb += 1
                v = u - 1
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apb(v)
                elif sv < 0:
                    cand = lb - sv - 1
                    if best < 0 or cand < best:
                        best = cand
                v = u + 1
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apb(v)
                elif sv < 0:
                    cand = lb - sv - 1
                    if best < 0 or cand < best:
                        best = cand
                v = u - W
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apb(v)
                elif sv < 0:
                    cand = lb - sv - 1
                    if best < 0 or cand < best:
                        best = cand
                v = u + W
                sv = st[v]
                if sv == 0:
                    st[v] = enc
                    apb(v)
                elif sv < 0:
                    cand = lb - sv - 1
                    if best < 0 or cand < best:
                        best = cand
        if best >= 0 and la + lb >= best:
            return best
    return best


def _prep_cell(R, C, joined, si, ei):
    W = C + 2
    cells = joined.translate(_TBL_CELL)
    border = b"\x01" * W
    padded = border + b"".join(
        [b"\x01" + cells[r * C:(r + 1) * C] + b"\x01" for r in range(R)]
    ) + border
    st = list(padded)
    sr, sc = divmod(si, C)
    er, ec = divmod(ei, C)
    return W, st, (sr + 1) * W + 1 + sc, (er + 1) * W + 1 + ec


def _solve_maze(R, C, rows):
    W = C + 1  # one pad bit per row stops horizontal wrap
    joined = b"".join(rows)
    si = joined.find(b"S")
    ei = joined.find(b"E")
    bits = joined.translate(_TBL_BITS)
    o = int(b"0".join([bits[r * C:(r + 1) * C] for r in range(R - 1, -1, -1)]), 2)
    sr, sc = divmod(si, C)
    er, ec = divmod(ei, C)
    sbit = 1 << (sr * W + (C - 1 - sc))
    ebit = 1 << (er * W + (C - 1 - ec))
    # Junction density: fraction of open cells with >= 3 open neighbours.
    p = (o << 1) & o
    q = (o >> 1) & o
    rr = (o << W) & o
    ss = (o >> W) & o
    jc = (((p & q) & (rr | ss)) | ((rr & ss) & (p | q))).bit_count()
    oc = o.bit_count()
    if jc * 50 < oc * 3:  # junction fraction < 0.06: corridor/perfect maze
        # Mini-probe E first: a boxed-in E exhausts within a few layers,
        # sparing a full corridor exploration from S.
        fb = ebit
        avb = o ^ ebit
        for lv in range(1, 7):
            fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & avb
            if not fb:
                return -1
            if fb & sbit:
                return lv
            avb ^= fb
        W2, st, sidx, eidx = _prep_cell(R, C, joined, si, ei)
        return _cell_uni(W2, st, sidx, eidx)
    # Bit-parallel route. Probe E's component first (small walled pockets
    # exhaust quickly, short paths are found from the E side); the probe's
    # visited set is then reused by the S-side BFS.
    fb = ebit
    avb = o ^ ebit
    k = 0
    narrow = 0
    for lv in range(1, 21):
        fb = ((fb << 1) | (fb >> 1) | (fb << W) | (fb >> W)) & avb
        if not fb:
            return -1
        if fb & sbit:
            return lv
        avb ^= fb
        k = lv
        if lv in (12, 16, 20) and fb.bit_count() <= 1:
            narrow += 1
    if narrow == 3 and jc * 5 >= oc:
        # E sits at the end of a narrow corridor inside an open maze:
        # bidirectional cell BFS expands that corridor cheaply.
        W2, st, sidx, eidx = _prep_cell(R, C, joined, si, ei)
        return _cell_bi(W2, st, sidx, eidx)
    visb = o ^ avb
    avail = o ^ sbit
    f = sbit
    d = 0
    while f:
        d += 1
        f1 = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & avail
        avail ^= f1
        d += 1
        f = ((f1 << 1) | (f1 >> 1) | (f1 << W) | (f1 >> W)) & avail
        if f & visb:
            if f1 & visb:
                return d - 1 + k
            return d + k
        avail ^= f
        if not f1:
            return -1
        if d > 600 and f.bit_count() <= 16:
            # Pathological corridor misclassification: restart as cell BFS.
            W2, st, sidx, eidx = _prep_cell(R, C, joined, si, ei)
            return _cell_bi(W2, st, sidx, eidx)
    return -1


def solve(data: bytes) -> bytes:
    toks = data.split()
    t = int(toks[0])
    idx = 1
    out = []
    ap = out.append
    for _ in range(t):
        R = int(toks[idx])
        C = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + R]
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
