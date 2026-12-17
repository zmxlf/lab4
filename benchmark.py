import argparse
import csv
import random
import statistics
import time
from pathlib import Path

from maze import parse_maze, depth_first_search, breadth_first_search


def measure(function, grid, start, finish, order, repeats):
    samples = []
    for _ in range(repeats):
        started = time.perf_counter()
        function(grid, start, finish, order)
        samples.append(time.perf_counter() - started)
    return statistics.median(samples)


def synthetic(size, seed=17):
    rng = random.Random(seed + size)
    grid = [[2 if rng.random() > 0.28 else 4 for _ in range(size)] for _ in range(size)]
    for row in range(size):
        grid[row][0] = 2
    for col in range(size):
        grid[size - 1][col] = 2
    grid[0][0] = 10
    grid[-1][-1] = 9
    return grid


def main():
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Замер времени DFS и BFS на файлах .in и .txt")
    parser.add_argument("directory", nargs="?", default="bench")
    parser.add_argument("--csv", default="benchmark.csv")
    parser.add_argument("--repeat", type=int, default=5)
    args = parser.parse_args()

    if args.repeat < 1:
        parser.error("--repeat должен быть не меньше 1")

    directory = Path(args.directory)
    if not directory.is_absolute():
        directory = script_dir / directory

    cases = []
    invalid = []

    if directory.is_dir():
        paths = sorted(set(directory.glob("*.in")) | set(directory.glob("*.txt")))
        for path in paths:
            grid, start, finish, order = parse_maze(path)
            if grid is not None:
                cases.append((path.stem, grid, start, finish, order))
            else:
                invalid.append((path.name, order))

    if invalid:
        print("Файлы пропущены: они не соответствуют входному формату лабораторной.")
        for name, reason in invalid:
            print(f"  {name}: {reason}")

    if not cases:
        print("В указанной папке не найдено корректных .in или .txt файлов.")
        print("Создаются временные тестовые лабиринты для замера.")
        for size in (8, 16, 32, 64, 128, 256, 512):
            grid = synthetic(size)
            cases.append((f"{size}x{size}", grid, (0, 0), (size - 1, size - 1), "DURL"))
    else:
        print(f"Для замеров найдено файлов: {len(cases)}")

    csv_path = Path(args.csv)
    if not csv_path.is_absolute():
        csv_path = script_dir / csv_path

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["case", "rows", "columns", "cells", "repeats", "dfs_seconds", "bfs_seconds"])
        for name, grid, start, finish, order in cases:
            dfs_time = measure(depth_first_search, grid, start, finish, order, args.repeat)
            bfs_time = measure(breadth_first_search, grid, start, finish, order, args.repeat)
            rows = len(grid)
            columns = len(grid[0])
            cells = rows * columns
            writer.writerow([
                name, rows, columns, cells, args.repeat,
                f"{dfs_time:.8f}", f"{bfs_time:.8f}"
            ])
            print(
                f"{name:>14} | {rows:>4}x{columns:<4} | {cells:>9} клеток | "
                f"DFS {dfs_time:.6f} с | BFS {bfs_time:.6f} с"
            )

    print(f"\nТаблица замеров сохранена: {csv_path}")


if __name__ == "__main__":
    main()
