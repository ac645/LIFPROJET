from src.args import parse_args
from src.game import Game
from src.grid import Grid
from src.rules import ClassicGameOfLife, HighLife, DayAndNight, SurvivalOfTheEnvironment, SquidGame


if __name__ == "__main__":
    args = parse_args()

    grid = Grid(rules=args.rules, threading=args.threading)
    game = Game(grid, debug=args.debug, dash_server=args.dash_server)

    game.run()