from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight, SquidGame, SurvivalOfTheEnvironment


if __name__ == "__main__":
    grid = Grid(40, 30, rules=SurvivalOfTheEnvironment())
    game = Game(grid)

    game.run()
        