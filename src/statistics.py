"""Implements statistics related classes."""

import pandas

import base64
import csv
import dataclasses
from enum import Enum, EnumType
import io
import json
import multiprocessing
import zipfile

from .types import Grid, Rules


def key_name(state: Enum):
    """Generate a suitable name for CSV field."""
    return "state_" + state.name.lower()


class StatisticsManager:
    """Output useful statistics in CSV for each iteration of game."""

    def __init__(self, cycle: int, states: EnumType):
        self.cycle = cycle
        self.states = list(states)
        fields = [(key_name(state), int, dataclasses.field(default=0)) for state in self.states]
        self.stats_fabric = dataclasses.make_dataclass("Stats", fields)
        self.historical_data = pandas.DataFrame(columns=['cycle', 'state', 'count'])
        self.current_stats = {}

    def compute(self, grid: Grid, rules: Rules) -> dict[str, int]:
        """Returns a dict object from a grid."""
        stats = self.stats_fabric()

        for (x, y), cell in grid.items():
            key = key_name(cell.state)
            setattr(stats, key, getattr(stats, key) + 1)

        # not yet implemented
        # setattr(stats, key_name(rules.default_cell), dead_cells)

        self.current_stats = {
            state: getattr(stats, key_name(state))
            for state in rules.Cell
        }

        new_row = pandas.DataFrame([{
            'cycle': self.cycle,
            'state': state.name,
            'count': count
        } for state, count in self.current_stats.items()])

        self.historical_data = pandas.concat([self.historical_data, new_row], ignore_index=True)
        return stats

    def write(self, filename: str, grid: Grid, rules: Rules) -> None:
        """Write statistics in CSV format in given filename computed on grid."""
        self.cycle = 0

        with open(filename, "w", newline="") as f:
            fieldnames = list(dataclasses.asdict(self.stats_fabric()).keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames + ["cycle"])

            writer.writeheader()
            for iteration in grid.history:
                self.cycle += 1
                stats_dct = dataclasses.asdict(self.compute(iteration, rules))
                writer.writerow(stats_dct | {"cycle": self.cycle})

    def read_csv(self, filename: str) -> None:
        """Import data from CSV file."""
        df = pandas.read_csv(filename)
        df = df.melt(id_vars=['cycle'], var_name='state', value_name='count')
        df['state'] = df['state'].str.replace('state_', '')
        self.historical_data = pandas.concat([self.historical_data, df], ignore_index=True)


class SaveManager:
    """Serialize and deserialize game's iterations in JSON."""

    def deserialize(self, filename: str) -> dict:
        """Deserialize JSON data."""
        with open(filename) as f:
            return json.loads(f.read())

    def serialize(self, filename: str, grid) -> None:
        """Write statistics in JSON format in given filename computed on grid."""
        dct = {
            "cycles": len(grid.history),
            "iterations": [[{"x": x, "y": y, "state": cell.state.name}
                            for (x, y), cell in grid.cells.items()]
                           for iteration in grid.history]
        }
        with open(filename, "w") as f:
            f.write(json.dumps(dct))

    def read_json(self, filename: str) -> pandas.DataFrame:
        """Import data from JSON file."""
        with open(filename) as f:
            data = json.load(f)

        df = pandas.DataFrame(columns=['cycle', 'state', 'count'])
        for cycle, iteration in enumerate(data['iterations'], 1):
            states = [cell['state'] for cell in iteration]
            state_counts = pandas.Series(states).value_counts().to_dict()

            for state, count in state_counts.items():
                df = pandas.concat([df, pandas.DataFrame({
                    'cycle': [cycle],
                    'state': [state],
                    'count': [count]
                })], ignore_index=True)

        return df
