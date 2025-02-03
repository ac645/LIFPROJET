from .states import GameOfLifeState

class Rules:
    def __init__(self):
        self.survival = None
        self.birth = None

    def invent_rule(survival, birth):
        Rules.survival = survival
        Rules.birth = birth

    def apply_rules(current_state, alive_neighbours):
        if Rules.survival is not None and Rules.birth is not None:
            if current_state == GameOfLifeState.ALIVE:
                return GameOfLifeState.ALIVE if alive_neighbours in Rules.survival else GameOfLifeState.DEAD
            else:
                return GameOfLifeState.ALIVE if alive_neighbours in Rules.birth else GameOfLifeState.DEAD