import random as rnd
from .states import EnvironmentState, GameOfLifeState
from .direction import Direction
from .types import Position
from .cell import Cell


class Veins:
    def __init__(self, expand : int, divide : int, vein_ressources : int):
        self.expand = expand
        self.divide = divide 
        self.vein_ressources = 15

    def create_veins(self, current_cell : Position, ressources_left : int, known_cells : dict):
        if ressources_left >= 0:
            dice_roll = rnd.randint(1, 100)
            if dice_roll <= self.expand:  ## TODO : Implémenter les dice rolls, faut il enlever l'init de la class veins ?
                print("EXPAND")
                expanded_position = Veins.choose_vein(self, current_cell, known_cells)
                if expanded_position != None:
                    default_vein = Cell(expanded_position[0], expanded_position[1], 
                                        GameOfLifeState.DEAD, EnvironmentState.VEIN)
                    current_vein = known_cells.get((expanded_position[0], expanded_position[1])
                                                   , default_vein)
                    known_cells[(current_vein.x, current_vein.y)] = current_vein
                    ressources_left -= 1
                    Veins.create_veins(self, expanded_position, ressources_left, known_cells)
            elif dice_roll <= self.divide + self.expand:
                print("DIVIDE")
                divided_position1 = Veins.choose_vein(self, current_cell, known_cells)
                divided_position2 = Veins.choose_vein(self, current_cell, known_cells)
                if divided_position1 != None and divided_position2 != None:
                    default_vein = [Cell(divided_position1[0], divided_position1[1], 
                                        GameOfLifeState.DEAD, EnvironmentState.VEIN),
                                    Cell(divided_position2[0], divided_position2[1], 
                                        GameOfLifeState.DEAD, EnvironmentState.VEIN)]
                    current_vein = [known_cells.get((divided_position1[0], divided_position1[1])
                                                   , default_vein),
                                    known_cells.get((divided_position2[0], divided_position2[1])
                                    , default_vein)]
                    ## TODO FINIR LE DIVIDE
                else:
                    Veins.create_veins(self, current_cell, ressources_left, known_cells)

            else:
                print("STOP")
                return
            
    def choose_vein(self, current_cell : Position, known_cells : dict) -> Position:
        print("current cell ", current_cell)
        possible_directions = list(Direction)
        while True:
            if len(possible_directions) != 0:
                choix = rnd.choice(possible_directions)
                print("direction aléatoire", choix)
                possible_directions.remove(choix)
                x, y = choix.get_coordinates()
                next_cell = (current_cell[0] + x,
                            current_cell[1] + y)
                print("cellule pointee ", next_cell)
                if (next_cell not in known_cells or 
                    known_cells[(next_cell[0], next_cell[1])].environment_state != EnvironmentState.VEIN):
                        return next_cell
                else:
                    return None


            #if next_cell not in known_cells:
            #    known_cells[next_cell] = [GameOfLifeState.DEAD, EnvironmentState.VEIN]
            #    isCellChosen = True
            #elif known_cells[next_cell][1] != EnvironmentState.VEIN:
            #    known_cells[next_cell][1] = EnvironmentState.VEIN                  