from enum import Enum
import random


class GameOfLifeState(Enum):
    DEAD = 0
    ALIVE = 1


class GameOfLife:
    def __init__(self, *, survival, birth):
        self.survival = survival
        self.birth = birth

    @property
    def default_cell_state(self):
        return GameOfLifeState.DEAD

    def random_cell_state(self):
        return random.choice(list(GameOfLifeState))

    @property
    def spawn(self):
        glider = [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)]

        return [(coords, GameOfLifeState.ALIVE) for coords in glider]

    def on_left_click(self):
        return GameOfLifeState.ALIVE

    def on_right_click(self):
        return GameOfLifeState.DEAD

    def apply_rules(self, current_state, neighbours):
        alive_count = sum(1 for neighbour in neighbours.values() if neighbour.state == GameOfLifeState.ALIVE)

        if current_state == GameOfLifeState.ALIVE:
            return GameOfLifeState.ALIVE if alive_count in self.survival else GameOfLifeState.DEAD
        else:
            return GameOfLifeState.ALIVE if alive_count in self.birth else GameOfLifeState.DEAD

    def cell_colour(self, state, hover):
        match (state, hover):
            case (GameOfLifeState.ALIVE, True):
                return  (0, 150, 0)
            case (GameOfLifeState.ALIVE, False):
                return (0, 255, 0)
            case (GameOfLifeState.DEAD, True):
                return (200, 200, 200)
            case (GameOfLifeState.DEAD, False):
                return (255, 255, 255)
