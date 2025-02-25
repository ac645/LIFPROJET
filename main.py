from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight, SurvivalOfTheEnvironment, SquidGame


if __name__ == "__main__":
    grid = Grid(rules=SurvivalOfTheEnvironment())
    game = Game(grid)

    game.run()

## TODO : REPARER L'ENVIRONNEMENT QUI DISPARAIT, PAS DE REGLES POUR L'ENVIRONNEMENT ?       