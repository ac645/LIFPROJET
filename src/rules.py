from enum import Enum, EnumType
import random

from .types import Color, Neighbours


class GameOfLifeState(Enum):
    DEAD = 0 # Valeur par défaut
    ALIVE = 1


class GameOfLife:
    def __init__(self, *, survival: int, birth: int):
        self.survival = survival
        self.birth = birth

    @property
    def states(self) -> EnumType:
        return GameOfLifeState

    @property
    def spawn(self) -> list[tuple[int, int], Enum]:
        glider = [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)]

        return [(coords, GameOfLifeState.ALIVE) for coords in glider]

    def on_left_click(self) -> Enum:
        return GameOfLifeState.ALIVE

    def on_right_click(self) -> Enum:
        return GameOfLifeState.DEAD

    def apply_rules(self, current_state: Enum, neighbours: Neighbours) -> Enum:
        alive_count = sum(1 for neighbour in neighbours.values()
                              if neighbour.state == GameOfLifeState.ALIVE)

        if current_state == GameOfLifeState.ALIVE:
            return (GameOfLifeState.ALIVE
                    if alive_count in self.survival
                    else GameOfLifeState.DEAD)
        else:
            return (GameOfLifeState.ALIVE
                    if alive_count in self.birth
                    else GameOfLifeState.DEAD)

    def cell_colour(self, state: Enum, hover: bool) -> Color:
        match (state, hover):
            case (GameOfLifeState.ALIVE, True):
                return  (0, 150, 0)
            case (GameOfLifeState.ALIVE, False):
                return (0, 255, 0)
            case (GameOfLifeState.DEAD, True):
                return (200, 200, 200)
            case (GameOfLifeState.DEAD, False):
                return (255, 255, 255)


class ClassicGameOfLife(GameOfLife):
    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, ))


class HighLife(GameOfLife):
    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, 6))


class DayAndNight(GameOfLife):
    def __init__(self):
        super().__init__(survival=(3, 4, 6, 7, 8), birth=(3, 6, 7, 8))
