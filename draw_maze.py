import argparse
from pathlib import Path
from maze import parse_maze, depth_first_search, breadth_first_search, DIRECTIONS

CELL = 16

def path_cells(start, path):
    cells = [start]
    r, c = start
    for move in path:
        dr, dc = DIRECTIONS[move]
        r += dr
        c += dc
        cells.append((r, c))
    return cells

def draw(grid, start, finish, path, output, label):
    rows = len(grid)
    cols = len(grid[0])
    width = cols * CELL
    height = rows * CELL
    marked = set(path_cells(start, path)) if path is not None else set()
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height + 28}" viewBox="0 0 {width} {height + 28}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="4" y="20" font-size="14" font-family="sans-serif">{label}</text>'
    ]
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            x = c * CELL
            y = r * CELL + 28
            fill = "#222222" if value == 4 else "#ffffff"
            if (r, c) in marked:
                fill = "#8bd3a8"
            if (r, c) == start:
                fill = "#2684ff"
            if (r, c) == finish:
                fill = "#ffb347"
            parts.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="{fill}" stroke="#bbbbbb" stroke-width="0.5"/>')
    parts.append("</svg>")
    Path(output).write_text("\n".join(parts), encoding="utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--prefix", default="personal")
    args = parser.parse_args()

    grid, start, finish, order = parse_maze(args.input)
    if isinstance(order, str) and order.startswith("ERROR "):
        raise SystemExit(order)

    d_len, d_seen, d_path = depth_first_search(grid, start, finish, order)
    b_len, b_seen, b_path = breadth_first_search(grid, start, finish, order)

    draw(grid, start, finish, d_path, args.prefix + "_dfs.svg", f"DFS: length={d_len}, viewed={d_seen}")
    draw(grid, start, finish, b_path, args.prefix + "_bfs.svg", f"BFS: length={b_len}, viewed={b_seen}")

if __name__ == "__main__":
    main()
