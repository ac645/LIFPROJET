import asyncio
from pathlib import Path
import random
from typing import Generator

from .cell import Cell
from .direction import Direction
from .statistics import SaveManager, StatisticsManager
from .types import Neighbours, Position, Rules

MAX_NUMBER_CELLS = 7000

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
    """Encapsulate a cellular automaton grid."""

    def __init__(self,
                 rules: Rules, *,
                 threading: bool = True, record_history: bool=False):
        self.cells: dict[Position, Cell] = {}
        self.rules = rules
        self.cycle = 0
        self.paused = False
        self.reset()
        self.cells = self.rules.spawn()

        self.threading = threading

        self.history = []
        self.record_history = record_history

        self.save = SaveManager()
        self.stats = StatisticsManager(self.cycle, self.rules.Cell)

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
            return Cell(x, y, self.rules.default_cell, self.rules.default_env)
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

        if (self.cycle - current_cell.last_updated_cycle) < current_cell.speed:
            next_state[coord] = current_cell
            return

        new_state = self.rules.apply_rules(current_cell, self.get_neighbourhood(*coord))
        new_speed = self.rules.get_speed(new_state)

        if (len(self.rules.Env) == 1) or not (self.rules.is_cell_empty(current_cell.state) and self.rules.is_env_empty(current_cell.environment_state)):
            new_cell = Cell(*coord, new_state, current_cell.environment_state)
            new_cell.speed = new_speed
            new_cell.last_updated_cycle = self.cycle
            if (coord in next_state) or (len(next_state) < MAX_NUMBER_CELLS):
                next_state[coord] = new_cell

    def compute_cells(self) -> Generator[Position, None, None]:
        """Returns a generator containing all cell position to update."""
        coordinates = set()
        for (x, y) in self.cells.keys():
            if (x, y) not in coordinates:
                coordinates.add((x, y))
                yield (x, y)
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

    async def update_with_threading(self) -> dict[Position, Cell]:
        """Update cells state in parallel."""
        # Our function that each consumer thread will execute.
        async def worker(cells, queue):
            while True:
                cell = await queue.get()
                self.update_cell_state(cell, cells)
                queue.task_done()  # Mark task as done.

        next_cells = {}
        coord_queue = asyncio.Queue()  # Our producer queue.

        # Fill the producer queue.
        for coord in self.compute_cells():
            coord_queue.put_nowait(coord)

        tasks = [asyncio.create_task(worker(next_cells, coord_queue)) for i in range(10)]

        # Wait until queue is empty.
        await coord_queue.join()

        # And until all tasks are cancelled.
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

        return next_cells

    def update(self) -> None:
        """Updates the grid."""
        self.cells = asyncio.run(self.update_with_threading()) if self.threading else self.update_no_threading()
        self.cycle += 1

        if self.record_history:
            self.history.append(self.cells)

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

        # check if the grid is completely blank
        is_grid_vierge = not self.cells and (
            not self.rules.has_environment or 
            all(self.rules.is_env_empty(cell.environment_state) 
            for cell in self.cells.values())
        )

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                if is_grid_vierge:
                    # complete random generation
                    env_state = (
                        random.choice([
                            e for e in self.rules.Env 
                            if not self.rules.is_env_empty(e)
                        ]) if self.rules.has_environment 
                        else self.rules.default_env
                    )
                    
                    cell_state = random.choices(
                        list(self.rules.Cell),
                        weights=self.rules.weights
                    )[0]
                    
                else:
                    # normal behavior with existing environment
                    cell = self.get_cell(x, y)
                    if self.rules.has_environment and self.rules.is_env_empty(cell.environment_state):
                        continue
                    
                    cell_state = random.choices(
                        list(self.rules.Cell),
                        weights=self.rules.weights
                    )[0]
                    env_state = cell.environment_state

                speed = self.rules.get_speed(cell_state)
                self.cells[(x, y)] = Cell(
                    x, y,
                    cell_state,
                    env_state,
                    speed=speed
                )

    def reset(self) -> None:
        """Resets grid to its default state."""
        self.cells.clear()
        self.cycle = 0
