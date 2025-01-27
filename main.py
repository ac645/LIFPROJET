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


class DataManager:
    def read(self, filename):
        with open(filename) as f:
            return json.loads(f.read())

    def export(self, filename, grid):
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
        self.data_manager = DataManager()

    def __repr__(self):
        buf = ""
        for column in self.grid:
            for cell in column:
                buf += str(cell.state.name).ljust(6)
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
    def __init__(self, width, height, cell_size=20, fps=10):
        pygame.init()

        # Game configurations
        self.cell_size = cell_size
        self.width = width
        self.height = height
        self.fps = fps

        # Screen size based on grid size
        self.screen_width = self.cell_size * self.width
        self.screen_height = self.cell_size * self.height

        # Create the game grid
        self.grid = Grid(self.width, self.height)

        # Set up the pygame screen
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Cell Game")

        # Clock to manage FPS
        self.clock = pygame.time.Clock()

    def run(self):
        running = True
        while running:
            # Handle events (close window or quit)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            # Update the grid
            self.grid.update_grid()

            # Fill the background with white
            self.screen.fill((255, 255, 255))

            # Draw the grid
            for y in range(self.height):
                for x in range(self.width):
                    cell = self.grid.grid[y][x]
                    if cell.state == GameOfLifeState.ALIVE:
                        color = (0, 255, 0)
                    else:
                        color = (255, 255, 255)
                    pygame.draw.rect(self.screen, color, (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size))
                    pygame.draw.rect(self.screen, (0, 0, 0), (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size), 1)

            # Update the display
            pygame.display.flip()

            # Wait for the next frame (based on FPS)
            self.clock.tick(self.fps)

        pygame.quit()


if __name__ == "__main__":
    game = GameOfLife(width=10, height=5)
    #example
    game.grid.grid[2][3].state = GameOfLifeState.ALIVE
    game.grid.grid[2][4].state = GameOfLifeState.ALIVE
    game.grid.grid[2][5].state = GameOfLifeState.ALIVE

    game.grid.record_on()
    game.run()

    # game.grid.data_manager.export("test.json", game.grid)
    # print(game.grid.data_manager.read("test.json"))
