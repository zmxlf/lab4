from collections import deque
from pathlib import Path

DIRECTIONS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}

def parse_maze(path):
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return None, None, None, "ERROR 1 bad_header"

    header_index = None
    order = None

    for i, line in enumerate(lines):
        parts = line.split()
        if not parts:
            continue
        header_index = i
        if len(parts) != 2 or parts[0] != "ORDER" or len(parts[1]) != 4 or set(parts[1]) != set("UDLR"):
            return None, None, None, f"ERROR {i + 1} bad_header"
        order = parts[1]
        break

    if header_index is None:
        return None, None, None, f"ERROR {len(lines) + 1} bad_header"

    grid = []
    start = None
    finish = None
    width = None

    for i in range(header_index + 1, len(lines)):
        parts = lines[i].split()
        if not parts:
            continue
        try:
            row = [int(x) for x in parts]
        except ValueError:
            return None, None, None, f"ERROR {i + 1} bad_row"

        if any(x not in (2, 4, 9, 10) for x in row):
            return None, None, None, f"ERROR {i + 1} bad_row"

        if width is None:
            width = len(row)
        elif len(row) != width:
            return None, None, None, f"ERROR {i + 1} bad_row"

        r = len(grid)
        for c, value in enumerate(row):
            if value == 10:
                if start is not None:
                    return None, None, None, f"ERROR {i + 1} bad_markers"
                start = (r, c)
            elif value == 9:
                if finish is not None:
                    return None, None, None, f"ERROR {i + 1} bad_markers"
                finish = (r, c)
        grid.append(row)

    if start is None or finish is None:
        return None, None, None, f"ERROR {len(lines) + 1} bad_markers"

    return grid, start, finish, order

def neighbors(grid, cell, order):
    rows = len(grid)
    cols = len(grid[0])
    r, c = cell
    for direction in order:
        dr, dc = DIRECTIONS[direction]
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != 4:
            yield direction, (nr, nc)

def depth_first_search(grid, start, finish, order):
    visited = {start}
    viewed = 1
    stack = [[start, 0]]
    path = []

    while stack:
        cell, next_direction = stack[-1]
        if cell == finish:
            result = "".join(path)
            return len(result), viewed, result

        if next_direction == 4:
            stack.pop()
            if path:
                path.pop()
            continue

        stack[-1][1] += 1
        direction = order[next_direction]
        dr, dc = DIRECTIONS[direction]
        nr, nc = cell[0] + dr, cell[1] + dc

        if not (0 <= nr < len(grid) and 0 <= nc < len(grid[0])):
            continue
        if grid[nr][nc] == 4:
            continue

        nxt = (nr, nc)
        if nxt in visited:
            continue

        visited.add(nxt)
        viewed += 1
        path.append(direction)
        stack.append([nxt, 0])

    return None, viewed, None

def breadth_first_search(grid, start, finish, order):
    queue = deque([start])
    parent = {start: None}
    parent_move = {}
    viewed = 0

    while queue:
        cell = queue.popleft()
        viewed += 1

        if cell == finish:
            path = []
            current = finish
            while current != start:
                path.append(parent_move[current])
                current = parent[current]
            path.reverse()
            result = "".join(path)
            return len(result), viewed, result

        for direction, nxt in neighbors(grid, cell, order):
            if nxt in parent:
                continue
            parent[nxt] = cell
            parent_move[nxt] = direction
            queue.append(nxt)

    return None, viewed, None

def solve_file(input_path, output_path):
    grid, start, finish, order = parse_maze(input_path)
    if isinstance(order, str) and order.startswith("ERROR "):
        Path(output_path).write_text(order + "\n", encoding="utf-8")
        return 0

    dfs_length, dfs_viewed, dfs_path = depth_first_search(grid, start, finish, order)
    bfs_length, bfs_viewed, bfs_path = breadth_first_search(grid, start, finish, order)

    if dfs_path is None:
        dfs_line = f"DFS NO {dfs_viewed}"
    else:
        dfs_line = f"DFS {dfs_length} {dfs_viewed} {dfs_path}"

    if bfs_path is None:
        bfs_line = f"BFS NO {bfs_viewed}"
    else:
        bfs_line = f"BFS {bfs_length} {bfs_viewed} {bfs_path}"

    Path(output_path).write_text(dfs_line + "\n" + bfs_line + "\n", encoding="utf-8")
    return 0
