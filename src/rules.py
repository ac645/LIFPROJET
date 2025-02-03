from enum import Enum, EnumType
import random

from .types import Color, Neighbours


class GameOfLifeState(Enum):
    DEAD = 0 # Valeur par défaut
    ALIVE = 1

class EnvironmentState(Enum):
    EMPTY = 0
    NUTRIMENTS = 1

class GameOfLife:
    def __init__(self, *, survival: int, birth: int, richness: int):
        self.survival = survival
        self.birth = birth
        self.richness = richness

    @property
    def states(self) -> EnumType:
        return GameOfLifeState

    @property
    def spawn(self) -> list[tuple[int, int], Enum]:
        glider = [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)]

        return [(coords, GameOfLifeState.ALIVE) for coords in glider]
    
    @property
    def environment_states(self) -> EnumType:
        return EnvironmentState

    def set_food(self) -> Enum:
        if random.randint(1, 100) <= self.richness:
            return EnvironmentState.NUTRIMENTS
        else:
            return EnvironmentState.EMPTY
        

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

    def cell_colour(self, state: Enum, environment_state : Enum, hover: bool) -> Color:
        match (state, environment_state, hover):
            case (GameOfLifeState.ALIVE, EnvironmentState.EMPTY, True):
                return  (0, 150, 0)
            case (GameOfLifeState.ALIVE, EnvironmentState.NUTRIMENTS, True):
                return  (0, 120, 50)
            case (GameOfLifeState.ALIVE, EnvironmentState.EMPTY, False):
                return (0, 255, 0)
            case (GameOfLifeState.ALIVE, EnvironmentState.NUTRIMENTS, False):
                return (0, 220, 150)
            case (GameOfLifeState.DEAD, EnvironmentState.EMPTY, True):
                return (200, 200, 200)
            case (GameOfLifeState.DEAD, EnvironmentState.NUTRIMENTS, True):
                return (150, 150, 255)
            case (GameOfLifeState.DEAD, EnvironmentState.EMPTY, False):
                return (255, 255, 255)
            case (GameOfLifeState.DEAD, EnvironmentState.NUTRIMENTS, False):
                return (150, 150, 200)


class ClassicGameOfLife(GameOfLife):
    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, ), richness=0)


class HighLife(GameOfLife):
    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, 6), richness=0)


class DayAndNight(GameOfLife):
    def __init__(self):
        super().__init__(survival=(3, 4, 6, 7, 8), birth=(3, 6, 7, 8), richness=0)

class SurvivalOfTheEnvironment(GameOfLife):
    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, ), richness=30)

