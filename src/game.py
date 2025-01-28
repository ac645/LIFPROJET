from enum import Enum

from .grid import Grid, GameOfLifeState

import pygame

class Direction(Enum):
    N = 1
    S = 2
    W = 3
    E = 4
    NW = 5
    NE = 6
    SW = 7
    SE = 8


class Game:
    def __init__(self, width, height, cell_size=20, fps=5):
        pygame.init()

        # Game configurations
        self.cell_size = cell_size
        self.width = width
        self.height = height
        self.fps = fps
        self.paused = False

        # Screen size based on grid size
        self.screen_width = self.cell_size * self.width + 300
        self.screen_height = self.cell_size * self.height

        # Create the game grid
        self.grid = Grid(self.width, self.height)

        # Set up the pygame screen
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Cell Game")

        # Clock to manage FPS
        self.clock = pygame.time.Clock()

        self.button_x = self.screen_width - 130
        self.button_y = 50
        self.button_width = 100
        self.button_height = 50

    def draw_button(self):
        button_color = (0, 255, 0) if self.paused else (255, 0, 0)

        pygame.draw.rect(self.screen, button_color, (self.button_x, self.button_y, self.button_width, self.button_height))
        font = pygame.font.Font(None, 36)

        text_label = "Play" if self.paused else "Pause"
        text = font.render(text_label, True, (255,255,255))

        center = (self.button_x + self.button_width // 2,
                  self.button_y + self.button_height // 2)

        text_rect = text.get_rect(center=center)
        self.screen.blit(text, text_rect)

    def button_clicked(self, mouse_pos):
        x, y = mouse_pos
        return (self.button_x <= x <= self.button_x + self.button_width
                and self.button_y <= y <= self.button_y + self.button_height)

    def run(self):
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            current_hovered_cell = (mouse_pos[0] // self.cell_size,
                                    mouse_pos[1] // self.cell_size)

            # Handle events (close window or quit)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.button_clicked(event.pos):
                        self.paused = not self.paused
                        if self.paused:
                            self.fps = 60
                        else:
                            self.fps = 5

                mouse_buttons = pygame.mouse.get_pressed(num_buttons=3)

                # Left Click puts down alive cell
                if mouse_buttons[0]:
                    if (current_hovered_cell[0] < self.width and current_hovered_cell[1] < self.height):
                        self.grid.grid[current_hovered_cell[1]][current_hovered_cell[0]].state = GameOfLifeState.ALIVE

                # Right Click kills cell
                if mouse_buttons[2]:
                    if (current_hovered_cell[0] < self.width and current_hovered_cell[1] < self.height):
                        self.grid.grid[current_hovered_cell[1]][current_hovered_cell[0]].state = GameOfLifeState.DEAD

            if not self.paused:
                # Update the grid
                self.grid.update_grid()

            # Fill the background with white
            self.screen.fill((255, 255, 255))

            # Draw the grid
            for y in range(self.height):
                for x in range(self.width):
                    cell = self.grid.grid[y][x]
                    if cell.state == GameOfLifeState.ALIVE:
                        if (x , y) == current_hovered_cell:
                            color = (0, 150, 0)
                        else:
                            color = (0, 255, 0)
                    else:
                        if (x, y) == current_hovered_cell:
                            color = (200, 200, 200)
                        else:
                            color = (255, 255, 255)
                    pygame.draw.rect(self.screen, color, (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size))
                    pygame.draw.rect(self.screen, (0, 0, 0), (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size), 1)

            self.draw_button()
            # Update the display
            pygame.display.flip()

            # Wait for the next frame (based on FPS)
            self.clock.tick(self.fps)

        pygame.quit()
