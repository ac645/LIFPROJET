"""Implements statistics related classes."""

import csv
import dataclasses
from enum import Enum, EnumType
import json

from .types import Grid


def key_name(state: Enum):
    """Generate a suitable name for CSV field."""
    return "state_" + state.name.lower()


class StatisticsManager:
    """Output useful statistics for each iteration of game."""

    def __init__(self, cycle: int, states: EnumType):
        self.cycle = cycle
        fields = [(key_name(state), int, dataclasses.field(default=0)) for state in states]
        self.stats_fabric = dataclasses.make_dataclass("Stats", fields)

    def compute(self, grid: Grid) -> dict[str, int]:
        """Returns a dict object from a grid."""
        stats = self.stats_fabric()
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                key = key_name(grid[y][x].state)
                setattr(stats, key, getattr(stats, key) + 1)

        return stats

    def write(self, filename: str, grid: Grid) -> None:
        """Write statistics in CSV format in given filename computed on grid."""

        # Reset cycle counter.
        self.cycle = 0

        with open(filename, "w", newline="") as f:
            # Computes CSV fields.
            fieldnames = list(dataclasses.asdict(self.stats_fabric()).keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames + ["cycle"])

            writer.writeheader()
            for iteration in grid.history:
                self.cycle += 1
                stats_dct = dataclasses.asdict(self.compute(iteration))
                writer.writerow(stats_dct | {"cycle": self.cycle})


class SaveManager:
    """Serialize and deserialize game's iterations in JSON."""

    def deserialize(self, filename: str) -> dict:
        with open(filename) as f:
            return json.loads(f.read())

    def serialize(self, filename: str, grid) -> None:
        """Write statistics in JSON format in given filename computed on grid."""
        dct = {}
        dct["width"] = grid.width
        dct["height"] = grid.height
        dct["cycles"] = len(grid.history)
        dct["iterations"] = [
            [[grid.grid[y][x].state for x in range(grid.width)]
                for y in range(grid.height)]
                    for iteration in grid.history]

        with open(filename, "w") as f:
            f.write(json.dumps(dct))
