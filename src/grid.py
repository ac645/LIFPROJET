import copy
import random

from .cell import Cell
from .direction import Direction
from .statistics import SaveManager, StatisticsManager
from .rules import Rules
from .types import Neighbours


class Grid:
    def __init__(self, rules: Rules, record_history: bool=False):
        self.cells = {}  # {(x, y): Cell}
        self.rules = rules
        self.cycle = 0
        self.paused = False
        self.offset_x = 0
        self.offset_y = 0
        self.reset()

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
            d_y, d_x = direction.get_coordinates()
            new_x = x + d_x
            new_y = y + d_y
            cell = self.cells.get((new_x, new_y))
            if cell is None:
                cell = Cell(new_x, new_y, self.rules.default_state, self.rules.default_environment_state)
            neighbourhood[direction] = cell
        return neighbourhood

    def update(self) -> None:
        """Updates the grid."""
        next_cells = {}
        positions_to_evaluate = set()
        
        for (x, y) in self.cells.keys():
            positions_to_evaluate.add((x, y))
            for direction in Direction:
                d_y, d_x = direction.get_coordinates()
                positions_to_evaluate.add((x + d_x, y + d_y))
        
        for pos in positions_to_evaluate:
            x, y = pos
            current_cell = self.cells.get((x, y), Cell(x, y, self.rules.default_state, self.rules.default_environment_state))
            neighbours = self.get_neighbourhood(x, y)
            new_state = self.rules.apply_rules(current_cell.state, neighbours)
            if new_state != self.rules.default_state:
                next_cells[(x, y)] = Cell(x, y, new_state, current_cell.environment_state)
        
        self.cells = next_cells
        self.cycle += 1

        if self.record_history:
            self.history.append(copy.deepcopy(self.cells))
                
    def populate_random(self, camera_x: float, camera_y: float, screen_width: int, screen_height: int, cell_size: int) -> None:
        """Populates grid with random cell and environment state."""
        cols = screen_width // cell_size + 1
        rows = screen_height // cell_size + 1
        
        start_x = int(camera_x - cols/2)
        end_x = int(camera_x + cols/2)
        start_y = int(camera_y - rows/2)
        end_y = int(camera_y + rows/2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                if random.random() < 0.3: 
                    random_state = random.choices(list(self.rules.states), weights=self.rules.weights)[0]
                    random_env_state = random.choice(list(self.rules.env_states))
                    self.cells[(x, y)] = Cell(x, y, random_state, random_env_state)

    def reset(self) -> None:
        """Resets grid to its default state."""
        self.cells.clear()
        for (x, y), state in self.rules.spawn:
            self.cells[(x, y)] = Cell(x, y, state, self.rules.default_environment_state)
        self.cycle = 0
