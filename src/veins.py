import random as rnd

from .rules import EnvironmentState

class Veins:
    def __init__(self, expand : int, divide : int, stop : int):
        self.expand = expand
        self.divide = divide 
        self.stop = stop 
        self.vein_ressources = 15

    def create_vein(self, current_cell : tuple[int, int]):
        dice_roll = rnd.randint(1, 100)
        if dice_roll <= self.expand:
            return
        elif dice_roll <= self.divide:
            return    
        elif dice_roll <= self.stop:
            return