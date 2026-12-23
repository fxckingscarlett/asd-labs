import sys
from collections import deque

WALL, PASS, START, EXIT = 4, 2, 10, 9
VALID = {WALL, PASS, START, EXIT}
DR = {'U': -1, 'D': 1, 'L': 0, 'R': 0}
DC = {'U': 0, 'D': 0, 'L': -1, 'R': 1}


def fail(line, code):
    sys.stdout.write(f"ERROR {line} {code}\n")
    sys.exit(0)


def tokens(s):
    return s.replace('\t', ' ').replace('\r', ' ').replace('\v', ' ').replace('\f', ' ').split()


def main():
    if len(sys.argv) != 3:
        sys.stdout.write("ERROR 1 bad_header\n")
        return

    in_path, out_path = sys.argv[1], sys.argv[2]

    try:
        with open(in_path, 'rb') as f:
            raw = f.read()
    except OSError:
        sys.stdout.write("ERROR 1 bad_header\n")
        return

    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        text = raw.decode('latin-1')

    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    total_lines = len(lines)

    # --- заголовок: первая непустая строка ---
    header_idx = None
    for i, ln in enumerate(lines):
        if tokens(ln):
            header_idx = i
            break

    if header_idx is None:
        fail(total_lines + 1, 'bad_header')

    tk = tokens(lines[header_idx])
    if (len(tk) != 2 or tk[0] != 'ORDER' or len(tk[1]) != 4
            or set(tk[1]) != set('UDLR')):
        fail(header_idx + 1, 'bad_header')

    order = tk[1]

    # --- поле ---
    grid = []
    width = None
    start = exit_ = None

    for i in range(header_idx + 1, len(lines)):
        tk = tokens(lines[i])
        if not tk:
            continue
        ln_no = i + 1
        row = []
        for t in tk:
            try:
                v = int(t)
            except ValueError:
                fail(ln_no, 'bad_row')
            if v not in VALID:
                fail(ln_no, 'bad_row')
            row.append(v)

        if width is None:
            width = len(row)
        elif len(row) != width:
            fail(ln_no, 'bad_row')

        for c, v in enumerate(row):
            if v == START:
                if start is not None:
                    fail(ln_no, 'bad_markers')
                start = (len(grid), c)
            elif v == EXIT:
                if exit_ is not None:
                    fail(ln_no, 'bad_markers')
                exit_ = (len(grid), c)

        grid.append(row)

    if start is None or exit_ is None:
        fail(total_lines + 1, 'bad_markers')

    R, C = len(grid), width

    # --- DFS: итеративный, точная копия рекурсивного порядка ---
    visited = [[False] * C for _ in range(R)]
    dfs_viewed = 0
    dfs_path = []
    found = False

    sr, sc = start
    visited[sr][sc] = True
    dfs_viewed += 1

    if (sr, sc) == exit_:
        found = True
    else:
        # кадр: (r, c, индекс следующего направления, ход, которым пришли)
        stack = [(sr, sc, 0, None)]
        while stack:
            r, c, di, move_in = stack[-1]
            if di >= 4:
                stack.pop()
                continue
            d = order[di]
            stack[-1] = (r, c, di + 1, move_in)
            nr, nc = r + DR[d], c + DC[d]
            if (0 <= nr < R and 0 <= nc < C
                    and grid[nr][nc] != WALL and not visited[nr][nc]):
                visited[nr][nc] = True
                dfs_viewed += 1
                if (nr, nc) == exit_:
                    path = [d]
                    for fr, fc, _, mv in reversed(stack):
                        if mv is not None:
                            path.append(mv)
                    dfs_path = list(reversed(path))
                    found = True
                    break
                stack.append((nr, nc, 0, d))

    # --- BFS ---
    vis_b = [[False] * C for _ in range(R)]
    parent = [[None] * C for _ in range(R)]
    q = deque()
    vis_b[sr][sc] = True
    q.append((sr, sc))
    bfs_viewed = 0
    bfs_found = False

    while q:
        r, c = q.popleft()
        bfs_viewed += 1
        if (r, c) == exit_:
            bfs_found = True
            break
        for d in order:
            nr, nc = r + DR[d], c + DC[d]
            if (0 <= nr < R and 0 <= nc < C
                    and grid[nr][nc] != WALL and not vis_b[nr][nc]):
                vis_b[nr][nc] = True
                parent[nr][nc] = (r, c, d)
                q.append((nr, nc))

    bfs_path = []
    if bfs_found:
        r, c = exit_
        rev = []
        while (r, c) != start:
            pr, pc, mv = parent[r][c]
            rev.append(mv)
            r, c = pr, pc
        bfs_path = rev[::-1]

    # --- вывод ---
    out = []
    if found:
        out.append(f"DFS {len(dfs_path)} {dfs_viewed} {''.join(dfs_path)}")
    else:
        out.append(f"DFS NO {dfs_viewed}")

    if bfs_found:
        out.append(f"BFS {len(bfs_path)} {bfs_viewed} {''.join(bfs_path)}")
    else:
        out.append(f"BFS NO {bfs_viewed}")

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()