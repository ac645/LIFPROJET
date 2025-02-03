from src.grid import Grid
from src.game import Game
from src.states import GameOfLifeState
from src.rules import Rules

if __name__ == "__main__":
    grid = Grid(40, 30)
    game = Game(grid, cell_size=20, fps=10)
    glider = [(1,0), (2,1), (0,2), (1,2), (2,2)]
    for x, y in glider:
        grid.grid[y][x].state = GameOfLifeState.ALIVE
    # Rules.invent_rule(survival=[2, 3], birth=[3, 6]) #high life rules
    # Rules.invent_rule(survival=[3, 4, 6, 7, 8], birth=[3, 6, 7, 8]) #day and night rules
    Rules.invent_rule(survival=[2,3], birth=[3]) # conway rules
    
    game.grid.record_on()
    game.run()
    game.grid.stats.write("test.csv", game.grid)

    #game.grid.save.export("test.json", game.grid)
    #print(game.grid.save.read("test.json"))
