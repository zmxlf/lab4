import sys
from maze import solve_file

def main():
    if len(sys.argv) != 3:
        return 2
    return solve_file(sys.argv[1], sys.argv[2])

if __name__ == "__main__":
    raise SystemExit(main())
