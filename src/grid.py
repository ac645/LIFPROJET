import copy
import os
from pathlib import Path
import queue
import random
from threading import Thread
from typing import Generator

from .cell import Cell
from .direction import Direction
from .rules import Rules
from .statistics import SaveManager, StatisticsManager
from .types import Neighbours, Position
from .states import GameOfLifeState


def generate_suitable_filename(base_fname: str):
    """Generate a filename that is a variation of given name."""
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

    def __init__(self,
                 rules: Rules, *,
                 threading: bool = True, record_history: bool=False):
        self.cells: dict[Position, Cell] = {}
        self.rules = rules
        self.cycle = 0
        self.paused = True
        self.offset_x = 0
        self.offset_y = 0
        self.reset()
        
        self.cells = rules.spawn

        self.threading = threading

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
        self.stats.write(generate_suitable_filename("export.csv"), self, self.rules)
        self.save.serialize(generate_suitable_filename("save.json"), self)

    def get_cell(self, x: int, y: int) -> Cell:
        """Returns cell at given position if there is any."""
        cell = self.cells.get((x, y))

        if cell is None:
            return Cell(x, y, self.rules.default_state, self.rules.default_environment_state)
        else:
            return cell

    def get_neighbourhood(self, x: int, y: int) -> Neighbours:
        """Gets grid neighbourhood for given cell."""
        neighbourhood = {}
        for direction in Direction:
            d_y, d_x = direction.get_coordinates()
            new_x = x + d_x
            new_y = y + d_y
            neighbourhood[direction] = self.get_cell(new_x, new_y)

        return neighbourhood

    def update_cell_state(self, coord: Position, next_state: dict[Position, Cell]) -> None:
        """Update the state in `next_state` of the cell located at given coord."""

        current_cell = self.get_cell(*coord)
        new_state = self.rules.apply_rules(current_cell.state, self.get_neighbourhood(*coord), current_cell.environment_state)
        if (new_state[0] != self.rules.default_state) or (new_state[1] != self.rules.default_environment_state):
            next_state[coord] = Cell(*coord, new_state[0], current_cell.environment_state)
                  
            

    def compute_cells(self) -> Generator[Position, None, None]:
        """Returns a generator containing all cell position to update."""
        coordinates = set()
        for (x, y) in self.cells.keys():
            coordinates.add((x, y))
            for dir in Direction:
                d_y, d_x = dir.get_coordinates()
                coord = (int(x + d_x), int(y + d_y))

                # Filter coordinates that are already computed.
                if coord not in coordinates:
                    coordinates.add(coord)
                    yield coord

    def update_no_threading(self) -> dict[Position, Cell]:
        """Update cells state sequentialy."""
        next_cells = {}

        for coord in self.compute_cells():
            self.update_cell_state(coord, next_cells)

        return next_cells

    def update_with_threading(self) -> dict[Position, Cell]:
        """Update cells state in parallel."""
        next_cells = {}
        coord_queue = queue.Queue()  # Our producer queue.

        # Our function that each consumer thread will execute.
        def next_state():
            while True:
                self.update_cell_state(coord_queue.get(), next_cells)
                coord_queue.task_done()  # Mark task as done.

        # Launch an appropriate number of thread.
        for _ in range(len(os.sched_getaffinity(0))):
            t = Thread(target=next_state, daemon=True).start()

        # Fill the producer queue.
        for coord in self.compute_cells():
            coord_queue.put(coord)

        # Wait until queue is empty.
        coord_queue.join()

        return next_cells

    def update(self) -> None:
        """Updates the grid."""
        test = []
        count = 0;
        test.append(copy.deepcopy(self.cells))
        self.cells = self.update_with_threading() if self.threading else self.update_no_threading()
        for truc in test:
            for machin in truc:
                if machin not in self.cells :
                    self.cells[machin] = Cell(*machin, GameOfLifeState.DEAD, truc[machin].environment_state)
                    #self.cells[machin].state = GameOfLifeState.DEAD
                    count += 1
        print("BBB", count)
        self.cycle += 1

        if self.record_history:
            self.history.append(copy.deepcopy(self.cells)) # TODO: change that

    def populate_random(self,
                        camera_x: float, camera_y: float,
                        base_width: int, base_height: int,
                        cell_size: int) -> None:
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
