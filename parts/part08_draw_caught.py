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
