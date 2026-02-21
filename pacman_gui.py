import pygame
import random
import sys
from typing import List, Tuple, Set

# Initialize Pygame
pygame.init()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
BLUE = (173, 216, 230)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
PURPLE = (147, 51, 234)
LIGHT_GREEN = (144, 238, 144)
ORANGE = (255, 165, 0)

# Direction mapping
DIRECTIONS = {
    1: (-1, 0),  # Up
    2: (0, 1),   # Right
    3: (1, 0),   # Down
    4: (0, -1)   # Left
}


def create_random_environment(rows:  int, cols: int):
    """Create a random environment with walls, agent, and food"""
    env = [['-' for _ in range(cols)] for _ in range(rows)]

    # Set borders as walls
    for i in range(rows):
        env[i][0] = '*'
        env[i][cols - 1] = '*'
    for j in range(cols):
        env[0][j] = '*'
        env[rows - 1][j] = '*'

    # Add random walls
    empty_cells = []
    for i in range(1, rows - 1):
        for j in range(1, cols - 1):
            empty_cells.append((i, j))

    num_walls = max(1, len(empty_cells) // 5)
    wall_positions = random. sample(empty_cells, min(num_walls, len(empty_cells)))

    for i, j in wall_positions:
        env[i][j] = '*'

    empty_cells = [cell for cell in empty_cells if cell not in wall_positions]

    if len(empty_cells) < 2:
        for i in range(1, min(3, rows - 1)):
            for j in range(1, min(3, cols - 1)):
                env[i][j] = '-'
                if (i, j) not in empty_cells:
                    empty_cells.append((i, j))

    agent_pos = random.choice(empty_cells)
    empty_cells.remove(agent_pos)
    food_pos = random. choice(empty_cells)

    env[agent_pos[0]][agent_pos[1]] = 'a'
    env[food_pos[0]][food_pos[1]] = 'f'

    return env, agent_pos, food_pos


def get_neighbors(pos, grid, rows, cols):
    """Get valid neighboring positions"""
    neighbors = []
    for action, move in DIRECTIONS.items():
        new_i = pos[0] + move[0]
        new_j = pos[1] + move[1]
        if 0 <= new_i < rows and 0 <= new_j < cols and grid[new_i][new_j] != '*':
            neighbors. append((action, (new_i, new_j)))
    return neighbors


def dfs_goal_on_generation(start_pos, goal_pos, grid, rows, cols):
    """DFS with goal test when GENERATING nodes"""
    stack = [(start_pos, [])]
    visited = set()
    exploration_order = []

    while stack:
        pos, actions = stack.pop()

        if pos in visited:
            continue

        visited.add(pos)
        exploration_order.append(pos)

        neighbors = get_neighbors(pos, grid, rows, cols)

        for action, new_pos in neighbors:
            if new_pos not in visited:
                new_actions = actions + [action]

                # GOAL TEST ON GENERATION
                if new_pos == goal_pos:
                    exploration_order.append(new_pos)
                    return new_actions, visited, exploration_order

                stack.append((new_pos, new_actions))

    return [], visited, exploration_order


def dfs_goal_on_expansion(start_pos, goal_pos, grid, rows, cols):
    """DFS with goal test when EXPANDING nodes"""
    stack = [(start_pos, [])]
    visited = set()
    exploration_order = []

    while stack:
        pos, actions = stack. pop()

        if pos in visited:
            continue

        visited.add(pos)
        exploration_order.append(pos)

        # GOAL TEST ON EXPANSION
        if pos == goal_pos:
            return actions, visited, exploration_order

        neighbors = get_neighbors(pos, grid, rows, cols)

        for action, new_pos in reversed(neighbors):
            if new_pos not in visited:
                stack.append((new_pos, actions + [action]))

    return [], visited, exploration_order


class PacManGame:
    def __init__(self):
        self. CELL_SIZE = 40
        self. PADDING = 20
        self.rows = 10
        self.cols = 12

        self.clock = pygame.time. Clock()

        # Fonts
        self.font = pygame.font.SysFont('arial', 20)
        self.title_font = pygame. font.SysFont('arial', 28, bold=True)
        self.small_font = pygame.font.SysFont('arial', 16)

        # Game state
        self. grid = None
        self.start_pos = None
        self.current_pos = None
        self.food_pos = None
        self.path = []
        self.path_positions = []
        self.current_step = 0
        self.visited = set()
        self.is_playing = False
        self. dfs_mode = 'generation'
        self.speed = 5

        # Settings state
        self.show_settings = False
        self.settings_rows = "10"
        self.settings_cols = "12"
        self.settings_speed = "5"
        self.active_field = None  # 'rows', 'cols', or 'speed'

        # Setup
        self.setup_screen()
        self.create_new_map()

    def setup_screen(self):
        grid_width = self. cols * self. CELL_SIZE
        grid_height = self.rows * self. CELL_SIZE

        self. SCREEN_WIDTH = max(grid_width + self.PADDING * 2, 550)
        self.SCREEN_HEIGHT = grid_height + 200

        self.screen = pygame.display. set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Pac-Man DFS Pathfinding")

        # Define button rectangles
        btn_y = grid_height + self.PADDING + 25
        btn_h = 35
        btn_w = 95
        gap = 8

        x = self.PADDING
        self.btn_new_map = pygame. Rect(x, btn_y, btn_w, btn_h)
        x += btn_w + gap
        self. btn_find_path = pygame.Rect(x, btn_y, btn_w, btn_h)
        x += btn_w + gap
        self. btn_play = pygame.Rect(x, btn_y, btn_w, btn_h)
        x += btn_w + gap
        self.btn_reset = pygame.Rect(x, btn_y, btn_w, btn_h)
        x += btn_w + gap
        self.btn_settings = pygame. Rect(x, btn_y, btn_w, btn_h)

        # Second row
        btn_y2 = btn_y + btn_h + gap
        self.btn_mode = pygame.Rect(self.PADDING, btn_y2, 180, btn_h)
        self.btn_compare = pygame.Rect(self.PADDING + 188, btn_y2, 140, btn_h)

    def create_new_map(self):
        self.grid, self.start_pos, self.food_pos = create_random_environment(self. rows, self.cols)
        self.current_pos = self. start_pos
        self.path = []
        self.path_positions = []
        self.current_step = 0
        self.visited = set()
        self.is_playing = False

    def compute_path_positions(self):
        self.path_positions = [self.start_pos]
        current = self.start_pos
        for action in self.path:
            move = DIRECTIONS[action]
            current = (current[0] + move[0], current[1] + move[1])
            self.path_positions. append(current)

    def find_path(self):
        if self.dfs_mode == 'generation':
            self. path, _, _ = dfs_goal_on_generation(
                self.start_pos, self.food_pos, self. grid, self.rows, self.cols)
        else:
            self. path, _, _ = dfs_goal_on_expansion(
                self.start_pos, self.food_pos, self. grid, self.rows, self.cols)

        self.compute_path_positions()
        self.current_step = 0
        self.current_pos = self. start_pos
        self.visited = set()

        print(f"\nDFS Mode: {self.dfs_mode. upper()}")
        print(f"Path:  {self.path} ({len(self.path)} steps)")

    def reset_animation(self):
        self.current_step = 0
        self.current_pos = self. start_pos
        self.visited = set()
        self.is_playing = False

    def toggle_mode(self):
        self.dfs_mode = 'expansion' if self. dfs_mode == 'generation' else 'generation'
        self.path = []
        self.path_positions = []
        self. current_step = 0

    def compare_modes(self):
        path_gen, _, exp_gen = dfs_goal_on_generation(
            self.start_pos, self.food_pos, self.grid, self.rows, self.cols)
        path_exp, _, exp_exp = dfs_goal_on_expansion(
            self.start_pos, self.food_pos, self. grid, self.rows, self.cols)

        print(f"\n{'=' * 50}")
        print("COMPARISON:")
        print(f"Generation: {len(path_gen)} steps, explored {len(exp_gen)} nodes")
        print(f"Expansion:   {len(path_exp)} steps, explored {len(exp_exp)} nodes")
        print(f"Same path: {path_gen == path_exp}")
        print(f"{'=' * 50}\n")

    def open_settings(self):
        print("Opening settings...")  # Debug
        self.show_settings = True
        self.settings_rows = str(self.rows)
        self.settings_cols = str(self.cols)
        self.settings_speed = str(self.speed)
        self.active_field = None

    def close_settings(self):
        print("Closing settings...")  # Debug
        self. show_settings = False
        self.active_field = None

    def apply_settings(self):
        print("Applying settings...")  # Debug
        try:
            new_rows = max(3, min(20, int(self.settings_rows)))
            new_cols = max(4, min(25, int(self. settings_cols)))
            new_speed = max(1, min(10, int(self.settings_speed)))

            changed = (self.rows != new_rows or self.cols != new_cols)

            self.rows = new_rows
            self. cols = new_cols
            self.speed = new_speed

            if changed:
                self.setup_screen()
                self.create_new_map()

            print(f"Applied:  {self.rows}x{self.cols}, speed={self.speed}")
        except ValueError:
            print("Invalid values")

        self.close_settings()

    def draw_button(self, rect, text, color):
        mouse_pos = pygame. mouse.get_pos()
        is_hover = rect.collidepoint(mouse_pos)

        draw_color = tuple(min(c + 40, 255) for c in color) if is_hover else color
        pygame.draw.rect(self.screen, draw_color, rect, border_radius=6)
        pygame.draw. rect(self.screen, BLACK, rect, 2, border_radius=6)

        text_surf = self.font. render(text, True, WHITE)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

    def draw_settings_panel(self):
        # Darken background
        overlay = pygame.Surface((self.SCREEN_WIDTH, self. SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Panel
        pw, ph = 320, 280
        px = (self.SCREEN_WIDTH - pw) // 2
        py = (self. SCREEN_HEIGHT - ph) // 2

        pygame.draw.rect(self.screen, WHITE, (px, py, pw, ph), border_radius=10)
        pygame.draw.rect(self. screen, BLACK, (px, py, pw, ph), 3, border_radius=10)

        # Title
        title = self.title_font.render("Settings", True, BLACK)
        self.screen.blit(title, (px + pw // 2 - title.get_width() // 2, py + 15))

        # Input fields
        fields = [
            ("Rows (3-20):", "rows", self.settings_rows),
            ("Cols (4-25):", "cols", self.settings_cols),
            ("Speed (1-10):", "speed", self. settings_speed),
        ]

        self.field_rects = {}
        y = py + 60

        for label, key, value in fields:
            # Label
            lbl = self.font.render(label, True, BLACK)
            self.screen. blit(lbl, (px + 20, y + 5))

            # Input box
            input_rect = pygame.Rect(px + 160, y, 120, 32)
            self.field_rects[key] = input_rect

            bg = LIGHT_GREEN if self.active_field == key else WHITE
            pygame.draw.rect(self. screen, bg, input_rect, border_radius=4)
            pygame. draw.rect(self.screen, BLACK, input_rect, 2, border_radius=4)

            val_text = self.font. render(value, True, BLACK)
            self.screen.blit(val_text, (input_rect.x + 8, input_rect. y + 5))

            y += 50

        # Apply button
        self. apply_rect = pygame.Rect(px + 30, py + ph - 60, 110, 38)
        pygame.draw.rect(self.screen, GREEN, self.apply_rect, border_radius=6)
        pygame.draw.rect(self.screen, BLACK, self.apply_rect, 2, border_radius=6)
        apply_txt = self.font. render("Apply", True, WHITE)
        self.screen.blit(apply_txt, (self.apply_rect.centerx - apply_txt.get_width() // 2,
                                     self.apply_rect.centery - apply_txt.get_height() // 2))

        # Close button
        self.close_rect = pygame.Rect(px + pw - 140, py + ph - 60, 110, 38)
        pygame.draw. rect(self.screen, RED, self. close_rect, border_radius=6)
        pygame.draw.rect(self. screen, BLACK, self.close_rect, 2, border_radius=6)
        close_txt = self.font.render("Close", True, WHITE)
        self.screen.blit(close_txt, (self.close_rect.centerx - close_txt.get_width() // 2,
                                     self.close_rect.centery - close_txt.get_height() // 2))

    def handle_settings_click(self, pos):
        # Check input fields
        for key, rect in self.field_rects.items():
            if rect. collidepoint(pos):
                self. active_field = key
                print(f"Active field: {key}")  # Debug
                return

        # Check apply
        if self.apply_rect.collidepoint(pos):
            self.apply_settings()
            return

        # Check close
        if self. close_rect.collidepoint(pos):
            self.close_settings()
            return

        # Click outside fields clears active
        self.active_field = None

    def handle_settings_key(self, event):
        if self.active_field is None:
            return

        if event.key == pygame.K_BACKSPACE:
            if self.active_field == 'rows':
                self.settings_rows = self.settings_rows[:-1]
            elif self.active_field == 'cols':
                self. settings_cols = self.settings_cols[:-1]
            elif self.active_field == 'speed':
                self. settings_speed = self.settings_speed[:-1]
        elif event.key == pygame.K_RETURN:
            self.active_field = None
        elif event.key == pygame.K_TAB:
            keys = ['rows', 'cols', 'speed']
            idx = keys.index(self.active_field)
            self.active_field = keys[(idx + 1) % 3]
        elif event.unicode.isdigit():
            if self.active_field == 'rows' and len(self.settings_rows) < 2:
                self. settings_rows += event.unicode
            elif self.active_field == 'cols' and len(self. settings_cols) < 2:
                self.settings_cols += event.unicode
            elif self.active_field == 'speed' and len(self.settings_speed) < 2:
                self.settings_speed += event. unicode

    def update(self):
        if self. is_playing and self.current_step < len(self. path):
            action = self.path[self.current_step]
            move = DIRECTIONS[action]
            new_pos = (self.current_pos[0] + move[0], self.current_pos[1] + move[1])

            if (0 <= new_pos[0] < self.rows and 0 <= new_pos[1] < self.cols and
                    self.grid[new_pos[0]][new_pos[1]] != '*'):
                self. current_pos = new_pos
                self.visited.add(new_pos)
                self.current_step += 1

                if self.current_pos == self.food_pos:
                    self.is_playing = False
                    print("Food reached!")

    def draw_grid(self):
        for i in range(self. rows):
            for j in range(self.cols):
                x = self.PADDING + j * self.CELL_SIZE
                y = self.PADDING + i * self.CELL_SIZE

                # Cell color
                if self.grid[i][j] == '*':
                    color = DARK_GRAY
                elif (i, j) in self.path_positions:
                    color = LIGHT_GREEN
                elif (i, j) in self.visited:
                    color = BLUE
                else:
                    color = WHITE

                pygame.draw.rect(self.screen, color, (x, y, self.CELL_SIZE, self. CELL_SIZE))
                pygame.draw. rect(self.screen, BLACK, (x, y, self. CELL_SIZE, self.CELL_SIZE), 1)

                # Path dots
                if (i, j) in self.path_positions and (i, j) != self.start_pos and (i, j) != self.food_pos:
                    pygame.draw. circle(self.screen, ORANGE,
                                       (x + self. CELL_SIZE // 2, y + self. CELL_SIZE // 2), 5)

                # Start marker
                if (i, j) == self.start_pos:
                    pygame. draw.rect(self.screen, GREEN,
                                     (x + 4, y + 4, self.CELL_SIZE - 8, self.CELL_SIZE - 8), 3)

                # Pac-Man
                if (i, j) == self.current_pos:
                    pygame.draw. circle(self.screen, YELLOW,
                                       (x + self.CELL_SIZE // 2, y + self. CELL_SIZE // 2),
                                       self.CELL_SIZE // 3)
                    pygame.draw.circle(self. screen, BLACK,
                                       (x + self. CELL_SIZE // 2, y + self.CELL_SIZE // 2),
                                       self.CELL_SIZE // 3, 2)

                # Food
                if (i, j) == self.food_pos:
                    pygame.draw.circle(self.screen, RED,
                                       (x + self. CELL_SIZE // 2, y + self.CELL_SIZE // 2),
                                       self.CELL_SIZE // 4)

    def draw(self):
        self.screen.fill(WHITE)

        # Title
        title = self.title_font. render("Pac-Man DFS Pathfinding", True, BLACK)
        self.screen.blit(title, (self.SCREEN_WIDTH // 2 - title.get_width() // 2, 2))

        # Grid
        self.draw_grid()

        # Buttons
        self.draw_button(self.btn_new_map, "New Map", PURPLE)
        self.draw_button(self.btn_find_path, "Find Path", BLUE)
        play_text = "Pause" if self. is_playing else "Play"
        self.draw_button(self. btn_play, play_text, GREEN)
        self.draw_button(self. btn_reset, "Reset", RED)
        self.draw_button(self.btn_settings, "Settings", GRAY)

        mode_text = f"Mode: {self.dfs_mode}"
        self.draw_button(self.btn_mode, mode_text, DARK_GRAY)
        self.draw_button(self.btn_compare, "Compare", ORANGE)

        # Stats
        stats_y = self.rows * self.CELL_SIZE + self.PADDING + 105
        stats = f"Step: {self.current_step}/{len(self.path)}  |  Path: {len(self.path)}  |  Speed: {self.speed}"
        stats_text = self.small_font.render(stats, True, BLACK)
        self.screen.blit(stats_text, (self.PADDING, stats_y))

        # Settings panel on top
        if self.show_settings:
            self. draw_settings_panel()

        pygame.display.flip()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.show_settings:
                    self.close_settings()
            elif self.show_settings:
                self.handle_settings_key(event)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse. get_pos()
            print(f"Click at {pos}, show_settings={self. show_settings}")  # Debug

            if self.show_settings:
                self.handle_settings_click(pos)
                return

            # Check buttons
            if self. btn_new_map.collidepoint(pos):
                print("New Map clicked")
                self.create_new_map()
            elif self.btn_find_path.collidepoint(pos):
                print("Find Path clicked")
                self.find_path()
            elif self.btn_play. collidepoint(pos):
                print("Play clicked")
                if self.path:
                    self.is_playing = not self.is_playing
            elif self.btn_reset.collidepoint(pos):
                print("Reset clicked")
                self.reset_animation()
            elif self.btn_settings.collidepoint(pos):
                print("Settings clicked")
                self.open_settings()
            elif self.btn_mode.collidepoint(pos):
                print("Mode clicked")
                self.toggle_mode()
            elif self.btn_compare.collidepoint(pos):
                print("Compare clicked")
                self.compare_modes()

    def run(self):
        running = True
        frame_count = 0

        while running:
            for event in pygame. event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_event(event)

            frame_count += 1
            if frame_count >= 60 // max(1, self.speed):
                self. update()
                frame_count = 0

            self.draw()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


def main():
    game = PacManGame()
    game.run()


if __name__ == "__main__":
    main()