from enum import Enum


class Cell:
    """Encapsulate a cell."""

    def __init__(self, x: int, y: int, state: Enum):
        self.x = x
        self.y = y
        self.state = state
        self.next_state = None
