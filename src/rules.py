"""Encapsulate rules. Rules are essentially ."""
from enum import Enum, EnumType
import random

from .types import Color, Neighbours, Position
from .veins import Veins
from .states import GameOfLifeState as States, EnvironmentState
from .cell import Cell
from .direction import Direction



class Rules:
    name = "Default rules."

    class DefaultEnvState(Enum):
        EMPTY = 0

    class DefaultCellState(Enum):
        DEAD = 0

    def is_considered_empty(self, state: Enum) -> bool:
        return state == self.DefaultEnvState.EMPTY

    @property
    def states(self) -> EnumType:
        """Must return all states that a cell can have."""
        return self.DefaultCellState

    @property
    def default_state(self):
        return list(self.states)[0]

    @property
    def env_states(self) -> EnumType:
        """Must return all states that environment can have."""
        return self.DefaultEnvState

    @property
    def default_environment_state(self):
        return list(self.env_states)[0]

    @property
    def weights(self) -> list[int]:
        """Returns the weights associated with states."""
        return [100]

    @property
    def spawn(self) -> dict[Position, list[Enum]]:
        """Default grid configuration (can be an empty list)."""
        return []

    @property
    def spawn_food(self, already_setted_cells : dict):
        """Give certain cells the Nutritious state"""
        ...

    @property
    def spawn_veins(self, already_setted_cells : dict):
        """Give certain cells the vein state"""
        ...

    def on_left_click(self) -> Enum:
        """Give a state to a cell when the left mouse button is clicked."""
        ...

    def on_right_click(self) -> Enum:
        """Give a state to a cell when the right mouse button is clicked."""
        ...

    def colorize_cell(state: Enum, hover: bool) -> Color:
        return (0, 0, 0)

    def colorize_env(self, env_state: Enum, hover: bool) -> Color:
        """Colours a cell depending of its state and hover status."""
        return (200, 200, 200) if hover else (255, 255, 255)

    def apply_rules(self, current_state: Enum, neighbours: Neighbours, current_environment_state: Enum) -> list[Enum]:
        """Give the next cell's state according its neighbourhood"""
        return self.DefaultCellState.DEAD

def count(state: Enum, neighbours: Neighbours) -> int:
    return sum(1 for neighbour in neighbours.values() if hasattr(neighbour, 'state') 
               and neighbour.state == state)

class GameOfLife(Rules):
    """Game of life rules."""

    def __init__(self, *, survival: tuple[int, ...], birth: tuple[int, ...], richness: int,  expand: int, divide: int, vein_ressources: int):
        self.survival = survival
        self.birth = birth
        self.richness = richness
        self.expand = expand
        self.divide = divide
        self.vein_ressources = vein_ressources

    def is_considered_empty(self, state: Enum) -> bool:
        return state == States.DEAD

    @property
    def states(self) -> EnumType:
        return States

    @property
    def default_state(self):
        return States.DEAD

    @property
    def weights(self) -> list[int]:
        return [0.25, 0.25, 0.25, 0.25]

    @property
    def spawn(self) -> dict[Cell]:
        cells = {

                    (1, 0): Cell(1,0, States.HEALTHY, EnvironmentState.EMPTY), 
                    (2, 1): Cell(2,1, States.HEALTHY, EnvironmentState.EMPTY), 
                    (0, 2): Cell(0,2, States.HEALTHY, EnvironmentState.EMPTY), 
                    (1, 2): Cell(1,2, States.HEALTHY, EnvironmentState.EMPTY), 
                    (2, 2): Cell(2,2, States.HEALTHY, EnvironmentState.EMPTY)
                }
        #self.spawn_food(cells)
        self.spawn_veins(cells)         
        return cells
