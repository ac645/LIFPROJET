"""Encapsulate rules."""

from collections.abc import Iterable
from enum import Enum

from .cell import Cell
from .direction import Direction
from .types import Grid, Neighbours, Position
from .veins import Veins


class BaseRules:
    """Base rules with only one dead state for cell and env."""
    name = "Base rules"

    class Cell(Enum):
        DEAD = 0

    class Env(Enum):
        EMPTY = 0

    def __init__(self,
                 vein_expand: int = 0,
                 vein_divide: int = 0,
                 vein_ressources: int = 0):
        self.expand = vein_expand
        self.divide = vein_divide
        self.vein_ressources = vein_ressources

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

    def colorize_cell(self, _):
        return (0, 0, 0)

    def colorize_env(self, _, hover):
        return (200, 200, 200) if hover else (255, 255, 255)

    def apply_rules(self, _, __):
        return self.Cell.DEAD

    def get_speed(self, state):
        return 1

    @property
    def has_environment(self) -> bool:
        return False


def count(state: Enum, neighbours: Neighbours) -> int:
    return sum(1 for neighbour in neighbours.values() if neighbour.state == state)


class GameOfLife(BaseRules):
    """Game of life rules."""

    class Cell(Enum):
        DEAD = 0
        HEALTHY = 1

    def __init__(self, *, survival: tuple[int, ...], birth: tuple[int, ...]):
        self.survival = survival
        self.birth = birth

    @property
    def default_cell(self):
        return self.Cell.DEAD

    def spawn_healthy(self, positions: Iterable[Position]) -> Grid:
        return {position: Cell(*position, self.Cell.HEALTHY, self.Env.EMPTY)
                    for position in positions}

    def spawn(self):
        # A glider in the upper left corner.
        glider = self.spawn_healthy(((1, 0), (2, 1), (0, 2), (1, 2), (2, 2)))
        # A pulsar.
        pulsar = self.spawn_healthy((x + 20, y + 20)
                                     for (x, y) in
                                     ((4, 2), (5, 2), (6, 2), (10, 2), (11, 2), (12, 2),
                                      (2, 4), (7, 4), (9, 4), (14, 4),
                                      (2, 5), (7, 5), (9, 5), (14, 5),
                                      (2, 6), (7, 6), (9, 6), (14, 6),
                                      (4, 7), (5, 7), (6, 7), (10, 7), (11, 7), (12, 7),
                                      (4, 9), (5, 9), (6, 9), (10, 9), (11, 9), (12, 9),
                                      (2, 10), (7, 10), (9, 10), (14, 10),
                                      (2, 11), (7, 11), (9, 11), (14, 11),
                                      (2, 12), (7, 12), (9, 12), (14, 12),
                                      (4, 14), (5, 14), (6, 14), (10, 14), (11, 14), (12, 14)))

        return glider | pulsar

    @property
    def weights(self):
        return [0.5, 0.5]

    def on_left_click(self):
        return self.Cell.HEALTHY

    def on_right_click(self):
        return self.Cell.DEAD

    def colorize_cell(self, state, hover):
        match (state, hover):
            case (self.Cell.HEALTHY, True):
                return  (0, 150, 0)
            case (self.Cell.HEALTHY, False):
                return (0, 255, 0)
            case (self.Cell.DEAD, True):
                return (200, 200, 200)
            case (self.Cell.DEAD, False):
                return (255, 255, 255)

    def apply_rules(self, current_state, neighbours):
        alive_count = count(self.Cell.HEALTHY, neighbours)

        if current_state == self.Cell.HEALTHY:
            return (self.Cell.HEALTHY
                    if alive_count in self.survival
                    else self.Cell.DEAD)
        else:
            return (self.Cell.HEALTHY
                    if alive_count in self.birth
                    else self.Cell.DEAD)


class ClassicGameOfLife(GameOfLife):
    name = "Jeu de la vie"

    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, ))


class HighLife(GameOfLife):
    name = "Jeu de la vie (variante HighLife)"

    def __init__(self):
        super().__init__(survival=(2, 3), birth=(3, 6))


class DayAndNight(GameOfLife):
    name = "Jeu de la vie (variante Day & Night)"

    def __init__(self):
        super().__init__(survival=(3, 4, 6, 7, 8), birth=(3, 6, 7, 8))


class SurvivalOfTheEnvironment(ClassicGameOfLife):
    name = "Survivant de l'environnement"

    NUTRIMENT_RADIUS = 3 # radius of nutriments around veins (-1 for no nutriments, 0 for a unique nutriment around the vein, and so on)

    class Cell(Enum):
        DEAD = 0
        CANCER = 1
        HEALTHY = 2
        IMMUNE = 3

    class Env(Enum):
        EMPTY = 0
        NUTRIMENTS = 1
        VEIN = 2

    def __init__(self):
        BaseRules.__init__(self, )
        ClassicGameOfLife.__init__(self)

        self.veins = Veins(self, expand=990, divide=9, ressources=5000, nutriment_radius=self.NUTRIMENT_RADIUS)

    @property
    def weights(self):
        return [5, 50, 35, 10]
    
    @property
    def has_environment(self) -> bool:
        return True

    def spawn(self):
        return self.veins.spawn((25, 20), Direction.E)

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
                return (150, 255, 150)
            case (self.Env.NUTRIMENTS, False):
                return (90, 200, 90)
            case (self.Env.VEIN, True):
                return (230, 0, 0)
            case (self.Env.VEIN, False):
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
