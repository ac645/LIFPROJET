"""Implements statistics related classes."""

import csv
import dataclasses
import json

from .cell import GameOfLifeState


@dataclasses.dataclass
class Statistics:
    """Data that will be exported."""
    alive_quantity: int = 0
    dead_quantity: int = 0


class StatisticsManager:
    """Output useful statistics for each iteration of game."""

    def __init__(self):
        self.cycle = 0

    def compute(self, grid):
        """Returns a Statistics object from a grid."""
        stats = Statistics()
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                match grid[y][x].state:
                    case GameOfLifeState.ALIVE:
                        stats.alive_quantity += 1
                    case GameOfLifeState.DEAD:
                        stats.dead_quantity += 1

        return stats

    def write(self, filename, grid):
        """Write statistics in CSV format in given filename computed on grid."""

        # Reset cycle counter.
        self.cycle = 0

        with open(filename, "w", newline="") as f:
            # Computes CSV fields.
            fieldnames = [field for field in dataclasses.asdict(Statistics()).keys()]
            writer = csv.DictWriter(f, fieldnames=fieldnames + ["cycle"])

            writer.writeheader()
            for iteration in grid.history:
                self.cycle += 1
                stats_dct = dataclasses.asdict(self.compute(iteration))
                writer.writerow(stats_dct | {"cycle": self.cycle})


class SaveManager:
    """Serialize and deserialize game's iterations in JSON."""

    def deserialize(self, filename):
        with open(filename) as f:
            return json.loads(f.read())

    def serialize(self, filename, grid):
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