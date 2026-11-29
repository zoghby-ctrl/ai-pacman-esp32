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


ghosts = [

    ["Blinky", (1, 11), "A*", "B"],

    ["Pinky", (9, 11), "BFS", "Y"],

    ["Inky", (5, 11), "UCS", "I"],

    ["Clyde", (7, 6), "Greedy", "C"]

]