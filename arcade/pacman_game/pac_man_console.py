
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


# 4. GET NEIGHBORS

def neighbors(cell):

    result = []

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    for d in directions:

        new_cell = (
            cell[0] + d[0],
            cell[1] + d[1]
        )

        if is_open(new_cell):
            result.append(new_cell)

    return result


# 5. DISTANCE

def distance(a, b):

    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ====================================
# 6. BFS
# ====================================

def bfs(start, goal):

    queue = [[start]]
    visited = [start]

    while queue:

        path = queue.pop(0)
        current = path[-1]

        if current == goal:
            return path

        for cell in neighbors(current):

            if cell not in visited:

                visited.append(cell)
                queue.append(path + [cell])

    return [start]


# ====================================
# 7. DFS
# ====================================

def dfs(start, goal):

    stack = [[start]]
    visited = [start]

    while stack:

        path = stack.pop()
        current = path[-1]

        if current == goal:
            return path

        for cell in neighbors(current):

            if cell not in visited:

                visited.append(cell)
                stack.append(path + [cell])

    return [start]


# ====================================
# 8. DLS
# ====================================

def dls(start, goal):

    stack = [[start]]

    while stack:

        path = stack.pop()
        current = path[-1]

        depth = len(path) - 1

        if current == goal:
            return path

        if depth < LIMIT:

            for cell in neighbors(current):

                if cell not in path:

                    stack.append(path + [cell])

    return [start]


# ====================================
# 9. UCS
# ====================================

def ucs(start, goal):

    queue = [[0, [start]]]
    visited = []

    while queue:

        queue.sort()

        cost, path = queue.pop(0)

        current = path[-1]

        if current not in visited:

            visited.append(current)

            if current == goal:
                return path

            for cell in neighbors(current):

                if cell not in visited:

                    queue.append([cost + 1, path + [cell]])

    return [start]


# ====================================
# 10. GREEDY BEST FIRST
# ====================================

def greedy(start, goal):

    queue = [[distance(start, goal), [start]]]
    visited = []

    while queue:

        queue.sort()

        score, path = queue.pop(0)

        current = path[-1]

        if current not in visited:

            visited.append(current)

            if current == goal:
                return path

            for cell in neighbors(current):

                if cell not in visited:

                    h = distance(cell, goal)

                    queue.append([h, path + [cell]])

    return [start]


# ====================================
# 11. A*
# ====================================

def astar(start, goal):

    queue = [[distance(start, goal), 0, [start]]]
    visited = []

    while queue:

        queue.sort()

        f, g, path = queue.pop(0)

        current = path[-1]

        if current not in visited:

            visited.append(current)

            if current == goal:
                return path

            for cell in neighbors(current):

                if cell not in visited:

                    new_g = g + 1

                    h = distance(cell, goal)

                    new_f = new_g + h

                    queue.append([new_f, new_g, path + [cell]])

    return [start]


# ====================================
# 12. GHOSTS
# ====================================

# Change the algorithm name to test another one.
# Available: BFS, DFS, DLS, UCS, Greedy, A*

ghosts = [

    ["Blinky", (1, 11), "A*", "B"],

    ["Pinky", (9, 11), "BFS", "Y"],

    ["Inky", (5, 11), "UCS", "I"],

    ["Clyde", (7, 6), "Greedy", "C"]

]


# ====================================
# 13. PAC-MAN LOOK AHEAD
# ====================================

def ahead(number):

    cell = pac

    for i in range(number):

        new_cell = (
            cell[0] + last_dir[0],
            cell[1] + last_dir[1]
        )

        if not is_open(new_cell):
            break

        cell = new_cell

    return cell


# ====================================
# 14. GHOST TARGETS
# ====================================

def get_target(name, pos):

    # Blinky follows Pac-Man

    if name == "Blinky":
        return pac

    # Pinky goes 4 cells ahead

    elif name == "Pinky":

        target = ahead(4)

        if target == pos:
            return pac

        return target

    # Inky uses Pac-Man and Blinky

    elif name == "Inky":

        a = ahead(2)
        b = ghosts[0][1]

        target = (
            2 * a[0] - b[0],
            2 * a[1] - b[1]
        )

        if not is_open(target) or target == pos:
            return pac

        return target

    # Clyde chases or runs to corner

    elif name == "Clyde":

        if distance(pos, pac) > 6:
            return pac

        return CORNER


# ====================================
# 15. CHOOSE SEARCH ALGORITHM
# ====================================

def find_path(start, goal, algorithm):

    if algorithm == "BFS":
        return bfs(start, goal)

    elif algorithm == "DFS":
        return dfs(start, goal)

    elif algorithm == "DLS":
        return dls(start, goal)

    elif algorithm == "UCS":
        return ucs(start, goal)

    elif algorithm == "Greedy":
        return greedy(start, goal)

    elif algorithm == "A*":
        return astar(start, goal)

    return [start]


# ====================================
# 16. DRAW THE GAME
# ====================================

def draw():

    for r in range(ROWS):

        line = ""

        for c in range(COLS):

            cell = (r, c)

            ghost_letter = ""

            for ghost in ghosts:

                if ghost[1] == cell:
                    ghost_letter = ghost[3]

            if cell == pac:
                line += "P"

            elif ghost_letter != "":
                line += ghost_letter

            elif MAZE[r][c] == "#":
                line += "#"

            elif cell in dots:
                line += "."

            else:
                line += " "

        print(line)


# ====================================
# 17. CHECK COLLISION
# ====================================

def caught():

    for ghost in ghosts:

        if ghost[1] == pac:
            return True

    return False


# ====================================
# 18. GAME LOOP
# ====================================

moves = {
    "w": (-1, 0),
    "s": (1, 0),
    "a": (0, -1),
    "d": (0, 1)
}


while True:

    draw()

    print("Score:", score)

    key = input("Move W/A/S/D or Q: ").lower()

    if key == "q":
        print("Game ended!")
        break

    if key not in moves:
        print("Invalid move!")
        continue

    # Move Pac-Man

    new_cell = (
        pac[0] + moves[key][0],
        pac[1] + moves[key][1]
    )

    if is_open(new_cell):
        pac = new_cell
        last_dir = moves[key]

    # Collect dots

    if pac in dots:

        dots.remove(pac)
        score = score + 1

    if caught():

        print("GAME OVER!")
        break

    # Move ghosts every 2 turns

    turn = turn + 1

    if turn % 2 == 0:

        for ghost in ghosts:

            name = ghost[0]
            position = ghost[1]
            algorithm = ghost[2]

            target = get_target(name, position)

            path = find_path(position, target, algorithm)

            # Move one step

            if len(path) > 1:

                ghost[1] = path[1]

            if caught():
                break

    # Check losing

    if caught():

        draw()
        print("GAME OVER!")
        print("Score:", score)
        break

    # Check winning

    if len(dots) == 0:

        draw()
        print("YOU WIN!")
        print("Score:", score)
        break
