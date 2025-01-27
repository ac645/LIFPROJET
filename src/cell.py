from enum import IntEnum


class GameOfLifeState(IntEnum):
    ALIVE = 1
    DEAD = 2


class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y

        self.neighbour_nb = 0
        self.state = GameOfLifeState.DEAD
