from enum import Enum


class Cell:
    """Encapsulate a cell with state and environment."""

    def __init__(self, x: int, y: int, state: Enum, environment_state: Enum, *, speed: int = 1):
        self.x = x
        self.y = y
        self.state = state
        self.next_state = None
        self.environment_state = environment_state
        self.environment_value = 0

        self.speed = speed
        self.last_updated_cycle = 0

    @property
    def position(self) -> tuple[int, int]:
        return (self.x, self.y)