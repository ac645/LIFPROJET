import pygame
import pygame_widgets
from pygame_widgets.button import Button

from .cell import Cell
from .grid import Grid
from .types import Color, Position

class Game:
    """Graphic interface using Pygame with colored environment and an infinite grid."""
    
    def __init__(self, grid: Grid, simulation_fps=10):
        self.grid = grid
        self.cell_size = 20
        self.last_update_time = 0
        self.simulation_interval = 1000 / simulation_fps  # time between updates in ms
        self.actual_fps = 30
        self.clock = pygame.time.Clock()
        self.fps_text_position = (10, 40)
        self.dragging = False
        self.last_mouse_pos = (0, 0)
        self.zoom = 1.0

        # Pygame initialization
        pygame.init()
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', 24)

        # Base dimensions for rendering the visible area
        self.base_width = 1000
        self.base_height = 800
        self.screen_width = self.base_width + 300
        self.screen_height = self.base_height
        self.camera_x = self.base_width // 2 // self.cell_size
        self.camera_y = self.base_height // 2 // self.cell_size

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Cell Game")

        self.buttons = self.create_all_buttons()
        self.running = True

    def create_all_buttons(self) -> dict[str, Button]:
        """Returns a dict composed of labeled buttons."""

        x_pos = self.base_width + 20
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

    def handle_events(self, events) -> None:
        """Handles and dispatchs events."""
        keys = pygame.key.get_pressed()
        move_speed = 1 

        if keys[pygame.K_z]: self.camera_y -= move_speed
        if keys[pygame.K_s]: self.camera_y += move_speed
        if keys[pygame.K_q]: self.camera_x -= move_speed
        if keys[pygame.K_d]: self.camera_x += move_speed

        for event in events:
            if event.type == pygame.QUIT:
                self.running = False

            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                mouse_pos = pygame.mouse.get_pos()
                self.handle_grid_interaction()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_button_clicks(mouse_pos)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.simulation_interval = max(50, self.simulation_interval - 50)
                elif event.key == pygame.K_DOWN:
                    self.simulation_interval += 50

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.dragging = True
                self.last_mouse_pos = pygame.mouse.get_pos()

            if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
                self.dragging = False

            if event.type == pygame.MOUSEMOTION and self.dragging:
                dx = (event.pos[0] - self.last_mouse_pos[0]) / self.cell_size
                dy = (event.pos[1] - self.last_mouse_pos[1]) / self.cell_size
                self.camera_x -= dx
                self.camera_y -= dy
                self.last_mouse_pos = event.pos

            if event.type == pygame.MOUSEWHEEL:
                old_zoom = self.zoom
                self.zoom = max(0.5, min(2.0, self.zoom + event.y * 0.1))
                mouse_x, mouse_y = pygame.mouse.get_pos()
                self.camera_x += mouse_x / (self.cell_size * old_zoom) - mouse_x / (self.cell_size * self.zoom)
                self.camera_y += mouse_y / (self.cell_size * old_zoom) - mouse_y / (self.cell_size * self.zoom)
                self.cell_size = int(20 * self.zoom)
    
    def handle_grid_interaction(self) -> None:
        """Handles mouse click on grid."""
        if pygame.mouse.get_pressed()[0] or pygame.mouse.get_pressed()[2]:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            grid_x = mouse_x // self.cell_size + self.camera_x
            grid_y = mouse_y // self.cell_size + self.camera_y
            
            new_state = self.grid.rules.on_left_click() if pygame.mouse.get_pressed()[0] else self.grid.rules.on_right_click()
            self.grid.cells[(grid_x, grid_y)] = Cell(grid_x, grid_y, new_state, self.grid.rules.default_environment_state)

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
            self.grid.populate_random(
                self.camera_x,
                self.camera_y,
                self.screen_width,
                self.screen_height,
                self.cell_size
            )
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
        start_x = int(self.camera_x)
        end_x = int(self.camera_x + self.base_width / self.cell_size) + 1
        start_y = int(self.camera_y)
        end_y = int(self.camera_y + self.base_height / self.cell_size) + 1

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                screen_x = (x - self.camera_x) * self.cell_size
                screen_y = (y - self.camera_y) * self.cell_size
                cell = self.grid.cells.get((x, y), 
                    Cell(x, y, self.grid.rules.default_state, self.grid.rules.default_environment_state))
                # Determine hover status
                mouse_grid_x = int(pygame.mouse.get_pos()[0] / self.cell_size + self.camera_x)
                mouse_grid_y = int(pygame.mouse.get_pos()[1] / self.cell_size + self.camera_y)
                is_hover = (x, y) == (mouse_grid_x, mouse_grid_y)
                cell_color = self.grid.rules.colorize_cell(cell.state, is_hover)
                env_color = self.grid.rules.colorize_env(cell.environment_state, is_hover)
                rect = (screen_x, screen_y, self.cell_size - 1, self.cell_size - 1)
                pygame.draw.rect(self.screen, env_color, rect)
                if not self.grid.rules.is_considered_empty(cell.state):
                    pygame.draw.circle(self.screen, cell_color, (screen_x + self.cell_size//2, screen_y + self.cell_size//2), int(self.cell_size/2.5))

        for x in range(start_x, end_x+1):
            screen_x = (x - self.camera_x) * self.cell_size
            pygame.draw.line(self.screen, (200,200,200), (screen_x, 0), (screen_x, self.base_height))
        for y in range(start_y, end_y+1):
            screen_y = (y - self.camera_y) * self.cell_size
            pygame.draw.line(self.screen, (200,200,200), (0, screen_y), (self.base_width, screen_y))

        stats = (
            f"Simulation: {1000/self.simulation_interval:.2f} FPS",
            f"Rendering: {self.clock.get_fps():.2f} FPS",
            f"Cycle: {self.grid.cycle}"
        )
        y_position = 400
        for text in stats:
            self.draw_text(text, (self.screen_width-275, y_position), (0,0,0))
            y_position += 30

        pygame_widgets.update(events)
        pygame.display.update()

    def get_cell_color(self, cell: Cell, pos: Position) -> Color:
        """Returns the cell color according rules."""
        mouse_pos = pygame.mouse.get_pos()
        hover_pos = (mouse_pos[0] // self.cell_size, mouse_pos[1] // self.cell_size)

        hover = pos == hover_pos

        return self.grid.rules.cell_color(cell.state, hover)

    def run(self):
        """Game's mainloop."""
        while self.running:
            dt = self.clock.tick(self.actual_fps)
            events = pygame.event.get()
            self.handle_events(events)
            self.update_game()
            self.render_frame(events)
        pygame.quit()

