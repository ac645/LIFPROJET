from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight, SurvivalOfTheEnvironment


if __name__ == "__main__":
<<<<<<< HEAD
    grid = Grid(40, 30, rules=SurvivalOfTheEnvironment())
=======
    grid = Grid(rules=SquidGame())
>>>>>>> origin/master
    game = Game(grid)

    game.run()
        