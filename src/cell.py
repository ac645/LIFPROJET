from .states import GameOfLifeState
from .rules import Rules

class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.state = GameOfLifeState.DEAD
        self.next_state = None

    def prepare_update(self, alive_neighbours):
        self.next_state = Rules.apply_rules(self.state, alive_neighbours)

    def apply_update(self):
        if self.next_state != None:
            self.state = self.next_state
            self.next_state = None