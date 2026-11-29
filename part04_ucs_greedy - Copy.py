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
