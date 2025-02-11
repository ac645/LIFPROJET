
import pygame
import pygame_widgets
from pygame_widgets.button import Button

from .cell import Cell
from .grid import Grid
from .types import Color, Position


class Game:
    """Graphic interface using Pygame."""

    def __init__(self, grid: Grid, simulation_fps=10):
        self.grid = grid
        self.cell_size = 20
        self.last_update_time = 0
        self.simulation_interval = 1000 / simulation_fps  # time between updates in ms
        self.actual_fps = 30
        self.clock = pygame.time.Clock()
        self.fps_text_position = (10, 40)

        # Pygame initialization
        pygame.init()
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', 24)

        self.screen_width = grid.width * self.cell_size + 300
        self.screen_height = grid.height * self.cell_size
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Cell Game")

        self.buttons = self.create_all_buttons()

        self.clock = pygame.time.Clock()
        self.running = True

    def create_all_buttons(self) -> dict[str, Button]:
        """Returns a dict composed of labeled buttons."""

        x_pos = self.grid.width * self.cell_size + 20
        return {
            "pause": Button(self.screen, x_pos, 50, 260, 60, text="Pause"),
            "step": Button(self.screen, x_pos, 120, 260, 60, text="Step"),
            "reset": Button(self.screen, x_pos, 190, 260, 60, text="Reset"),
            "record": Button(self.screen, x_pos, 260, 260, 60, text="Record"),
            "random": Button(self.screen, x_pos, 330, 260, 60, text="Random")
        }

    def draw_text(self, text: str, position: Position, color: Color) -> None:
        """Draws the given text at given position."""
        text_surface = self.font.render(text, True, color)
        self.screen.blit(text_surface, position)
        self.screen.blit(text_surface, position)

    def handle_events(self, events) -> None:
        """Handles and dispatchs events."""
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False

            # Management of mouse interactions
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                mouse_pos = pygame.mouse.get_pos()
                grid_x = mouse_pos[0] // self.cell_size
                grid_y = mouse_pos[1] // self.cell_size

                if 0 <= grid_x < self.grid.width and 0 <= grid_y < self.grid.height:
                    self.handle_grid_interaction()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_button_clicks(mouse_pos)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:  # increased speed simulation
                    self.simulation_interval = max(50, self.simulation_interval - 50)
                elif event.key == pygame.K_DOWN:  # reduce simulation speed
                    self.simulation_interval += 50

    def handle_grid_interaction(self) -> None:
        """Handles mouse click on grid."""
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0] or mouse_buttons[2]:  # Left or right click
            mouse_pos = pygame.mouse.get_pos()
            x = mouse_pos[0] // self.cell_size
            y = mouse_pos[1] // self.cell_size

            if 0 <= x < self.grid.width and 0 <= y < self.grid.height:
                new_state = self.grid.rules.on_left_click() if mouse_buttons[0] else self.grid.rules.on_right_click()
                self.grid.grid[y][x].state = new_state

    def handle_button_clicks(self, mouse_pos: Position) -> None:
        """Handles mouse click."""
        x, y = mouse_pos

        if self.buttons['pause'].contains(x, y):
            self.grid.paused = not self.grid.paused
            self.buttons['pause'].setText("Resume" if self.grid.paused else "Pause")
        elif self.buttons['step'].contains(x, y):
            self.grid.update()
            self.grid.paused = True
        elif self.buttons['reset'].contains(x, y):
            self.grid.reset()
        elif self.buttons['random'].contains(x, y):
            self.grid.populate_random()
        elif self.buttons['record'].contains(x, y):
            if self.grid.record_history:
                # TODO: handle filename with same name
                self.grid.record_off("export.csv")
            else:
                self.grid.record_on()

            self.buttons['record'].inactiveColour = (0, 255, 0) if self.grid.record_history else (200, 200, 200)

    def update_game(self) -> None:
        """Updates game if its not paused."""

        current_time = pygame.time.get_ticks()
        # Simulation update only if interval has elapsed
        if not self.grid.paused and current_time - self.last_update_time >= self.simulation_interval:
            self.grid.update()
            self.last_update_time = current_time

    def render_frame(self, events) -> None:
        """Drawing routine."""
        self.screen.fill((255, 255, 255))

        # Drawing cells
        for y in range(self.grid.height):
            for x in range(self.grid.width):
                cell = self.grid.grid[y][x]
                cell_color, env_color = self.colorize(cell, (x, y))

                rect = (x * self.cell_size, y * self.cell_size, self.cell_size - 1, self.cell_size - 1)
                pygame.draw.rect(self.screen, env_color, rect)

                if not self.grid.rules.is_considered_empty(cell.state):
                    center = (x * self.cell_size + self.cell_size/2, y * self.cell_size + self.cell_size/2)
                    pygame.draw.circle(self.screen, cell_color, center, self.cell_size/2.5)

        # Drawing grid
        for x in range(self.grid.width + 1):
            pygame.draw.line(self.screen, (200, 200, 200), (x * self.cell_size, 0), (x * self.cell_size, self.grid.height * self.cell_size))
        for y in range(self.grid.height + 1):
            pygame.draw.line(self.screen, (200, 200, 200), (0, y * self.cell_size), (self.grid.width * self.cell_size, y * self.cell_size))

        stats = (
            f"Simulation: {1000/self.simulation_interval} FPS",
            f"Rendering: {self.clock.get_fps()} FPS",
            f"Cycle: {self.grid.cycle}"
        )

        y_position = 400
        for text in stats:
            self.draw_text(text, (self.screen_width-275, y_position), (0, 0, 0))
            y_position += 30

        # Interface update
        pygame_widgets.update(events)
        pygame.display.update()

    def colorize(self, cell: Cell, pos: Position) -> tuple[Color, Color]:
        """Returns the cell color according rules."""
        mouse_pos = pygame.mouse.get_pos()
        hover_pos = (mouse_pos[0] // self.cell_size, mouse_pos[1] // self.cell_size)
        is_hover = pos == hover_pos

        cell_color = self.grid.rules.colorize_cell(cell.state, is_hover)
        env_color = self.grid.rules.colorize_env(cell.environment_state, is_hover)

        return (cell_color, env_color)

    def get_env_color(self, env: Cell, pos: Position) -> Color:
        """Returns the color of given environment according rules."""
        mouse_pos = pygame.mouse.get_pos()
        hover_pos = (mouse_pos[0] // self.cell_size, mouse_pos[1] // self.cell_size)

        hover = pos == hover_pos

        return self.grid.rules.env_colour(cell.state, hover)


    def run(self):
        """Game's mainloop."""
        while self.running:
            dt = self.clock.tick(self.actual_fps)
            events = pygame.event.get()
            self.handle_events(events)
            self.update_game()
            self.render_frame(events)
        pygame.quit()

