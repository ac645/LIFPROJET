from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight, SquidGame


if __name__ == "__main__":
    grid = Grid(40, 30, rules=SquidGame())
    game = Game(grid)

    game.run()
