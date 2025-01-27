from .cell import Cell, GameOfLifeState
from .statistics import SaveManager, StatisticsManager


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
            if (0 <= nx < len(self.grid) and
                0 <= ny < len(self.grid[0]) and
                self.grid[nx][ny].state == GameOfLifeState.ALIVE):
                count += 1
        return count

    def update_grid(self):
        new_grid = [[Cell(x, y) for x in range(self.width)] for y in range(self.height)]
        for y in range(self.height):
            for x in range(self.width):
                neighbours = self.count_neighbours(y, x)
                if self.grid[y][x].state == GameOfLifeState.ALIVE:
                    if neighbours < 2 or neighbours > 3:
                        new_grid[y][x].state = GameOfLifeState.DEAD
                    else:
                        new_grid[y][x].state = GameOfLifeState.ALIVE
                else:
                    if neighbours == 3:
                        new_grid[y][x].state = GameOfLifeState.ALIVE
                    else:
                        new_grid[y][x].state = GameOfLifeState.DEAD

        if self.record_history:
            self.history.append(self.grid)

        self.grid = new_grid
