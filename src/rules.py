"""Encapsulate rules."""

from enum import Enum
import random

from .types import Neighbours
from .veins import Veins
from .direction import Direction


class BaseRules:
    """Base rules with only one dead state for cell and env."""
    name = "Base rules"

    class Cell(Enum):
        DEAD = 0

    class Env(Enum):
        EMPTY = 0

    @property
    def default_cell(self):
        return self.Cell.DEAD

    @property
    def default_env(self):
        return self.Env.EMPTY

    def is_cell_empty(self, cell):
        return cell == self.Cell.DEAD

    def is_env_empty(self, env):
        return env == self.Env.EMPTY

    def spawn(self):
        return {}

    @property
    def weights(self):
        return [100]

    def on_left_click(self):
        return self.Cell.DEAD

    def on_right_click(self):
        return self.Cell.DEAD

    def colorize_cell(state, _):
        return (0, 0, 0)

    def colorize_env(self, _, hover):
        return (200, 200, 200) if hover else (255, 255, 255)

    def apply_rules(self, _, __):
        return self.Cell.DEAD

    def get_speed(self, state):
        return 1


def count(state: Enum, neighbours: Neighbours) -> int:
    return sum(1 for neighbour in neighbours.values() if neighbour.state == state)


class GameOfLife(BaseRules):
    """Game of life rules."""

    class Cell(Enum):
        DEAD = 0
        ALIVE = 1

    def __init__(self, *, survival: tuple[int, ...], birth: tuple[int, ...], richness: int, expand:int, divide:int, vein_ressources:int):
        self.survival = survival
        self.birth = birth
        self.richness = richness
        self.expand = expand
        self.divide = divide
        self.vein_ressources = vein_ressources

    @property
    def default_cell(self):
        return self.Cell.DEAD

    def spawn(self):
        cells = {}
        glider = [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)]
        self.spawn_veins(cells)
        return cells
    

    def spawn_veins(self, already_setted_cells : dict):
            print("ok")
            Veins.create_veins(self, (5,5), self.vein_ressources, already_setted_cells, Direction.E)

    @property
    def weights(self):
        return [0.5, 0.5]

    def on_left_click(self):
        return self.Cell.ALIVE

    def on_right_click(self):
        return self.Cell.DEAD

    def colorize_cell(self, state, hover):
        match (state, hover):
            case (self.Cell.ALIVE, True):
                return  (0, 150, 0)
            case (self.Cell.ALIVE, False):
                return (0, 255, 0)
            case (self.Cell.DEAD, True):
                return (200, 200, 200)
            case (self.Cell.DEAD, False):
                return (255, 255, 255)

    def apply_rules(self, current_state, neighbours):
        alive_count = count(self.Cell.ALIVE, neighbours)

        if current_state == self.Cell.ALIVE:
            return (self.Cell.ALIVE
                    if alive_count in self.survival
                    else self.Cell.DEAD)
        else:
            return (self.Cell.ALIVE
                    if alive_count in self.birth
                    else self.Cell.DEAD)


class ClassicGameOfLife(GameOfLife):
    name = "Jeu de la vie"

    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, ), richness=0)


class HighLife(GameOfLife):
    name = "Jeu de la vie (variante HighLife)"

    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, 6), richness=0)


class DayAndNight(GameOfLife):
    name = "Jeu de la vie (variante Day & Night)"

    def __init__(self):
        super().__init__(survival=(3, 4, 6, 7, 8), birth=(3, 6, 7, 8), richness=0)


