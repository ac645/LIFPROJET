"""Encapsulate rules."""

from collections.abc import Iterable
from enum import Enum
import random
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

    class Env(Enum):
        EMPTY = 0

    def __init__(self, *, survival: tuple[int, ...], birth: tuple[int, ...]):
        self.survival = survival
        self.birth = birth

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
            
    def colorize_env(self, _, hover):
        return (255,255,255)

    def apply_rules(self, current_cell, neighbours):
        alive_count = count(self.Cell.HEALTHY, neighbours)
        if current_cell.state == self.Cell.HEALTHY:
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

        self.veins = Veins(self, expand=990, divide=9, ressources=500, nutriment_radius=self.NUTRIMENT_RADIUS)

    def on_left_click(self):
        return self.Cell.HEALTHY

    @property
    def weights(self):
        return [5, 50, 35, 10]

    @property
    def has_environment(self) -> bool:
        return True

    def spawn(self):
        return self.veins.spawn((25, 20), Direction.E)

    def apply_rules(self, current_cell: Cell, neighbours: Neighbours) -> Cell:
        current_state = current_cell.state
        current_env = current_cell.environment_state

        nutrient_neighbors = sum(1 for n in neighbours.values()
                             if n.environment_state == self.Env.NUTRIMENTS)
        vein_neighbors = sum(1 for n in neighbours.values()
                           if n.environment_state == self.Env.VEIN)
        healthy_neighbors = count(self.Cell.HEALTHY, neighbours)
        cancer_neighbors = count(self.Cell.CANCER, neighbours)
        immune_neighbors = count(self.Cell.IMMUNE, neighbours)

        if current_state == self.Cell.HEALTHY:
            return self._handle_healthy_cell(
                current_env,
                healthy_neighbors,
                cancer_neighbors,
                nutrient_neighbors,
                vein_neighbors
            )
        elif current_state == self.Cell.CANCER:
            return self._handle_cancer_cell(
                current_env,
                cancer_neighbors,
                immune_neighbors,
                nutrient_neighbors
            )
        elif current_state == self.Cell.IMMUNE:
            return self._handle_immune_cell(
                current_env,
                healthy_neighbors,
                immune_neighbors,
                cancer_neighbors,
                vein_neighbors
            )
        else:
            return self._handle_dead_cell(
                current_env,
                healthy_neighbors,
                cancer_neighbors,
                immune_neighbors,
                nutrient_neighbors,
                vein_neighbors
            )

    def _handle_healthy_cell(self, env, healthy, cancer, nutrients, veins):
        """Logic for healthy cells"""
        base_survival = 2 <= healthy <= 3

        if env == self.Env.NUTRIMENTS:
            # nutrition boost: extended survival
            if cancer >= 2:
                return self.Cell.DEAD
            if nutrients >= 3:
                return self.Cell.HEALTHY
            # nutriment consumption
            return self.Cell.HEALTHY if base_survival or healthy >= 1 else self.Cell.DEAD

        elif env == self.Env.VEIN:
            # vascular propagation
            if 1 <= healthy <= 4 and veins >= 2:
                return self.Cell.IMMUNE
            return self.Cell.DEAD

        else:  # empty environment
            return self.Cell.HEALTHY if base_survival else self.Cell.DEAD

    def _handle_cancer_cell(self, env, cancer, immune, nutrients):
        """Logic for cancer cells"""
        if immune >= 3:  # immune suppression
            return self.Cell.IMMUNE

        if env == self.Env.VEIN:
            # vascular metastasis
            return self.Cell.CANCER if cancer >= 1 else self.Cell.DEAD

        if nutrients > 2:  # accelerated tumor growth
            return self.Cell.CANCER

        return self.Cell.CANCER if 1 <= cancer <= 3 else self.Cell.DEAD

    def _handle_immune_cell(self, env, healthy, immune, cancer, veins):
        """Logic for immune cells"""
        if immune >= 5:
            return self.Cell.DEAD
        if cancer >= 2:  # anti-tumor response
            return self.Cell.IMMUNE
        if healthy >= 5 and env == self.Env.NUTRIMENTS:
            return self.Cell.HEALTHY

        if env == self.Env.VEIN and veins >= 2 and immune >= 2:
            # blood circulation
            return self.Cell.DEAD

        return self.Cell.IMMUNE if immune >= 1 else self.Cell.DEAD

    def _handle_dead_cell(self, env, healthy, cancer, immune, nutrients, veins):
        """Logic of cellular birth"""
        if env == self.Env.NUTRIMENTS:
            # tissue regeneration
            if immune >= 3:
                return self.Cell.IMMUNE
            if cancer >= 2:
                return self.Cell.CANCER
            if 2 <= healthy <= 4:
                return self.Cell.HEALTHY
            if healthy >= 6:
                return self.Cell.CANCER
            if nutrients >= 3:
                return random.choices([self.Cell.HEALTHY, self.Cell.IMMUNE, self.Cell.CANCER],
                                     weights=[85, 15, 1]
                                     )[0]

        elif env == self.Env.VEIN:
            # vascular colonization
            if cancer >= 2 and veins >= 1:
                return self.Cell.CANCER
            if healthy >= 5:
                return self.Cell.IMMUNE

        # random birth
        """if random.randint(1, 100) == 1:
            return random.choices(
                [self.Cell.HEALTHY, self.Cell.CANCER, self.Cell.IMMUNE],
                weights=[1, 1, 1]
            )[0]"""

        return self.Cell.DEAD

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

    def get_speed(self, state):
        speeds = {
            self.Cell.HEALTHY: 1,
            self.Cell.CANCER: 1,
            self.Cell.IMMUNE: 1,
            self.Cell.DEAD: 1
        }
        return speeds.get(state, 1)

    def colorize_env(self, env_state, hover):
        colors = {
            self.Env.EMPTY: (255, 255, 255),
            self.Env.NUTRIMENTS: (0, 200, 0),
            self.Env.VEIN: (255, 0, 0)
        }
        base = colors[env_state]
        return ((base[0]-50)%255, (base[1]-50)%255, (base[2]-50)%255) if hover else base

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

    def apply_rules(self, current_cell: Cell, neighbours: Neighbours) -> Enum:
        cancer_count = count(self.Cell.CANCER, neighbours)
        healthy_count = count(self.Cell.HEALTHY, neighbours)
        immune_count = count(self.Cell.IMMUNE, neighbours)

        match current_cell.state:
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
            
    @property
    def has_environment(self) -> bool:
        return True
