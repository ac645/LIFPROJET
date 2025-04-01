from enum import Enum
from typing import Protocol

from .cell import Cell


Position = tuple[int, int]
Color = tuple[int, int, int]
Neighbours = dict[Enum, Cell]
Grid = dict[Position, Cell]


class Rules(Protocol):
    """Class type for rules."""
    name: str

    class Cell(Enum):
        """Defining all states that a cell can have."""
        ...

    class Env(Enum):
        """Defining all states that an env can have."""
        ...

    @property
    def default_cell(self) -> Cell:
        ...

    @property
    def default_env(self) -> Env:
        ...

    def is_cell_empty(self, cell: Cell) -> bool:
        ...

    def is_env_empty(self, env: Env) -> bool:
        ...

    def spawn(self) -> dict[Position, Cell]:
        """Default cell grid configuration (can be an empty list)."""
        return ...

    @property
    def weights(self) -> list[int]:
        """Returns the weights associated with cell states for random board generation."""
        ...

    def on_left_click(self) -> Cell:
        """Give a state to a cell when the left mouse button is clicked."""
        ...

    def on_right_click(self) -> Cell:
        """Give a state to a cell when the right mouse button is clicked."""
        ...

    def colorize_cell(self, cell: Cell, hover: bool) -> Color:
        """Colours a cell depending of its state and hover status."""
        ...

    def colorize_env(self, env_state: Env, hover: bool) -> Color:
        """Colours an env depending of its state and hover status."""
        ...

    def apply_rules(self, current: Cell, neighbours: Neighbours) -> Cell:
        """Give the next cell's state according its neighbourhood"""
        ...

    def get_speed(self, state: Cell) -> int:
        """Returns the cell's speed evolution"""
