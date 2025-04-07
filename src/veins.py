import random as rnd
import sys

from .direction import Direction
from .types import Grid, Position
from .cell import Cell


class WithRecursionLimit:
    def __init__(self, limit: int):
        self.tmp_limit = limit

    def __enter__(self):
        self.old_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(self.tmp_limit)

    def __exit__(self, _type, _value, _traceback):
        sys.setrecursionlimit(self.old_limit)


class Veins:
    def __init__(self,
                 rules,
                 *,
                 expand : int,
                 divide : int,
                 ressources : int,
                 nutriment_radius: int):
        """
        expand: probability out of 1000 for the vein to progress
        divide: probability ou  t of 1000 for the vein to split in two
        ressources: maximum number of possible veins

        We assume that (expand + divide) < 1000 because the remaining
        probability is used to determine whether or not the vein abruptly stops
        """
        self.expand = expand
        self.divide = divide
        self.ressources = ressources
        self.nutriment_radius = nutriment_radius


        self.default_cell = rules.default_cell
        self.vein_cell = rules.Env.VEIN
        self.nutriment_cell = rules.Env.NUTRIMENTS

    def spawn(self, current_cell: Position, last_direction: Direction) -> Grid:
        with WithRecursionLimit(self.ressources):
            known_cells = {}
            self._spawn(current_cell, self.ressources, known_cells, last_direction)
            return known_cells

    def _spawn(self,
               current_cell: Position,
               ressources_left: int,
               known_cells: Grid,
               last_direction: Direction) -> None:
        """
        Adds veins and nutriments recursively
        depending on previously set probabilities and if there are ressources left
        There are 3 cases:
        - EXPAND
            For 1 ressource, we call _choose()
            We set the environment of the chosen cell to VEIN
            Then we set the environment of neighbouring cells to NUTRIMENT
            Finally, we call create_veins() on that chosen cell
        - DIVIDE
            For 2 ressources, we call _choose() twice
            We set the environment of both of those cells to VEIN
            Finally, we call create_veins() on both of those cells
        - STOP
            If the ressources left are a thousandth of ressources,
            then the vein stops at that cell
        """
        if ressources_left > 0:
            dice_roll = rnd.randint(1, 1000)
            if dice_roll <= self.expand:
                #print("EXPAND")
                known_cells[current_cell] = Cell(*current_cell, self.default_cell, self.vein_cell)

                expand_pos, last_direction = self._choose(current_cell, known_cells, last_direction)

                if expand_pos is not None:
                    default_vein = Cell(*expand_pos, self.default_cell, self.vein_cell)
                    current_vein = known_cells.get(expand_pos, default_vein)

                    known_cells[current_vein.position] = current_vein
                    known_cells[current_vein.position].environment_state = self.vein_cell

                    ressources_left -= 1
                    self._spread_nutriments(expand_pos, known_cells)
                    self._spawn(expand_pos, ressources_left, known_cells, last_direction)

            elif dice_roll <= self.divide + self.expand:
                #print("DIVIDE")
                divided_position1, last_direction1 = self._choose(current_cell, known_cells, last_direction)
                divided_position2, last_direction2 = self._choose(current_cell, known_cells, last_direction)

                known_cells[current_cell] = Cell(*current_cell, self.default_cell, self.vein_cell)

                if divided_position1 is not None and divided_position2 is not None:
                    default_vein1 = Cell(*divided_position1,
                                         self.default_cell,
                                         self.vein_cell)
                    default_vein2 = Cell(*divided_position2,
                                         self.default_cell,
                                         self.vein_cell)

                    current_vein1 = known_cells.get(divided_position1,
                                                     default_vein1)
                    current_vein2 = known_cells.get(divided_position2,
                                                     default_vein2)

                    known_cells[current_vein1.position] = current_vein1
                    known_cells[current_vein2.position] = current_vein2

                    ressources_left -= 2

                    self._spawn(divided_position1, ressources_left // 2, known_cells, last_direction1)
                    self._spawn(divided_position2, ressources_left // 2, known_cells, last_direction2)
                else:
                    ressources_left -= 1

                    self._spawn(current_cell, ressources_left, known_cells, last_direction)

            else:
                if ressources_left <= (self.ressources / 1000):
                    #print("STOP")
                    return
                else:
                    self._spawn(current_cell, ressources_left, known_cells, last_direction)

    def _choose(self,
                current_cell: Position,
                known_cells: Grid,
                last_direction: Direction) -> tuple[Position, Direction]:
        """
        Returns the position of a cell and it's direction relative to the current cell
        It is more likely to return a position in a direction similar to the previous one
        If all neighbours have already been set, return None for Position, this case is handled by
        create_veins() that will NOT expand or divide on this cell
        """
        #print("current cell ", current_cell)
        possible_directions = list(Direction)
        last_direction_index = possible_directions.index(last_direction)

        priority_possible_directions = [
            possible_directions[last_direction_index - 1],
            possible_directions[last_direction_index],
            possible_directions[(last_direction_index + 1) % 8],
        ]

        dice_roll = rnd.randint(1, 100)

        while True:
            if dice_roll <= 99 and len(priority_possible_directions) != 0:
                if dice_roll <= 15 and last_direction in priority_possible_directions:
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
                    known_cells[(next_cell[0], next_cell[1])].environment_state != self.vein_cell):
                        return next_cell, choice

            elif len(possible_directions) != 0:
                choice = rnd.choice(possible_directions)
                #print("direction aléatoire", choice)
                possible_directions.remove(choice)
                y, x = choice.get_coordinates()
                next_cell = (current_cell[0] + x,
                            current_cell[1] + y)
                #print("cellule pointee ", next_cell)
                if (next_cell not in known_cells or
                    known_cells[(next_cell[0], next_cell[1])].environment_state != self.vein_cell):
                        return next_cell, choice
            else:
                #print("Veine congestionnée")
                return None, last_direction
            
    def _spread_nutriments(self, start_cell: Position, known_cells: Grid):
        """Spread in concentric layers around the vein"""
        from collections import deque

        queue = deque()
        queue.append((start_cell, 0))  # (position, distance)
        visited = set()

        while queue:
            current_pos, distance = queue.popleft()
            
            if distance > self.nutriment_radius:
                continue

            for direction in Direction:
                dx, dy = direction.get_coordinates()
                nx, ny = current_pos[0] + dx, current_pos[1] + dy
                next_pos = (nx, ny)

                if next_pos in visited:
                    continue
                visited.add(next_pos)

                # don't crush existing veins
                existing = known_cells.get(next_pos)
                if existing and existing.environment_state == self.vein_cell:
                    continue

                # create/update cell
                cell = known_cells.get(next_pos, Cell(nx, ny, self.default_cell, self.nutriment_cell))
                cell.environment_state = self.nutriment_cell
                known_cells[next_pos] = cell

                queue.append((next_pos, distance + 1))