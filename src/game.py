import contextlib
from dataclasses import dataclass

with contextlib.redirect_stdout(None):
    import pygame
import pygame_widgets
import pygame_widgets.button

from .cell import Cell
from .grid import Grid
from .statistics import StatisticsManager
from .types import Color, Position


class Button:
    """Overlays on pygame widgets button."""
    def __init__(self, screen, x: int, y: int, width: int, height: int, **kwargs):
        self.screen = screen
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.widget = pygame_widgets.button.Button(screen, x, y, width, height, **kwargs)

    def contains(self, pos: Position) -> bool:
        """Is given position is contained in button area."""
        return self.widget.contains(*pos)

    def set_image(self, path: str) -> None:
        """Set button image."""
        image = pygame.image.load(path)
        self.image = pygame.transform.scale(image, (self.width - 10, self.height - 10))

    def render(self) -> None:
        """Render the button on screen."""
        self.screen.blit(self.image, (self.x + 5, self.y + 5))


@dataclass
class ButtonsBar:
    """Encapsulate a bar with several buttons."""
    pause: Button
    step: Button
    reset: Button
    record: Button
    random: Button

    def __init__(self, screen):
        labels = {
            "pause": "./sprites/pause.png",
            "step": "./sprites/next.png",
            "reset": "./sprites/sponge.png",
            "record": "./sprites/camera.png",
            "random": "./sprites/dice.png"
        }

        button_width, button_height = (50, 50)
        x = screen.get_size()[0] - button_width - 8

        self.buttons = []
        for i, (label, image_path) in enumerate(labels.items()):
            button = Button(screen,
                            x, 40 + ((button_height+10)*i),
                            button_width, button_height,
                            inactiveColour=(200, 200, 200))
            button.set_image(image_path)

            setattr(self, label, button)
            self.buttons.append(button)

    def render(self, events):
        """Update and render buttons on screen."""
        pygame_widgets.update(events)
        for button in self.buttons:
            button.render()


