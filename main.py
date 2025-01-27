import csv
import dataclasses
from enum import Enum, IntEnum
import json
import pprint

import pygame


class GameOfLifeState(IntEnum):
    ALIVE = 1
    DEAD = 2


class Direction(Enum):
    N = 1
    S = 2
    W = 3
    E = 4
    NW = 5
    NE = 6
    SW = 7
    SE = 8


class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y

        self.neighbour_nb = 0
        self.state = GameOfLifeState.DEAD


@dataclasses.dataclass
class Statistics:
    alive_quantity: int = 0
    dead_quantity: int = 0

class StatisticsManager:
    def __init__(self):
        self.cycle = 0

    def compute(self, grid):
        stats = Statistics()
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                match grid[y][x].state:
                    case GameOfLifeState.ALIVE:
                        stats.alive_quantity += 1
                    case GameOfLifeState.DEAD:
                        stats.dead_quantity += 1

        return stats

    def serialize(self, filename, grid):
        # Reset cycle counter.
        self.cycle = 0

        with open(filename, "w", newline="") as f:
            fieldnames = [field for field in dataclasses.asdict(Statistics()).keys()]
            writer = csv.DictWriter(f, fieldnames=fieldnames + ["cycle"])

            writer.writeheader()
            for iteration in grid.history:
                self.cycle += 1

                stats_dct = dataclasses.asdict(self.compute(iteration))
                writer.writerow(stats_dct | {"cycle": self.cycle})

class SaveManager:
    def deserialize(self, filename):
        with open(filename) as f:
            return json.loads(f.read())

    def serialize(self, filename, grid):
        dct = {}

        dct["width"] = grid.width
        dct["height"] = grid.height
        dct["cycles"] = len(grid.history)
        dct["iterations"] = [
            [[grid.grid[y][x].state for x in range(grid.width)]
                for y in range(grid.height)]
                    for iteration in grid.history]

        with open(filename, "w") as f:
            f.write(json.dumps(dct))


class Grid:
    def __init__(self, width, height, record_history=False):
        self.width = width
        self.height = height
        self.grid = [[Cell(x, y) for x in range(width)] for y in range(height)]

        self.history = []
        self.record_history = record_history
        self.save = SaveManager()
        self.stats = StatisticsManager()

    def __repr__(self):
        buf = ""
        for column in self.grid:
            for cell in column:
                buf += str(cell.state)
            buf += "\n"
        return buf

    def record_on(self):
        self.record_history = True

    def count_neighbours(self, x, y):
        neighbourhood = [(-1, -1), (-1, 0), (-1, 1),(0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        count = 0
        for dx, dy in neighbourhood:
            nx, ny = x + dx, y + dy
            if 0 <= nx < len(self.grid) and 0 <= ny < len(self.grid[0]) and self.grid[nx][ny].state == GameOfLifeState.ALIVE:
                count += 1
        return count

    def update_grid(self):
        new_grid = [[Cell(i, j) for j in range(len(self.grid[0]))] for i in range(len(self.grid))]
        for i in range(len(self.grid)):
            for j in range(len(self.grid[0])):
                neighbours = self.count_neighbours(i, j)
                if self.grid[i][j].state == GameOfLifeState.ALIVE:
                    if neighbours < 2 or neighbours > 3:
                        new_grid[i][j].state = GameOfLifeState.DEAD
                    else:
                        new_grid[i][j].state = GameOfLifeState.ALIVE
                else:
                    if neighbours == 3:
                        new_grid[i][j].state = GameOfLifeState.ALIVE
                    else:
                        new_grid[i][j].state = GameOfLifeState.DEAD

        if self.record_history:
            self.history.append(self.grid)

        self.grid = new_grid


class GameOfLife:
    def __init__(self, width, height, cell_size=20, fps=5):
        pygame.init()

        # Game configurations
        self.cell_size = cell_size
        self.width = width
        self.height = height
        self.fps = fps
        self.paused = False

        # Screen size based on grid size
        self.screen_width = self.cell_size * self.width + 300
        self.screen_height = self.cell_size * self.height

        # Create the game grid
        self.grid = Grid(self.width, self.height)

        # Set up the pygame screen
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Cell Game")

        # Clock to manage FPS
        self.clock = pygame.time.Clock()

        self.button_x = self.screen_width - 130
        self.button_y = 50
        self.button_width = 100
        self.button_height = 50

    def draw_button(self):
        if self.paused:
            button_color = (0, 255, 0)
        else:
            button_color = (255, 0, 0)
        pygame.draw.rect(self.screen, button_color, (self.button_x, self.button_y, self.button_width, self.button_height))
        font = pygame.font.Font(None, 36)
        if self.paused:
            text = font.render("Play", True, (255,255,255))
        else:
            text = font.render("Pause", True, (255, 255, 255))
        text_rect = text.get_rect(center=(self.button_x + self.button_width // 2, self.button_y + self.button_height // 2))
        self.screen.blit(text, text_rect)

    def button_clicked(self, mouse_pos):
        x, y = mouse_pos
        return (self.button_x <= x <= self.button_x + self.button_width and self.button_y <= y <= self.button_y + self.button_height)


    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            current_hovered_cell = (mouse_pos[0] // self.cell_size, mouse_pos[1] // self.cell_size)
            # Handle events (close window or quit)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.button_clicked(event.pos):
                        self.paused = not self.paused
                mouse_buttons = pygame.mouse.get_pressed(num_buttons=3)
                # Left Click puts down alive cell
                if mouse_buttons[0]: 
                    self.grid.grid[current_hovered_cell[1]][current_hovered_cell[0]].state = GameOfLifeState.ALIVE
                # Right Click kills cell
                if mouse_buttons[2]:
                    self.grid.grid[current_hovered_cell[1]][current_hovered_cell[0]].state = GameOfLifeState.DEAD
                    
            if not self.paused:
                # Update the grid
                self.grid.update_grid()

            # Fill the background with white
            self.screen.fill((255, 255, 255))

            # Draw the grid
            for y in range(self.height):
                for x in range(self.width):
                    cell = self.grid.grid[y][x]
                    if cell.state == GameOfLifeState.ALIVE:
                        if (x , y) == current_hovered_cell:
                            color = (0, 150, 0)
                        else: 
                            color = (0, 255, 0)
                    else:
                        if (x, y) == current_hovered_cell:
                            color = (200, 200, 200)
                        else:
                            color = (255, 255, 255)
                    pygame.draw.rect(self.screen, color, (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size))
                    pygame.draw.rect(self.screen, (0, 0, 0), (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size), 1)

            self.draw_button()
            # Update the display
            pygame.display.flip()

            # Wait for the next frame (based on FPS)
            self.clock.tick(self.fps)

        pygame.quit()


if __name__ == "__main__":
    game = GameOfLife(width=20, height=10)
    #example
    game.grid.grid[2][3].state = GameOfLifeState.ALIVE
    game.grid.grid[2][4].state = GameOfLifeState.ALIVE
    game.grid.grid[2][5].state = GameOfLifeState.ALIVE

    game.grid.record_on()
    game.run()

    game.grid.stats.serialize("test.csv", game.grid)

    # game.grid.save.export("test.json", game.grid)
    # print(game.grid.save.read("test.json"))
