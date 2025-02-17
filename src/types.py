from enum import Enum

from .cell import Cell


Position = tuple[int, int]
Color = tuple[int, int, int]
Neighbours = dict[Enum, Cell]
Grid = dict[Position, Cell]
