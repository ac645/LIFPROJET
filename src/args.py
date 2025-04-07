"""Command line arguments parsing."""

import argparse

from .rules import ClassicGameOfLife, HighLife, DayAndNight, SurvivalOfTheEnvironment, SquidGame


RULES_ASSOC = {
    "GAME_OF_LIFE": ClassicGameOfLife,
    "HIGH_LIFE": HighLife,
    "DAY_AND_NIGHT": DayAndNight,
    "SURVIVAL": SurvivalOfTheEnvironment,
    "SQUID_GAME": SquidGame
}

class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_help(sys.stderr)
        self.exit(2)


class RulesAction(argparse.Action):
    def __init__(self, option_strings, dest, nargs=None, **kwargs):
        if nargs is not None:
            raise ValueError("nargs not allowed")

        super().__init__(option_strings, dest, **kwargs)

    def __call__(self, parser, namespace, values, option_string=None):
        if values in RULES_ASSOC:
            setattr(namespace, self.dest, RULES_ASSOC[values]())


def parse_args():
    parser = ArgumentParser(prog="Cellz", description="Cellular automaton visualization software.")

    parser.add_argument("--debug", action="store_true",
                        help="Enable debug mode.")
    parser.add_argument("--dash-server", action="store_true",
                        help="Whether launch Dash server.")
    parser.add_argument("--no-threading", dest="threading", action="store_false",
                        help="Whether to enable or not threading to compute cell states.")
    parser.add_argument("-r", "--rules", action=RulesAction, choices=list(RULES_ASSOC.keys()), default=SurvivalOfTheEnvironment(),
                        help="Set of rules used for simulation.")

    return parser.parse_args()
