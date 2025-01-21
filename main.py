from enum import Enum
import pprint


class GameOfLifeState(Enum):
    ALIVE = 1
    DEAD = 2

class Direction(Enum):
    N = 1
    S = 2
    W = 3
    E = 4
    NW = 5
    NE = 6
    SW = 7
    SE = 8


class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y

        self.neighbour_nb = 0
        self.state = GameOfLifeState.DEAD

    def update(self, neighbourhood):
        alive_neighbours = 0
        for neighbour in neighbourhood.values():
            if neighbour is not None and neighbour.state == GameOfLifeState.ALIVE:
                alive_neighbours += 1

        self.neighbour_nb = alive_neighbours

        if self.neighbour_nb == 3:
            self.state = GameOfLifeState.ALIVE
        elif self.neighbour_nb < 2 or self.neighbour_nb >= 4:
            self.state = GameOfLifeState.DEAD


class Grid:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[Cell(x, y) for x in range(width)] for y in range(height)]

    def __repr__(self):
        buf = ""
        for column in self.grid:
            for cell in column:
                buf += str(cell.state)
            buf += "\n"

        return buf

    def get_neighbourhood(self, x, y):
        neighbourhood = {}
        for d in Direction:
            neighbourhood[d] = None

        position = y * self.width + x
        too_north = position - self.width < 0
        too_south = position + self.width >= self.width * self.height
        too_west = position % self.width == 0
        too_east = position % self.width == self.width - 1

        if not too_north and not too_west:
            neighbourhood[Direction.NW] = self.grid[y - 1][x - 1]
        if not too_north and not too_east:
            neighbourhood[Direction.NE] = self.grid[y - 1][x + 1]
        if not too_south and not too_west:
            neighbourhood[Direction.SW] = self.grid[y + 1][x - 1]
        if not too_south and not too_east:
            neighbourhood[Direction.SE] = self.grid[y + 1][x + 1]
        if not too_north:
            neighbourhood[Direction.N] = self.grid[y - 1][x]
        if not too_south:
            neighbourhood[Direction.S] = self.grid[y + 1][x]
        if not too_west:
            neighbourhood[Direction.W] = self.grid[y][x - 1]
        if not too_east:
            neighbourhood[Direction.E] = self.grid[y][x + 1]

        return neighbourhood

    def update(self):
        for column in self.grid:
            for cell in column:
                ns = self.get_neighbourhood(cell.x, cell.y)
                cell.update(ns)

# class Rules:

#     coord : (10, 10)
#     def kill(x, y):
#         return

#     def step(self, neighbors: Mapping[Direction, Cell]):
#         counter = 0
#         for n in neighbors:
#             if n.in_live():
#                 counter += 1

#         self.kill

if __name__ == "__main__":
    g = Grid(10, 5)
    g.update()
