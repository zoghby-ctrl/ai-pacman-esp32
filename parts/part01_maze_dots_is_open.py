# ====================================
# PAC-MAN AI GAME
# ====================================

# W = Up, S = Down, A = Left, D = Right


# 1. MAZE

# Same maze as the website: # = wall, . = dot. You can draw any shape you like here,
# as long as every row has the same length.
MAZE = [
    "#############",
    "#.....#.....#",
    "#.###.#.###.#",
    "#...........#",
    "#.##.###.##.#",
    "#.....#.....#",
    "#.##.###.##.#",
    "#...........#",
    "#.###.#.###.#",
    "#.....#.....#",
    "#############"
]

# The size is read from the maze, so changing MAZE needs no other edits
# (just make sure the start positions below are open cells, not walls).
ROWS = len(MAZE)
COLS = len(MAZE[0])

pac = (1, 1)
last_dir = (0, 0)

CORNER = (9, 1)
LIMIT = 40

score = 0
turn = 0


# 2. DOTS

dots = []

for r in range(ROWS):
    for c in range(COLS):

        if MAZE[r][c] == ".":
            dots.append((r, c))

dots.remove(pac)


# 3. CHECK WALLS

def is_open(cell):

    r = cell[0]
    c = cell[1]

    if r < 0 or r >= ROWS or c < 0 or c >= COLS:
        return False

    if MAZE[r][c] == "#":
        return False

    return True
