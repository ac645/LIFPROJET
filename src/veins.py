import random as rnd

from .states import EnvironmentState, GameOfLifeState

from .direction import Direction

from .types import Position

class Veins:
    def __init__(self, expand : int, divide : int, vein_ressources : int):
        self.expand = expand
        self.divide = divide 
        self.vein_ressources = 15

    def create_vein(self, current_cell : Position, ressources_left : int, known_cells : dict):
        if ressources_left > 0:
            dice_roll = rnd.randint(1, 100)
            if dice_roll <= self.expand:  ## TODO : Implémenter les dice rolls, faut il enlever l'init de la class veins ?
                print("EXPAND")
                return
            elif dice_roll <= self.divide:
                print("DIVIDE")
                return    
            else:
                print("STOP")
                return
            
    def choose_vein(self, current_cell : Position, known_cells : dict) -> Position:
        print("current cell ", current_cell)
        while True:
            choix = rnd.choice(list(Direction))
            print("direction aléatoire", choix)
            x, y = choix.get_coordinates()
            next_cell = (current_cell[0] + x,
                         current_cell[1] + y)
            print("cellule pointee ", next_cell)
            if next_cell not in known_cells or known_cells[next_cell][1] != EnvironmentState.VEIN:
                return next_cell


            #if next_cell not in known_cells:
            #    known_cells[next_cell] = [GameOfLifeState.DEAD, EnvironmentState.VEIN]
            #    isCellChosen = True
            #elif known_cells[next_cell][1] != EnvironmentState.VEIN:
            #    known_cells[next_cell][1] = EnvironmentState.VEIN                  