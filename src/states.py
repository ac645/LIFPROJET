from enum import Enum, EnumType

class GameOfLifeState(Enum):
    DEAD = 0 # Valeur par défaut
    CANCER = 1
    HEALTHY = 2
    IMMUNE = 3

class EnvironmentState(Enum):
    EMPTY = 0
    NUTRIMENTS = 1
    VEIN = 2