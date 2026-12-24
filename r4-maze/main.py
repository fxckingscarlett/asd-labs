import sys
import struct
from collections import deque

WALL, PASS, START, EXIT = 4, 2, 10, 9
VALID = {WALL, PASS, START, EXIT}

DR = {'U': -1, 'D': 1, 'L': 0, 'R': 0}
DC = {'U': 0, 'D': 0, 'L': -1, 'R': 1}

COL_WALL  = (40, 40, 40)
COL_PASS  = (240, 240, 240)
COL_START = (0, 200, 0)
COL_EXIT  = (0, 140, 255)
COL_DFS   = (220, 100, 0)
COL_BFS   = (0, 0, 220)
COL_BOTH  = (180, 0, 180)

OUT_PATH = None


def fail(line, code):
    msg = f"ERROR {line} {code}\n"
    if OUT_PATH is not None:
        with open(OUT_PATH, 'w', encoding='utf-8') as f:
            f.write(msg)
    else:
        sys.stdout.write(msg)
    sys.exit(0)


def tokens(s):
    return (s.replace('\t', ' ').replace('\r', ' ')
             .replace('\v', ' ').replace('\f', ' ').split())


def write_bmp(path, grid, dfs_path, bfs_path, start, exit_, order):
    R, C = len(grid), len(grid[0])
    max_dim = max(R, C)
    cell = max(1, min(20, 1200 // max_dim))
    W, H = C * cell, R * cell

    stride = ((W * 3 + 3) // 4) * 4
    pixels = bytearray(stride * H)

    def fill_cell(r, c, color, inset=0):
        for dr in range(inset, cell - inset):
            for dc in range(inset, cell - inset):
                y = (R - 1 - r) * cell + dr
                x = c * cell + dc
                off = y * stride + x * 3
                pixels[off]     = color[0]
                pixels[off + 1] = color[1]
                pixels[off + 2] = color[2]

    for r in range(R):
        for c in range(C):
            v = grid[r][c]
            if v == WALL:
                fill_cell(r, c, COL_WALL)
            elif v == START:
                fill_cell(r, c, COL_START)
            elif v == EXIT:
                fill_cell(r, c, COL_EXIT)
            else:
                fill_cell(r, c, COL_PASS)

    def path_cells(path):
        if not path:
            return set()
        cells = {start}
        r, c = start
        for d in path:
            r += DR[d]
            c += DC[d]
            cells.add((r, c))
        return cells

    dfs_cells = path_cells(dfs_path)
    bfs_cells = path_cells(bfs_path)

    inset = max(1, cell // 4)
    for (r, c) in (dfs_cells | bfs_cells):
        if (r, c) == start or (r, c) == exit_:
            continue
        if (r, c) in dfs_cells and (r, c) in bfs_cells:
            fill_cell(r, c, COL_BOTH, inset)
        elif (r, c) in dfs_cells:
            fill_cell(r, c, COL_DFS, inset)
        else:
            fill_cell(r, c, COL_BFS, inset)

    file_size = 54 + len(pixels)
    with open(path, 'wb') as f:
        f.write(struct.pack('<2sIHHI', b'BM', file_size, 0, 0, 54))
        f.write(struct.pack('<IiiHHIIiiII', 40, W, H, 1, 24, 0,
                            len(pixels), 2835, 2835, 0, 0))
        f.write(pixels)


def main():
    global OUT_PATH

    args = sys.argv[1:]
    draw_path = None
    if '--draw' in args:
        idx = args.index('--draw')
        if idx + 1 >= len(args):
            sys.stdout.write("ERROR 1 bad_header\n")
            return
        draw_path = args[idx + 1]
        args = args[:idx] + args[idx + 2:]

    if len(args) != 2:
        sys.stdout.write("ERROR 1 bad_header\n")
        return

    in_path, out_path = args[0], args[1]
    OUT_PATH = out_path

    try:
        with open(in_path, 'rb') as f:
            raw = f.read()
    except OSError:
        fail(1, 'bad_header')

    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        text = raw.decode('latin-1')

    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    total_lines = len(lines)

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

    grid = []
    width = None
    start = None
    exit_ = None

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
    sr, sc = start

    visited = [[False] * C for _ in range(R)]
    dfs_viewed = 0
    dfs_path = []
    dfs_found = False

    visited[sr][sc] = True
    dfs_viewed += 1

    if (sr, sc) == exit_:
        dfs_found = True
    else:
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
                    and grid[nr][nc] != WALL
                    and not visited[nr][nc]):
                visited[nr][nc] = True
                dfs_viewed += 1

                if (nr, nc) == exit_:
                    path = [d]
                    for _, _, _, mv in reversed(stack):
                        if mv is not None:
                            path.append(mv)
                    dfs_path = list(reversed(path))
                    dfs_found = True
                    break

                stack.append((nr, nc, 0, d))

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
                    and grid[nr][nc] != WALL
                    and not vis_b[nr][nc]):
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

    out = []
    if dfs_found:
        out.append(f"DFS {len(dfs_path)} {dfs_viewed} {''.join(dfs_path)}")
    else:
        out.append(f"DFS NO {dfs_viewed}")

    if bfs_found:
        out.append(f"BFS {len(bfs_path)} {bfs_viewed} {''.join(bfs_path)}")
    else:
        out.append(f"BFS NO {bfs_viewed}")

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')

    if draw_path is not None:
        write_bmp(draw_path, grid,
                  dfs_path if dfs_found else [],
                  bfs_path if bfs_found else [],
                  start, exit_, order)


if __name__ == '__main__':
    main()