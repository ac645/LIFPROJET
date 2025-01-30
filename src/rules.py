from .states import GameOfLifeState

class Rules:
    @staticmethod
    def apply_rules(current_state, alive_neighbours):
        if current_state == GameOfLifeState.ALIVE:
            return GameOfLifeState.ALIVE if 2 <= alive_neighbours <= 3 else GameOfLifeState.DEAD
        else:
            return GameOfLifeState.ALIVE if alive_neighbours == 3 else GameOfLifeState.DEAD
