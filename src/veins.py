import random as rnd
from enum import EnumType
import sys
from typing import Optional

from .direction import Direction
from .cell import Cell
from .types import Grid, Position, Rules


class Veins:
    def __init__(self, rules: Rules, expand: int, divide: int, vein_ressources: int):
        self.expand = expand
        self.divide = divide
        self.vein_ressources = vein_ressources

        self.default_cell = rules.default_cell
        self.vein_cell = rules.Env.VEIN
        self.nutriment_cell = rules.Env.NUTRIMENTS

    def spawn(self, current_cell: Position, last_direction: Direction) -> Grid:
        known_cells = {}
        self._spawn(current_cell, self.vein_ressources, known_cells, last_direction)
        return known_cells

    def _spawn(self,
               current_cell: Position,
               ressources_left: int,
               known_cells: Grid,
               last_direction: Direction) -> Grid:
        if ressources_left > 0:
            dice_roll = rnd.randint(1, 1000)
            if dice_roll <= self.expand:
                # print("EXPAND")
                known_cells[current_cell] = Cell(*current_cell, self.default_cell, self.vein_cell)
                ressources_left -= 1
                expanded_pos, last_direction = self.choose(current_cell, known_cells, last_direction)
                if expanded_pos is not None:
                    default_vein = Cell(*expanded_pos, self.default_cell, self.vein_cell)
                    current_vein = known_cells.get(expanded_pos, default_vein)
                    known_cells[(current_vein.x, current_vein.y)] = current_vein
                    known_cells[(current_vein.x, current_vein.y)].environment_state = self.vein_cell
                    ressources_left -= 1
                    for direction in Direction:
                        y, x = direction.get_coordinates()
                        if (current_vein.x + x, current_vein.y + y) not in known_cells:
                            nutrition_default_cell = Cell(current_vein.x + x, current_vein.y + y, self.default_cell, self.nutriment_cell)
                            nutrition_current_cell = known_cells.get((current_vein.x + x, current_vein.y + y), nutrition_default_cell)

                            known_cells[(current_vein.x + x, current_vein.y + y)] = nutrition_current_cell

                    self._spawn(expanded_pos, ressources_left, known_cells, last_direction)
            elif dice_roll <= self.divide + self.expand:
                # print("DIVIDE")
                divided_position1, last_direction1 = self.choose(current_cell, known_cells, last_direction)
                divided_position2, last_direction2 = self.choose(current_cell, known_cells, last_direction)

                known_cells[current_cell] = Cell(*current_cell, self.default_cell, self.vein_cell)

                if divided_position1 is not None and divided_position2 is not None:
                    default_vein1 = Cell(*divided_position1, self.default_cell, self.vein_cell)
                    default_vein2 = Cell(*divided_position2, self.default_cell, self.vein_cell)

                    current_vein1 = known_cells.get(divided_position1, default_vein1)
                    current_vein2 = known_cells.get(divided_position2, default_vein2)

                    known_cells[(current_vein1.x, current_vein1.y)] = current_vein1
                    known_cells[(current_vein2.x, current_vein2.y)] = current_vein2
                    ressources_left -= 2

                    self._spawn(divided_position1, ressources_left // 2, known_cells, last_direction1)
                    self._spawn(divided_position2, ressources_left // 2, known_cells, last_direction2)
                else:
                    ressources_left -= 1
                    self._spawn(current_cell, ressources_left, known_cells, last_direction)

            else:
                if ressources_left <= (self.vein_ressources / 1000):
                    # print("STOP")
                    return
                else:
                    self._spawn(current_cell, ressources_left, known_cells, last_direction)

    def choose(self, current_cell: Position, known_cells: dict, last_direction: Direction) -> tuple[Optional[Position], Direction]:
        #print("current cell ", current_cell)
        possible_directions = list(Direction)
        last_direction_index = possible_directions.index(last_direction)
        priority_possible_directions = [
            possible_directions[last_direction_index - 1],
            possible_directions[last_direction_index],
            possible_directions[(last_direction_index + 1) % 8],
        ]
        dice_roll = rnd.randint(1, 10,)
        while True:
            if dice_roll <= 99 and len(priority_possible_directions) != 0:
                if dice_roll <= 30 and last_direction in priority_possible_directions:
                    choice = last_direction
                else:
                    choice = rnd.choice(priority_possible_directions)
                    #print("direction aléatoire prioritaire", choice)
                priority_possible_directions.remove(choice)
                possible_directions.remove(choice)
                y, x = choice.get_coordinates()
                next_cell = (current_cell[0] + x,
                            current_cell[1] + y)
                #print("cellule pointee ", next_cell)
                if (next_cell not in known_cells or
                    known_cells[next_cell].environment_state != self.vein_cell):
                        return next_cell, choice

            elif len(possible_directions) != 0:
                choice = rnd.choice(possible_directions)
                #print("direction aléatoire", choice)
                possible_directions.remove(choice)
                y, x = choice.get_coordinates()
                next_cell = (current_cell[0] + x,
                            current_cell[1] + y)
                #print("cellule pointee ", next_cell)
                if (next_cell not in known_cells
                    or known_cells[next_cell].environment_state != self.vein_cell):
                        return next_cell, choice
            else:
                #print("Veine congestionnée")
                return None, last_direction
