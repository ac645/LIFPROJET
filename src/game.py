
import pygame
import pygame_widgets
from pygame_widgets.button import Button


class Game:
    def __init__(self, grid, fps=10):
        self.grid = grid
        self.cell_size = 20
        self.fps = fps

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
    
    def create_all_buttons(self):
        x_pos = self.grid.width * self.cell_size + 20
        return {
            "pause": Button(self.screen, x_pos, 50, 260, 60, text="Pause"),
            "step": Button(self.screen, x_pos, 120, 260, 60, text="Step"),
            "reset": Button(self.screen, x_pos, 190, 260, 60, text="Reset"),
            "record": Button(self.screen, x_pos, 260, 260, 60, text="Record"),
            "random": Button(self.screen, x_pos, 330, 260, 60, text="Random")
        }
        
    def draw_text(self, text, position, color):
        text_surface = self.font.render(text, True, color)
        self.screen.blit(text_surface, position)
        self.screen.blit(text_surface, position)

    def handle_events(self, events):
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

    def handle_grid_interaction(self):
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0] or mouse_buttons[2]:  # Left or right click
            mouse_pos = pygame.mouse.get_pos()
            x = mouse_pos[0] // self.cell_size
            y = mouse_pos[1] // self.cell_size

            if 0 <= x < self.grid.width and 0 <= y < self.grid.height:
                new_state = self.grid.rules.on_left_click() if mouse_buttons[0] else self.grid.rules.on_right_click()
                self.grid.grid[y][x].state = new_state

    def handle_button_clicks(self, mouse_pos):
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

    def update_game(self):
        if not self.grid.paused:
            self.grid.update()

    def render_frame(self, events):
        self.screen.fill((255, 255, 255))
        # Drawing cells
        for y in range(self.grid.height):
            for x in range(self.grid.width):
                cell = self.grid.grid[y][x]
                color = self.get_cell_color(cell, (x, y))
                rect = (x * self.cell_size, y * self.cell_size, self.cell_size - 1, self.cell_size - 1)
                pygame.draw.rect(self.screen, color, rect)

        # Drawing grid
        for x in range(self.grid.width + 1):
            pygame.draw.line(self.screen, (200, 200, 200), (x * self.cell_size, 0), (x * self.cell_size, self.grid.height * self.cell_size))
        for y in range(self.grid.height + 1):
            pygame.draw.line(self.screen, (200, 200, 200), (0, y * self.cell_size), (self.grid.width * self.cell_size, y * self.cell_size))

        self.draw_text('Cycle: '+str(self.grid.cycle), (self.screen_width-275, 10), (0, 0, 0))

        # Interface update
        pygame_widgets.update(events)
        pygame.display.update()

    def get_cell_color(self, cell, pos):
        mouse_pos = pygame.mouse.get_pos()
        hover_pos = (mouse_pos[0] // self.cell_size, mouse_pos[1] // self.cell_size)

        hover = pos == hover_pos

        return self.grid.rules.cell_colour(cell.state, hover)

    def run(self):
        while self.running:
            events = pygame.event.get()
            self.handle_events(events)
            self.update_game()
            self.render_frame(events)
            self.clock.tick(self.fps)

        pygame.quit()
