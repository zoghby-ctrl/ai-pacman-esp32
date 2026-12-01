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
