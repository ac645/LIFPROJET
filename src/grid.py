import copy

from .cell import Cell
from .statistics import SaveManager, StatisticsManager
from .direction import Direction


class Grid:
    def __init__(self, width, height, rules, record_history=False):
        self.width = width
        self.height = height

        self.grid = [[Cell(x, y, rules.default_cell_state)
                        for x in range(width)]
                           for y in range(height)]
        self.rules = rules

        self.paused = False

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

    def get_neighbourhood(self, x, y):
        neighbourhood = {}

        for direction in Direction:
            dy, dx = direction.get_coordinates()
            new_y = y + dy
            new_x = x + dx
            if 0 <= new_y < self.height and 0 <= new_x < self.width:
                neighbourhood[direction] = self.grid[new_y][new_x]
        return neighbourhood

    def update(self):
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                neighbours = self.get_neighbourhood(x, y)
                cell.next_state = self.rules.apply_rules(cell.state, neighbours)

        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if cell.next_state is not None:
                    cell.state = cell.next_state
                    cell.next_state = None

        if self.record_history:
            self.history.append(copy.deepcopy(self.grid))

    def reset(self):
        was_paused = self.paused
        self.__init__(self.width, self.height)
        self.paused = was_paused
        self.record_history = False