#
#    def spawn_food(self, already_setted_cells : dict):
#        while self.richness > 0:
#            (x, y) = (random.randint(0,50), random.randint(0,50))
#            if (x, y) not in already_setted_cells:
#                already_setted_cells[(x, y)] = Cell(x, y, States.DEAD, EnvironmentState.NUTRIMENTS)
#                self.richness -= 1
#            else:
#                if already_setted_cells[(x, y)].environment_state == EnvironmentState.EMPTY:
#                    already_setted_cells[(x, y)].environment_state = EnvironmentState.NUTRIMENTS
#
    def spawn_veins(self, already_setted_cells : dict):
            Veins.create_veins(self, (5,5), self.vein_ressources, already_setted_cells, Direction.E)

    def on_left_click(self) -> Enum:
        return States.HEALTHY

    def on_right_click(self) -> Enum:
        return States.DEAD

    def apply_rules(self, current_state: Enum, neighbours: Neighbours, current_environment_state: Enum) -> list[Enum]:
        HEALTHY_count = sum(1 for neighbour in neighbours.values()
                              if neighbour.state == States.HEALTHY)

        if current_state == States.HEALTHY:
            return [(States.HEALTHY
                    if HEALTHY_count in self.survival
                    else States.DEAD),
                    current_environment_state]
        else:
            return [(States.HEALTHY
                    if HEALTHY_count in self.birth
                    else States.DEAD),
                    current_environment_state]

    def colorize_cell(self, cell_state: Enum, hover: bool) -> Color:
        match cell_state:
            case States.DEAD:
                return (200, 200, 200) if hover else (255, 255, 255)
            case States.CANCER:
                return (50, 50, 50) if hover else (0, 0, 0)
            case States.HEALTHY:
                return (0, 150, 0) if hover else (0, 255, 0)
            case States.IMMUNE:
                return (0, 0, 150) if hover else (0, 0, 255)
            case _:
                return (128, 128, 128)

    def colorize_env(self, env_state : Enum, hover: bool) -> Color:
        match (env_state, hover):
            case (EnvironmentState.EMPTY, True):
                return  (200, 200, 200)
            case (EnvironmentState.EMPTY, False):
                return (255, 255, 255)
            case (EnvironmentState.NUTRIMENTS, True):
                return (190, 255, 190)
            case (EnvironmentState.NUTRIMENTS, False):
                return (150, 200, 150)     
            case (EnvironmentState.VEIN, True):
                return (200, 0, 0)
            case (EnvironmentState.VEIN, False):
                return (255, 0, 0)

    def apply_rules(self, current_state: Enum, neighbours: Neighbours, current_environment_state: Enum) -> list[Enum]:
        HEALTHY_count = count(States.HEALTHY, neighbours)

        if current_state == States.HEALTHY:
            return [(States.HEALTHY
                    if HEALTHY_count in self.survival   
                    else States.DEAD),
                    current_environment_state]
        else:
            return [(States.HEALTHY
                    if HEALTHY_count in self.birth
                    else States.DEAD),
                    current_environment_state]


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
        super().__init__(survival=(2, 3), birth=(3, ), richness=0, expand=990, divide=9, vein_ressources = 5000)

    @property
    def env_states(self) -> EnumType:
        return EnvironmentState

    @property
    def default_state(self) -> Enum:
        return list(self.states)[0]
    
    @property
    def default_environment_state(self) -> Enum:
        return list(self.env_states)[0]
    
    def apply_rules(self, current_state: Enum, neighbours: Neighbours, current_environment_state: Enum) -> list[Enum]:
        HEALTHY_count = count(States.HEALTHY, neighbours)
        if current_state == States.HEALTHY:
            return [(States.HEALTHY
                    if HEALTHY_count in self.survival   
                    else States.DEAD),
                    current_environment_state]
        else:
            return [(States.HEALTHY
                    if HEALTHY_count in self.birth
                    else States.DEAD),
                    current_environment_state]
    


class SquidGame:
    name = "Squid game"

    def __init__(self):
        ...

    def is_considered_empty(self, state: Enum) -> bool:
        return state == States.DEAD

    @property
    def states(self) -> EnumType:
        return States

    @property
    def env_states(self) -> EnumType:
        return EnvironmentState

    @property
    def default_state(self) -> Enum:
        return list(self.states)[0]

    @property
    def default_environment_state(self) -> Enum:
        return list(self.env_states)[0]

    @property
    def weights(self) -> list[int]:
        return [5, 50, 35, 10]

    @property
    def spawn(self) :
        return []
    def on_left_click(self) -> Enum:
        return States.HEALTHY
    def on_right_click(self) -> Enum:
        return States.CANCER

    def cell_color(self, state: Enum, _: bool) -> Color:
        match state:
            case States.DEAD:
                return (255, 255, 255)
            case States.CANCER:
                return (0, 0, 0)
            case States.HEALTHY:
                return (0, 255, 0)
            case States.IMMUNE:
                return (0, 0, 255)

    def colorize_cell(self, cell_state: Enum, hover: bool) -> Color:
        match cell_state:
            case States.DEAD:
                return (200, 200, 200) if hover else (255, 255, 255)
            case States.CANCER:
                return (50, 50, 50) if hover else (0, 0, 0)
            case States.HEALTHY:
                return (0, 150, 0) if hover else (0, 255, 0)
            case States.IMMUNE:
                return (0, 0, 150) if hover else (0, 0, 255)
            case _:
                return (128, 128, 128)

    def colorize_env(self, env_state : Enum, hover: bool) -> Color:
        match (env_state, hover):
            case (EnvironmentState.EMPTY, True):
                return  (200, 200, 200)
            case (EnvironmentState.EMPTY, False):
                return (255, 255, 255)
            case (EnvironmentState.NUTRIMENTS, True):
                return (0, 220, 150)
            case (EnvironmentState.NUTRIMENTS, False):
                return (0, 120, 50)
            case (EnvironmentState.VEIN, True):
                return (200, 0, 0)
            case (EnvironmentState.VEIN, False):
                return (255, 0, 0)

    def apply_rules(self, current_state: Enum, neighbours: Neighbours, current_environment_state: Enum) -> list[Enum]:
         cancer_count = count(States.CANCER, neighbours)
         healthy_count = count(States.HEALTHY, neighbours)
         immune_count = count(States.IMMUNE, neighbours)
         match current_state:
             case States.HEALTHY:
                 if cancer_count > 3:
                     return States.CANCER
                 elif healthy_count > 6:
                     return States.IMMUNE
                 else:
                     return States.HEALTHY
             case States.CANCER:
                 if immune_count >= 1 or cancer_count >= 3:
                     return States.DEAD
                 else:
                     return States.CANCER
             case States.DEAD:
                 if cancer_count >= 5:
                     return States.CANCER
                 elif healthy_count >= 4:
                     return States.HEALTHY
                 else:
                     return States.DEAD
             case States.IMMUNE:
                 if healthy_count >= 5:
                     return States.DEAD
                 elif cancer_count >= 5:
                     return States.HEALTHY
                 elif immune_count >= 5:
                     return States.DEAD
                 else:
                     return States.IMMUNE
