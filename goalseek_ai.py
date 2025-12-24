import pygame
import random
import heapq

# --- Settings ---
WIDTH = 600
GRID_SIZE = 10
CELL_SIZE = WIDTH // GRID_SIZE
FPS = 5

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 120, 215)
GOLD = (255, 200, 0)
GRAY = (180, 180, 180)
GREEN = (100, 220, 100)
PURPLE = (128, 0, 128)
RED = (255, 0, 0)

pygame.init()
win = pygame.display.set_mode((WIDTH, WIDTH))
pygame.display.set_caption("Treasure Hunt - A* AI (Simple)")
clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 24)
goal_font = pygame.font.SysFont(None, 20, bold=True)

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def create_grid(prob=0.2):
    grid = []
    for r in range(GRID_SIZE):
        row = []
        for c in range(GRID_SIZE):
            row.append(1 if random.random() < prob else 0)
        grid.append(row)
    grid[0][0] = 0
    return grid


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid, start, goal):
    start_t, goal_t = tuple(start), tuple(goal)
    open_heap = []
    heapq.heappush(open_heap, (0, start_t))
    came_from = {}
    g_score = {start_t: 0}

    while open_heap:
        _, current = heapq.heappop(open_heap)

        if current == goal_t:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path

        for dr, dc in DIRS:
            nr, nc = current[0] + dr, current[1] + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE and grid[nr][nc] == 0:
                neighbor = (nr, nc)
                new_g = g_score[current] + 1
                if neighbor not in g_score or new_g < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = new_g
                    f = new_g + heuristic(neighbor, goal_t)
                    heapq.heappush(open_heap, (f, neighbor))
    return None


def generate_goal(grid, start):
    while True:
        goal = [random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1)]
        if grid[goal[0]][goal[1]] == 0 and goal != start:
            if astar(grid, start, goal):
                return goal


def generate_enemy(grid, player, goal):
    while True:
        enemy = [random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1)]
        if grid[enemy[0]][enemy[1]] == 0 and enemy != player and enemy != goal:
            return enemy


def draw(grid, player, goal, path, enemy, message="", msg_color=BLACK):
    win.fill(WHITE)

    # Grid
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(win, GRAY if grid[r][c] else WHITE, rect)
            pygame.draw.rect(win, BLACK, rect, 1)

    # Path
    if path:
        for r, c in path:
            pygame.draw.rect(
                win, GREEN,
                (c * CELL_SIZE + 4, r * CELL_SIZE + 4, CELL_SIZE - 8, CELL_SIZE - 8)
            )

    # Player
    pygame.draw.rect(
        win, BLUE,
        (player[1] * CELL_SIZE + 4, player[0] * CELL_SIZE + 4, CELL_SIZE - 8, CELL_SIZE - 8)
    )

    # Goal (Yellow + label)
    goal_rect = pygame.Rect(
        goal[1] * CELL_SIZE + 4,
        goal[0] * CELL_SIZE + 4,
        CELL_SIZE - 8,
        CELL_SIZE - 8
    )
    pygame.draw.rect(win, GOLD, goal_rect)

    goal_text = goal_font.render("GOAL", True, BLACK)
    win.blit(
        goal_text,
        (
            goal_rect.centerx - goal_text.get_width() // 2,
            goal_rect.centery - goal_text.get_height() // 2
        )
    )

    # Enemy
    pygame.draw.rect(
        win, RED,
        (enemy[1] * CELL_SIZE + 6, enemy[0] * CELL_SIZE + 6, CELL_SIZE - 12, CELL_SIZE - 12)
    )

    info = font.render("Arrow keys=Move | A=Auto (A*) | R=Reset", True, BLACK)
    win.blit(info, (8, WIDTH - 28))

    if message:
        msg = font.render(message, True, msg_color)
        win.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 10))

    pygame.display.update()


def main():
    grid = create_grid()
    player = [0, 0]
    goal = generate_goal(grid, player)
    enemy = generate_enemy(grid, player, goal)

    path = None
    auto_mode = False
    auto_step = 0
    game_over = False
    message = ""
    message_color = BLACK
    enemy_delay = 0

    running = True
    while running:
        clock.tick(FPS)

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False

            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:
                    grid = create_grid()
                    player = [0, 0]
                    goal = generate_goal(grid, player)
                    enemy = generate_enemy(grid, player, goal)
                    path = None
                    auto_mode = False
                    game_over = False
                    message = ""

                elif not game_over:
                    if ev.key == pygame.K_a:
                        path = astar(grid, player, goal)
                        if path:
                            auto_mode = True
                            auto_step = 0
                        else:
                            message = "No path found!"

                    elif ev.key == pygame.K_UP and player[0] > 0 and grid[player[0] - 1][player[1]] == 0:
                        player[0] -= 1
                    elif ev.key == pygame.K_DOWN and player[0] < GRID_SIZE - 1 and grid[player[0] + 1][player[1]] == 0:
                        player[0] += 1
                    elif ev.key == pygame.K_LEFT and player[1] > 0 and grid[player[0]][player[1] - 1] == 0:
                        player[1] -= 1
                    elif ev.key == pygame.K_RIGHT and player[1] < GRID_SIZE - 1 and grid[player[0]][player[1] + 1] == 0:
                        player[1] += 1

        if not game_over:
            if auto_mode and path:
                if auto_step < len(path):
                    player[:] = path[auto_step]
                    auto_step += 1
                else:
                    auto_mode = False
                    path = None

            enemy_delay += 1
            if enemy_delay >= 2:
                enemy_path = astar(grid, enemy, player)
                if enemy_path:
                    enemy[:] = enemy_path[0]
                enemy_delay = 0

        if player == goal:
            game_over = True
            message = "You WIN! Treasure Found!"
            message_color = PURPLE
        elif enemy == player:
            game_over = True
            message = "You LOSE! Enemy Caught You!"
            message_color = RED


        draw(grid, player, goal, path, enemy, message, message_color)


    pygame.quit()


if __name__ == "__main__":
    main()