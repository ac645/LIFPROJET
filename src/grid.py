import copy
import random

from .cell import Cell
from .direction import Direction
from .statistics import SaveManager, StatisticsManager
from .rules import Rules, EnvironmentState
from .types import Neighbours


class Grid:
    def __init__(self, width: int, height: int, rules: Rules, record_history: bool=False):
        self.width = width
        self.height = height
        self.cycle = 0
        self.rules = rules

        self.reset()

        for (x, y), states in rules.spawn:
            (self.grid[y][x].state, self.grid[y][x].environment_state) = states

        # Fill some empty cells with nutriments
        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x].environment_state == EnvironmentState.EMPTY:
                    self.grid[y][x].environment_state = rules.spawn_food()

        self.paused = False

        self.history = []
        self.record_history = record_history

        self.save = SaveManager()
        self.stats = StatisticsManager(self.cycle, self.rules.states)

    def __repr__(self) -> str:
        return "".join("\n".join(column for column in self.grid))

    def record_on(self) -> None:
        """Sets record mode on."""
        self.record_history = True

    def record_off(self, filename : str) -> None:
        """Sets record mode off."""
        self.record_history = False
        self.stats.write(filename, self)

    def get_neighbourhood(self, x: int, y: int) -> Neighbours:
        """Gets grid neighbourhood for given cell."""
        neighbourhood = {}

        for direction in Direction:
            dy, dx = direction.get_coordinates()
            new_y = y + dy
            new_x = x + dx
            if 0 <= new_y < self.height and 0 <= new_x < self.width:
                neighbourhood[direction] = self.grid[new_y][new_x]
        return neighbourhood

    def update(self) -> None:
        """Updates the grid."""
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

        self.cycle += 1

        if self.record_history:
            self.history.append(copy.deepcopy(self.grid))

    def populate_random(self) -> None:
        """Populates grid with random cell state."""
        def rand_state():
            return random.choices(list(self.rules.states), self.rules.weights)[0]

        self.grid = [[Cell(x, y, random.choice(list(self.rules.states)), random.choice(list(self.rules.env_state)))
                        for x in range(self.width)]
                            for y in range(self.height)]

    def reset(self) -> None:
        """Resets grid to its default state."""
        default_cell_state = list(self.rules.states)[0]
        default_environment_state = list(self.rules.env_state)[0]
        self.grid = [[Cell(x, y, default_cell_state, default_environment_state)
                for x in range(self.width)]
                    for y in range(self.height)]

        self.cycle = 0
