import random as rnd
from .states import EnvironmentState, GameOfLifeState
from .direction import Direction
from .types import Position
from .cell import Cell


class Veins:
    def __init__(self, expand : int, divide : int, vein_ressources : int):
        self.expand = expand
        self.divide = divide 
        self.vein_ressources = vein_ressources

    def create_veins(self, current_cell : Position, ressources_left : int, known_cells : dict, last_direction : Direction):
        #print("Ressources:", ressources_left)
        if ressources_left > 0:
            dice_roll = rnd.randint(1, 1000)
            if dice_roll <= self.expand:
                #print("EXPAND")
                known_cells[(current_cell[0], current_cell[1])] = Cell(current_cell[0], current_cell[1], GameOfLifeState.DEAD, EnvironmentState.VEIN)
                ressources_left -= 1
                expanded_position, last_direction = Veins.choose_vein(self, current_cell, known_cells, last_direction)
                if expanded_position != None:
                    default_vein = Cell(expanded_position[0], expanded_position[1], 
                                        GameOfLifeState.DEAD, EnvironmentState.VEIN)
                    current_vein = known_cells.get((expanded_position[0], expanded_position[1])
                                                   , default_vein)
                    known_cells[(current_vein.x, current_vein.y)] = current_vein
                    known_cells[(current_vein.x, current_vein.y)].environment_state = EnvironmentState.VEIN
                    ressources_left -= 1
                    for direction in Direction:
                        y, x = direction.get_coordinates()
                        if (current_vein.x + x, current_vein.y + y) not in known_cells:
                            nutrition_default_cell = Cell(current_vein.x + x, current_vein.y + y,
                                                 GameOfLifeState.DEAD, EnvironmentState.NUTRIMENTS)
                            nutrition_current_cell = known_cells.get((current_vein.x + x, current_vein.y + y)
                                                   , nutrition_default_cell)
                            known_cells[(current_vein.x + x, current_vein.y + y)] = nutrition_current_cell

                    Veins.create_veins(self, expanded_position, ressources_left, known_cells, last_direction)
            elif dice_roll <= self.divide + self.expand:
                #print("DIVIDE") 
                divided_position1, last_direction1 = Veins.choose_vein(self, current_cell, 
                                                                       known_cells, last_direction)
                divided_position2, last_direction2 = Veins.choose_vein(self, current_cell, 
                                                                       known_cells, last_direction)
                known_cells[(current_cell[0], current_cell[1])] = Cell(current_cell[0], current_cell[1], GameOfLifeState.DEAD, EnvironmentState.VEIN)

                if divided_position1 != None and divided_position2 != None:
                    default_vein1 = Cell(divided_position1[0], divided_position1[1], 
                                        GameOfLifeState.DEAD, EnvironmentState.VEIN)
                    default_vein2 = Cell(divided_position2[0], divided_position2[1], 
                                        GameOfLifeState.DEAD, EnvironmentState.VEIN)
                    current_vein1 = known_cells.get((divided_position1[0], divided_position1[1])
                                                    , default_vein1)
                    current_vein2 = known_cells.get((divided_position2[0], divided_position2[1])
                                                    , default_vein2)
                    known_cells[(current_vein1.x, current_vein1.y)] = current_vein1
                    known_cells[(current_vein2.x, current_vein2.y)] = current_vein2
                    ressources_left -= 2

                    Veins.create_veins(self, divided_position1, ressources_left // 2, known_cells, last_direction1)
                    Veins.create_veins(self, divided_position2, ressources_left // 2, known_cells, last_direction2)
                else:
                    ressources_left -= 1
                    Veins.create_veins(self, current_cell, ressources_left, known_cells, last_direction)

            else:
                if ressources_left <= (self.vein_ressources / 1000):
                    #print("STOP")
                    return
                else :
                    Veins.create_veins(self, current_cell, ressources_left, known_cells, last_direction)
            
    def choose_vein(self, current_cell : Position, known_cells : dict, 
                    last_direction : Direction) -> {Position, Direction}:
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
                if dice_roll <= 30 and last_direction in priority_possible_directions:
                    choix = last_direction
                else:
                    choix = rnd.choice(priority_possible_directions)
                    #print("direction aléatoire prioritaire", choix)
                priority_possible_directions.remove(choix)
                possible_directions.remove(choix)
                y, x = choix.get_coordinates()
                next_cell = (current_cell[0] + x,
                            current_cell[1] + y)
                #print("cellule pointee ", next_cell)
                if (next_cell not in known_cells or 
                    known_cells[(next_cell[0], next_cell[1])].environment_state != EnvironmentState.VEIN):
                        return next_cell, choix
            
            elif len(possible_directions) != 0:
                choix = rnd.choice(possible_directions)
                #print("direction aléatoire", choix)
                possible_directions.remove(choix)
                y, x = choix.get_coordinates()
                next_cell = (current_cell[0] + x,
                            current_cell[1] + y)
                #print("cellule pointee ", next_cell)
                if (next_cell not in known_cells or 
                    known_cells[(next_cell[0], next_cell[1])].environment_state != EnvironmentState.VEIN):
                        return next_cell, choix
            else:
                #print("Veine congestionnée")
                return None, last_direction