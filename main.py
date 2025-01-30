
from src.grid import Grid
from src.game import Game
from src.states import GameOfLifeState

if __name__ == "__main__":
    game = Game((Grid(40, 30)), cell_size=20, fps=10)
    glider = [(1,0), (2,1), (0,2), (1,2), (2,2)]
    for x, y in glider:
        game.grid.grid[y][x].state = GameOfLifeState.ALIVE
    
    game.grid.grid[5][30].state = GameOfLifeState.ALIVE
    game.grid.grid[5][31].state = GameOfLifeState.ALIVE
    game.grid.grid[6][30].state = GameOfLifeState.ALIVE
    game.grid.grid[6][31].state = GameOfLifeState.ALIVE
    game.grid.grid[7][32].state = GameOfLifeState.ALIVE
    game.grid.grid[7][33].state = GameOfLifeState.ALIVE
    game.grid.grid[8][32].state = GameOfLifeState.ALIVE
    game.grid.grid[8][33].state = GameOfLifeState.ALIVE

    game.grid.record_on()
    game.run()
    game.grid.stats.write("test.csv", game.grid)

    # game.grid.save.export("test.json", game.grid)
    # print(game.grid.save.read("test.json"))
