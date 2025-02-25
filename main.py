from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight, SquidGame


if __name__ == "__main__":
    grid = Grid(rules=SquidGame())
    game = Game(grid)

    game.run()
