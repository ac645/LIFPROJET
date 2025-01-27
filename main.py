from src.game import Game
from src.grid import GameOfLifeState


if __name__ == "__main__":
    game = Game(width=20, height=10)

    # Example
    game.grid.grid[2][3].state = GameOfLifeState.ALIVE
    game.grid.grid[2][4].state = GameOfLifeState.ALIVE
    game.grid.grid[2][5].state = GameOfLifeState.ALIVE

    game.grid.record_on()
    game.run()

    game.grid.stats.write("test.csv", game.grid)

    # game.grid.save.export("test.json", game.grid)
    # print(game.grid.save.read("test.json"))
