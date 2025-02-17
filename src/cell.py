from enum import Enum


class Cell:
    """Encapsulate a cell with state and environment."""
    def __init__(self, x: int, y: int, state: Enum, environment_state: Enum):
        self.x = x
        self.y = y
        self.state = state
        self.next_state = None
        self.environment_state = environment_state
        self.environment_value = 0
