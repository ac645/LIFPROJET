from enum import Enum

from .types import Position


class Direction(Enum):
    """Convenient enumaration to deal with direction."""
    S = (1, 0)
    N = (-1, 0)
    E = (0, 1)
    W = (0, -1)
    NE = (-1, 1)
    NW = (-1, -1)
    SE = (1, 1)
    SW = (1, -1)

    def __init__(self, dy: int, dx: int):
        self.dy = dy
        self.dx = dx

    def get_coordinates(self) -> Position:
        return (self.dy, self.dx)
