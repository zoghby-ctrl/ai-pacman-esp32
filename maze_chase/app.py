"""Pygame presentation and input loop."""

from time import monotonic

import pygame

from .controller import Controller
from .game import Game, Phase
from .maze import COMPARISON_MAZE, GAME_MAZE

BG = "#121624"
PANEL = "#1b2133"
TEXT = "#f2f3f8"
MUTED = "#b3bed4"
WALL = "#385080"
COST = "#53436b"
GOLD = "#ffcc59"
GHOST = "#b389f4"
ACCENTS = ("#ff827f", "#73b7ff", "#ed9ce8", "#73d9a0")
MOVEMENT = {
    pygame.K_UP: "U", pygame.K_w: "U", pygame.K_RIGHT: "R", pygame.K_d: "R",
    pygame.K_DOWN: "D", pygame.K_s: "D", pygame.K_LEFT: "L", pygame.K_a: "L",
}
SIZE = (960, 548)


def draw_maze(screen, maze, origin, cell_size, pellets=(), result=None, player=None, ghost=None):
    left, top = origin
    path = set(result.path) if result else set()
    for y, row in enumerate(maze.rows):
        for x, symbol in enumerate(row):
            rect = pygame.Rect(left + x * cell_size, top + y * cell_size, cell_size, cell_size)
            if symbol == "#":
                pygame.draw.rect(screen, WALL, rect.inflate(-2, -2), border_radius=5)
                continue
            pygame.draw.rect(screen, COST if symbol == "~" else PANEL, rect.inflate(-2, -2))
            if (x, y) in path:
                pygame.draw.rect(screen, "#75a5bd", rect.inflate(-5, -5), 2, border_radius=4)
            if (x, y) in pellets:
                pygame.draw.circle(screen, "#e5d9b8", rect.center, 3)
            if (x, y) == player:
                pygame.draw.circle(screen, GOLD, rect.center, cell_size // 3)
                pygame.draw.circle(screen, BG, (rect.centerx + 4, rect.centery - 4), 2)
            if (x, y) == ghost:
                pygame.draw.rect(screen, GHOST, rect.inflate(-cell_size // 3, -cell_size // 3),
                                 border_radius=cell_size // 5)
                for eye_x in (rect.centerx - 3, rect.centerx + 4):
                    pygame.draw.circle(screen, BG, (eye_x, rect.centery - 2), 2)


def draw(screen, fonts, game, controller, samples, comparing):
    screen.fill(BG)
    small, normal, heading = fonts

    def label(value, x, y, font=normal, color=TEXT):
        screen.blit(font.render(value, True, color), (x, y))

    label("AI Maze Chase", 22, 12, heading)
    pygame.draw.rect(screen, PANEL, (650, 57, 288, 466), border_radius=12)
    label(controller.status, 667, 76, small, MUTED)
    accent = ACCENTS[game.algorithm_index]
    label(game.algorithm, 667, 115, heading, accent)
    label(f"DLS limit {game.depth_limit} edges", 667, 158, small, MUTED)

    if comparing:
        result = samples[game.algorithm]
        label("Weighted search comparison", 22, 62)
        draw_maze(screen, COMPARISON_MAZE, (22, 105), 48, result=result,
                  player=COMPARISON_MAZE.marker("P"), ghost=COMPARISON_MAZE.marker("G"))
        label("Violet tile costs 7 to enter", 22, 312, small, MUTED)
        label("Every other move costs 1", 22, 337, small, MUTED)
        label("Algorithm", 294, 110, small, MUTED)
        label("Expanded    Steps    Cost", 414, 110, small, MUTED)
        for index, (name, sample) in enumerate(samples.items()):
            y = 145 + index * 42
            selected = name == game.algorithm
            if selected:
                pygame.draw.rect(screen, PANEL, (284, y - 6, 347, 38), border_radius=5)
            label(name, 295, y, color=ACCENTS[index])
            label(str(sample.expanded), 433, y)
            label(str(sample.steps) if sample.steps is not None else "—", 500, y)
            label(str(sample.cost) if sample.cost is not None else "—", 559, y)
        label("Fixed start and goal for each search", 294, 324, small, MUTED)
    else:
        result = game.result
        draw_maze(screen, GAME_MAZE, (22, 57), 32, game.pellets, result, game.player, game.ghost)
        label(f"{game.phase.value}   ·   Score {game.score}   ·   Lives {game.lives}", 22, 491)

    if result is None:
        metrics = ("Expanded  —", "Steps  —", "Cost  —", "Search  —")
    else:
        steps = result.steps if result.steps is not None else "no path"
        cost = result.cost if result.cost is not None else "—"
        metrics = (f"Expanded  {result.expanded}", f"Steps  {steps}", f"Cost  {cost}",
                   f"Search  {result.elapsed_ns / 1000:.1f} µs")
    for index, metric in enumerate(metrics):
        label(metric, 667, 200 + index * 31)
    label("Arrows / WASD · Move", 667, 350, small, MUTED)
    label("Space · Start / pause / replay", 667, 374, small, MUTED)
    label("Tab · Select search", 667, 398, small, MUTED)
    label("F1 · Return to game" if comparing else "F1 · Compare searches", 667, 422, small, MUTED)
    label("Esc · Quit", 667, 446, small, MUTED)
    pygame.display.flip()


def run(port, depth_limit, samples):
    pygame.display.init()
    pygame.font.init()
    screen = pygame.display.set_mode(SIZE)
    pygame.display.set_caption("AI Maze Chase · ESP32")
    fonts = tuple(pygame.font.Font(None, size) for size in (21, 28, 40))
    clock = pygame.time.Clock()
    game = Game(depth_limit)
    controller = Controller(port)
    held_keys = []
    comparing = False
    next_tick = 0.0

    try:
        while True:
            now = monotonic()
            controls = controller.poll(now)
            starts, selects = controls.starts, controls.selects
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.WINDOWFOCUSLOST:
                    held_keys.clear()
                if event.type == pygame.KEYUP and event.key in held_keys:
                    held_keys.remove(event.key)
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key in MOVEMENT and event.key not in held_keys:
                    held_keys.append(event.key)
                elif event.key == pygame.K_SPACE:
                    starts += 1
                elif event.key == pygame.K_TAB:
                    selects += 1
                elif event.key == pygame.K_F1:
                    comparing = not comparing
                    if comparing and game.phase is Phase.PLAYING:
                        game.start_pause()

            game.select_algorithm(selects)
            if not comparing:
                for _ in range(starts):
                    game.start_pause()

            feedback = None
            if not comparing and game.phase is Phase.PLAYING and now >= next_tick:
                direction = MOVEMENT[held_keys[-1]] if held_keys else controls.direction
                feedback = game.tick(direction)
                next_tick = now + 0.16
            controller.feedback(now, game.algorithm_index, game.phase is Phase.PLAYING, feedback)
            draw(screen, fonts, game, controller, samples, comparing)
            clock.tick(60)
    finally:
        controller.close()
        pygame.quit()
