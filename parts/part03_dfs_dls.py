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
