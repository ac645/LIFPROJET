import copy
import random

from .cell import Cell
from .statistics import SaveManager, StatisticsManager
from .direction import Direction


class Grid:
    def __init__(self, width, height, rules, record_history=False):
        self.width = width
        self.height = height
        self.cycle = 0
        self.rules = rules

        self.reset()

        for (x, y), state in rules.spawn:
            self.grid[y][x].state = state

        self.paused = False

        self.history = []
        self.record_history = record_history

        self.save = SaveManager()
<<<<<<< HEAD
        self.stats = StatisticsManager(self.cycle, self.rules.states)
=======
        self.stats = StatisticsManager(self.rules.states)
>>>>>>> 5fdd653 (Make StatsManager works.)

    def __repr__(self):
        return "".join("\n".join(column for column in self.grid))

    def record_on(self):
        self.record_history = True

    def record_off(self, filename : str):
        self.record_history = False
        self.stats.write(filename, self)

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

        self.cycle+=1

        if self.record_history:
            self.history.append(copy.deepcopy(self.grid))

    def populate_random(self):
        """Populates grid with random cell state."""
        self.grid = [[Cell(x, y, random.choice(list(self.rules.states)))
                        for x in range(self.width)]
                            for y in range(self.height)]

    def reset(self):
        """Resets grid to its default state."""
        default_cell_state = list(self.rules.states)[0]
        self.grid = [[Cell(x, y, default_cell_state)
                for x in range(self.width)]
                    for y in range(self.height)]

        self.cycle = 0