class SurvivalOfTheEnvironment(GameOfLife):
    name = "Survivant de l'environnement"

    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, ), richness=80, expand=990, divide=9, vein_ressources = 5000)
    
    class Cell(Enum):
        DEAD = 0
        CANCER = 1
        HEALTHY = 2
        IMMUNE = 3

    class Env(Enum):
        EMPTY = 0
        NUTRIMENTS = 1
        VEIN = 2

    def colorize_cell(self, cell_state, hover):
            match cell_state:
                case self.Cell.DEAD:
                    return (200, 200, 200) if hover else (255, 255, 255)
                case self.Cell.CANCER:
                    return (50, 50, 50) if hover else (0, 0, 0)
                case self.Cell.HEALTHY:
                    return (0, 150, 0) if hover else (0, 255, 0)
                case self.Cell.IMMUNE:
                    return (0, 0, 150) if hover else (0, 0, 255)

    def colorize_env(self, env_state, hover):
        print("AAAAAAa", env_state.value)
        match (env_state.value, hover):
            case (self.Env.EMPTY.value, True):
                return  (200, 200, 200)
            case (self.Env.EMPTY.value, False):
                return (255, 255, 255)
            case (self.Env.NUTRIMENTS.value, True):
                print("la")
                return (0, 220, 150)
            case (self.Env.NUTRIMENTS.value, False):
                print("ici")
                return (0, 120, 50) 
            case (self.Env.VEIN.value, True):
                return (230, 0, 0)
            case (self.Env.VEIN.value, False):
                return (255, 0, 0)

class SquidGame(BaseRules):
    name = "Squid game"

    class Cell(Enum):
        DEAD = 0
        CANCER = 1
        HEALTHY = 2
        IMMUNE = 3

    class Env(Enum):
        EMPTY = 0
        NUTRIMENTS = 1

    @property
    def default_cell(self):
        return self.Cell.DEAD

    @property
    def default_env(self):
        return self.Env.EMPTY

    def is_cell_empty(self, cell):
        return cell == self.Cell.DEAD

    def is_env_empty(self, env):
        return env == self.Env.EMPTY

    def spawn(self):
        return {}

    @property
    def weights(self):
        return [5, 50, 35, 10]

    def on_left_click(self):
        return self.Cell.HEALTHY

    def on_right_click(self):
        return self.Cell.CANCER

    def colorize_cell(self, cell_state, hover):
        match cell_state:
            case self.Cell.DEAD:
                return (200, 200, 200) if hover else (255, 255, 255)
            case self.Cell.CANCER:
                return (50, 50, 50) if hover else (0, 0, 0)
            case self.Cell.HEALTHY:
                return (0, 150, 0) if hover else (0, 255, 0)
            case self.Cell.IMMUNE:
                return (0, 0, 150) if hover else (0, 0, 255)

    def colorize_env(self, env_state, hover):
        match (env_state, hover):
            case (self.Env.EMPTY, True):
                return  (200, 200, 200)
            case (self.Env.EMPTY, False):
                return (255, 255, 255)
            case (self.Env.NUTRIMENTS, True):
                return (0, 220, 150)
            case (self.Env.NUTRIMENTS, False):
                return (0, 120, 50)

    def apply_rules(self, current_state: Enum, neighbours: Neighbours) -> Enum:
        cancer_count = count(self.Cell.CANCER, neighbours)
        healthy_count = count(self.Cell.HEALTHY, neighbours)
        immune_count = count(self.Cell.IMMUNE, neighbours)

        match current_state:
            case self.Cell.HEALTHY:
                if cancer_count > 3:
                    return self.Cell.CANCER
                elif healthy_count > 6:
                    return self.Cell.IMMUNE
                else:
                    return self.Cell.HEALTHY
            case self.Cell.CANCER:
                if immune_count >= 1 or cancer_count >= 3:
                    return self.Cell.DEAD
                else:
                    return self.Cell.CANCER
            case self.Cell.DEAD:
                if cancer_count >= 5:
                    return self.Cell.CANCER
                elif healthy_count >= 4:
                    return self.Cell.HEALTHY
                else:
                    return self.Cell.DEAD
            case self.Cell.IMMUNE:
                if healthy_count >= 5:
                    return self.Cell.DEAD
                elif cancer_count >= 5:
                    return self.Cell.HEALTHY
                elif immune_count >= 5:
                    return self.Cell.DEAD
                else:
                    return self.Cell.IMMUNE

    def get_speed(self, cell):
        match cell:
            case self.Cell.CANCER:
                return 1
            case self.Cell.HEALTHY:
                return 2
            case self.Cell.IMMUNE:
                return 3
            case _:
                return 1
