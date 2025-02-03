from src.game import Game
from src.grid import Grid
from src.rules import GameOfLife


if __name__ == "__main__":
    rules = GameOfLife(survival=(2, 3), birth=(3, ))
    # rules = GameOfLife(survival=(2, 3), birth=(3, 6)) # High life rules
    # rules = GameOfLife(survival=(3, 4, 6, 7, 8), birth=(3, 6, 7, 8)) # Day and night rules

    grid = Grid(40, 30, rules=rules)
    game = Game(grid, fps=10)

    game.grid.record_on()
    game.run()
    game.grid.stats.write("test.csv", game.grid)

    #game.grid.save.export("test.json", game.grid)
    #print(game.grid.save.read("test.json"))
