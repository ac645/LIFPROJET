from enum import Enum, EnumType

class GameOfLifeState(Enum):
    DEAD = 0 # Valeur par défaut
    ALIVE = 1

class EnvironmentState(Enum):
    EMPTY = 0
    NUTRIMENTS = 1
    VEIN = 2