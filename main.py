import os
import sys
from collections import deque


def solve_maze(rows, R, C):
    start = -1
    goal = -1
    grid = bytearray(R * C)
    for r in range(R):
        row = rows[r]
        base = r * C
        for c in range(C):
            ch = row[c]
            if ch == 35:  # '#'
                grid[base + c] = 1
            elif ch == 83:  # 'S'
                start = base + c
            elif ch == 69:  # 'E'
                goal = base + c
    dist = [-1] * (R * C)
    dist[start] = 0
    q = deque([start])
    while q:
        cur = q.popleft()
        d = dist[cur] + 1
        r, c = divmod(cur, C)
        if c > 0:
            nb = cur - 1
            if dist[nb] < 0 and not grid[nb]:
                if nb == goal:
                    return d
                dist[nb] = d
                q.append(nb)
        if c + 1 < C:
            nb = cur + 1
            if dist[nb] < 0 and not grid[nb]:
                if nb == goal:
                    return d
                dist[nb] = d
                q.append(nb)
        if r > 0:
            nb = cur - C
            if dist[nb] < 0 and not grid[nb]:
                if nb == goal:
                    return d
                dist[nb] = d
                q.append(nb)
        if r + 1 < R:
            nb = cur + C
            if dist[nb] < 0 and not grid[nb]:
                if nb == goal:
                    return d
                dist[nb] = d
                q.append(nb)
    return -1


def solve(data):
    lines = data.split(b"\n")
    idx = 0
    while idx < len(lines) and lines[idx].strip() == b"":
        idx += 1
    if idx >= len(lines):
        return b""
    T = int(lines[idx])
    idx += 1
    out = []
    for _ in range(T):
        while idx < len(lines) and lines[idx].strip() == b"":
            idx += 1
        R, C = map(int, lines[idx].split())
        idx += 1
        rows = lines[idx:idx + R]
        idx += R
        out.append(str(solve_maze(rows, R, C)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = sorted(os.listdir(in_dir))
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