class Game:
    """Graphic interface using Pygame with colored environment and an infinite grid."""

    def __init__(self,
                 grid: Grid,
                 *,
                 debug: bool = False,
                 dash_server: bool = False,
                 simulation_fps: int = 10):
        self.grid = grid
        self.cell_size = 20
        self.last_update_time = 0
        self.simulation_interval = 1000 / simulation_fps  # Time between updates in ms
        self.actual_fps = 30
        self.clock = pygame.time.Clock()
        self.fps_text_position = (10, 40)
        self.dragging = False
        self.last_mouse_pos = (0, 0)
        self.zoom = 1.0
        self.debug_mode = debug

        # Base dimensions for rendering the visible area
        self.screen_width = 1000
        self.screen_height = 800
        self.camera_x = 0
        self.camera_y = 0

        self.dash_server_enables = dash_server

        self.running = False

    def init(self) -> None:
        """Initialize application."""
        pygame.init()

        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 24)

        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Cell Game")

        self.buttons = ButtonsBar(self.screen)

        self.running = True

        if self.dash_server_enables:
            self.dash_init()

    def dash_init(self) -> None:
        """Dash initialization."""
        from .dash import DashServer

        self.dash_server = DashServer(self.grid.stats, self.grid.save)
        self.dash_server.start()

    def pause_or_unpause(self) -> None:
        self.grid.paused = not self.grid.paused
        filename = "play.png" if self.grid.paused else "pause.png"
        self.buttons.pause.set_image(f"./sprites/{filename}")

    def draw_text(self, text: str, position: Position, color: Color) -> None:
        """Draws the given text at given position."""
        text_surface = self.font.render(text, True, color)
        self.screen.blit(text_surface, position)

    def handle_events(self, events) -> None:
        """Handles and dispatchs events."""
        keys = pygame.key.get_pressed()
        move_speed = 1

        for event in events:
            if event.type == pygame.QUIT:
                self.running = False

            match event.type:
                # Mouse handling.
                case pygame.MOUSEBUTTONDOWN | pygame.MOUSEMOTION:
                    mouse_pos = pygame.mouse.get_pos()
                    self.handle_grid_interaction()

                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_mouse(mouse_pos)

                case pygame.MOUSEBUTTONDOWN if event.button == 3:
                    self.dragging = True
                    self.last_mouse_pos = pygame.mouse.get_pos()
                case pygame.MOUSEBUTTONUP if event.button == 3:
                    self.dragging = False

                case pygame.MOUSEMOTION if self.dragging:
                    dx = (event.pos[0] - self.last_mouse_pos[0]) / self.cell_size
                    dy = (event.pos[1] - self.last_mouse_pos[1]) / self.cell_size
                    self.camera_x -= dx
                    self.camera_y -= dy
                    self.last_mouse_pos = event.pos

                # Zoom handling.
                case pygame.MOUSEWHEEL:
                    old_zoom = self.zoom
                    self.zoom = max(0.5, min(2.0, self.zoom + event.y * 0.1))
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    self.camera_x += mouse_x / (self.cell_size * old_zoom) - mouse_x / (self.cell_size * self.zoom)
                    self.camera_y += mouse_y / (self.cell_size * old_zoom) - mouse_y / (self.cell_size * self.zoom)
                    self.cell_size = int(20 * self.zoom)

                # Keyboard handling.
                case pygame.KEYDOWN:
                    match event.key:
                        case pygame.K_UP:
                            self.camera_y -= move_speed
                        case pygame.K_DOWN:
                            self.camera_y += move_speed
                        case pygame.K_LEFT:
                            self.camera_x -= move_speed
                        case pygame.K_RIGHT:
                            self.camera_x += move_speed

                        case pygame.K_d:
                            self.debug_mode = not self.debug_mode
                        case pygame.K_SPACE:
                            self.pause_or_unpause()


                        case pygame.K_EQUALS if event.mod & pygame.KMOD_CTRL:
                            self.simulation_interval = max(50, self.simulation_interval - 50)
                        case pygame.K_6 if event.mod & pygame.KMOD_CTRL:
                            self.simulation_interval += 50

    def handle_grid_interaction(self) -> None:
        """Handles mouse click on grid."""
        if pygame.mouse.get_pressed()[0] or pygame.mouse.get_pressed()[2]:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            grid_x = int(mouse_x // self.cell_size + self.camera_x)
            grid_y = int(mouse_y // self.cell_size + self.camera_y)

            new_state = self.grid.rules.on_left_click() if pygame.mouse.get_pressed()[0] else self.grid.rules.on_right_click()
            new_speed = self.grid.rules.get_speed(new_state)

            self.grid.cells[(grid_x, grid_y)] = Cell(grid_x, grid_y, new_state, self.grid.rules.default_env, speed=new_speed)

    def handle_mouse(self, mouse_pos: Position) -> None:
        """Handles mouse click."""
        if self.buttons.pause.contains(mouse_pos):
            self.pause_or_unpause()
        elif self.buttons.step.contains(mouse_pos):
            self.grid.update()
            self.grid.paused = True
        elif self.buttons.reset.contains(mouse_pos):
            self.grid.reset()
        elif self.buttons.random.contains(mouse_pos):
            self.grid.populate_random(
                self.camera_x,
                self.camera_y,
                self.screen_width,
                self.screen_height,
                self.cell_size
            )
        elif self.buttons.record.contains(mouse_pos):
            if self.grid.record_history:
                self.grid.record_off()
            else:
                self.grid.record_on()

            record_color = (0, 255, 0) if self.grid.record_history else (200, 200, 200)
            self.buttons.record.widget.inactiveColour = record_color

    def update(self) -> None:
        """Updates game, if its not paused."""
        current_time = pygame.time.get_ticks()

        elapsed = current_time - self.last_update_time
        if (not self.grid.paused and elapsed >= self.simulation_interval):
            self.grid.update()
            self.last_update_time = current_time

    def render_stats(self) -> None:
        stats = (
            f"Cycle: {self.grid.cycle}",
            f"Règles: {self.grid.rules.name}"
        )

        debug_stats = (
            f"Cellules: {len(self.grid.cells)}",
            f"Simulation: {1000/self.simulation_interval:.2f} FPS",
            f"Plateau: {self.clock.get_fps():.2f} FPS"
        )

        if self.debug_mode:
            stats += debug_stats

        height = self.screen_height - len(stats)*30 - 5
        for index, text in enumerate(stats):
            self.draw_text(text,
                           (10, height + index*30),
                           (0, 0, 0))

    def render_frame(self, events) -> None:
        """Drawing routine."""
        self.screen.fill((255, 255, 255))
        start_x = int(self.camera_x)
        end_x = int(self.camera_x + self.screen_width / self.cell_size) + 1
        start_y = int(self.camera_y)
        end_y = int(self.camera_y + self.screen_height / self.cell_size) + 1

        for y in range(start_y, end_y):

            for x in range(start_x, end_x):
                screen_x = (x - self.camera_x) * self.cell_size
                screen_y = (y - self.camera_y) * self.cell_size

                cell = self.grid.get_cell(x, y)

                # Determine hover status
                mouse_grid_x = int(pygame.mouse.get_pos()[0] / self.cell_size + self.camera_x)
                mouse_grid_y = int(pygame.mouse.get_pos()[1] / self.cell_size + self.camera_y)
                is_hover = (x, y) == (mouse_grid_x, mouse_grid_y)

                cell_color = self.grid.rules.colorize_cell(cell.state, is_hover)
                env_color = self.grid.rules.colorize_env(cell.environment_state, is_hover)
                rect = (screen_x, screen_y, self.cell_size - 1, self.cell_size - 1)
                pygame.draw.rect(self.screen, env_color, rect)

                if not self.grid.rules.is_cell_empty(cell.state):
                    pygame.draw.circle(self.screen,
                                       cell_color,
                                       (screen_x + self.cell_size//2, screen_y + self.cell_size//2),
                                       int(self.cell_size/2.5))

        for x in range(start_x, end_x + 1):
            screen_x = (x - self.camera_x) * self.cell_size
            pygame.draw.line(self.screen,
                             (200, 200, 200),
                             (screen_x, 0),
                             (screen_x, self.screen_height))

        for y in range(start_y, end_y + 1):
            screen_y = (y - self.camera_y) * self.cell_size
            pygame.draw.line(self.screen,
                             (200, 200, 200),
                             (0, screen_y),
                             (self.screen_width, screen_y))

        # Draw app name.
        self.draw_text("Cellz version bêta", (self.screen_width - 225, 5), (0, 0, 0))

        self.render_stats()
        self.buttons.render(events)

        pygame.display.update()

    def run(self):
        """Game's mainloop."""
        self.init()

        while self.running:
            dt = self.clock.tick(self.actual_fps)
            events = pygame.event.get()
            self.handle_events(events)
            self.update()
            self.render_frame(events)

        pygame.quit()

        if self.dash_server_enables:
            self.dash_server.kill()
