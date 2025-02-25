import copy
from pathlib import Path
import random

from .cell import Cell
from .direction import Direction
from .statistics import SaveManager, StatisticsManager
from .rules import Rules, EnvironmentState
from .types import Neighbours


def generate_suitable_filename(base_fname: str):
    fname = Path(f"./{base_fname}")

    iteration = 1
    while True:
        if fname.exists():
            fname = Path(f"./{fname.stem}({iteration}){fname.suffix}")
        else:
            return fname

        iteration += 1


class Grid:
    cells_dict = {}

    def __init__(self, rules: Rules, record_history: bool=False):
        self.cells = {}  # {(x, y): Cell}
        self.rules = rules
        self.cycle = 0
        self.paused = False
        self.offset_x = 0
        self.offset_y = 0
        self.reset()
        
        cells = rules.spawn
        

        self.paused = False

        self.history = []
        self.record_history = record_history

        self.save = SaveManager()
        self.stats = StatisticsManager(self.cycle, self.rules.states)

    def record_on(self) -> None:
        """Sets record mode on."""
        self.record_history = True

    def record_off(self) -> None:
        """Sets record mode off."""
        self.record_history = False
        self.stats.write(generate_suitable_filename("export.csv"), self)
        self.save.serialize(generate_suitable_filename("save.json"), self)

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
        counter = 10

        for (x, y) in self.cells.keys():
            positions_to_evaluate.add((x, y))
            for dir in Direction:
                d_y, d_x = dir.get_coordinates()
                positions_to_evaluate.add((x + d_x, y + d_y))

        for pos in positions_to_evaluate:
            x, y = pos
            default_cell = Cell(x, y, self.rules.default_state, self.rules.default_environment_state)
            current_cell = self.cells.get((x, y), default_cell)
            neighbours = self.get_neighbourhood(x, y)
            new_state = self.rules.apply_rules(current_cell.state, neighbours, current_cell.environment_state)
            if new_state != [self.rules.default_state, self.rules.default_environment_state]:
                next_cells[(x, y)] = Cell(x, y, new_state[0], new_state[1])
                if counter > 0:
                    print(new_state, x, y, next_cells[(x, y)].state, next_cells[(x, y)].environment_state)
                    print(current_cell.state, current_cell.environment_state)
                    counter -= 1

        self.cells = next_cells
        self.cycle += 1

        if self.record_history:
            self.history.append(copy.deepcopy(self.cells))

    def populate_random(self, camera_x: float, camera_y: float, base_width: int, base_height: int, cell_size: int) -> None:
        """Populates grid with random cell and environment state centered on the visible area."""
        cols = base_width // cell_size
        rows = base_height // cell_size

        start_x = int(camera_x)
        end_x = int(camera_x + cols)
        start_y = int(camera_y)
        end_y = int(camera_y + rows)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                if random.random() < 0.3:
                    cell_state = random.choices(list(self.rules.states), weights=self.rules.weights)[0]
                    env_state = random.choice(list(self.rules.env_states))
                    self.cells[(x, y)] = Cell(x, y, cell_state, env_state)

    def reset(self) -> None:
        """Resets grid to its default state."""
        self.cells.clear()
        for (x, y), state in self.cells_dict:
            self.cells[(x, y)] = Cell(x, y, state, self.rules.default_environment_state)

        self.cycle = 0
