from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight


if __name__ == "__main__":
    grid = Grid(40, 30, rules=ClassicGameOfLife())
    game = Game(grid, fps=10)

    game.run()
