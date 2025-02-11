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
        for (x, y), state in self.rules.spawn:
            self.cells[(x, y)] = Cell(x, y, state)
        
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
            dx, dy = direction.value.dx, direction.value.dy
            nx, ny = x + dx, y + dy
            cell = self.cells.get((nx, ny), Cell(nx, ny, self.rules.default_state))
            neighbourhood[direction] = cell
        return neighbourhood

    def update(self) -> None:
        """Updates the grid."""
        next_cells = {}
        positions_to_evaluate = set()

        for (x, y) in self.cells.keys():
            positions_to_evaluate.add((x, y))
            for direction in Direction:
                dx, dy = direction.get_coordinates()
                positions_to_evaluate.add((x + dx, y + dy))

        for pos in positions_to_evaluate:
            x, y = pos
            current_cell = self.cells.get(pos, Cell(x, y, self.rules.default_state))
    
            neighbours = {}
            for direction in Direction:
                dx, dy = direction.get_coordinates()
                neighbor_pos = (x + dx, y + dy)
                neighbor_cell = self.cells.get(neighbor_pos, Cell(neighbor_pos[0], neighbor_pos[1], self.rules.default_state))
                neighbours[direction] = neighbor_cell

            new_state = self.rules.apply_rules(current_cell.state, neighbours)
            
            if new_state != self.rules.default_state:
                next_cells[pos] = Cell(x, y, new_state)

        self.cells = next_cells
        self.cycle += 1

        if self.record_history:
            self.history.append(copy.deepcopy(self.cells))
                
    def populate_random(self, camera_x: float, camera_y: float, screen_width: int, screen_height: int, cell_size: int) -> None:
        """Populates grid with random cell state."""
        cols = screen_width // cell_size + 1
        rows = screen_height // cell_size + 1
        
        start_x = int(camera_x - cols/2)
        end_x = int(camera_x + cols/2)
        start_y = int(camera_y - rows/2)
        end_y = int(camera_y + rows/2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                if random.random() < 0.3: 
                    self.cells[(x, y)] = Cell(x, y, random.choices(list(self.rules.states), weights=self.rules.weights)[0])

    def reset(self) -> None:
        """Resets grid to its default state."""
        self.cells.clear()
        for (x, y), state in self.rules.spawn:
            self.cells[(x, y)] = Cell(x, y, state)
        
        self.cycle = 0
        self.offset_x = 0
        self.offset_y = 0