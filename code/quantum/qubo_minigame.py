"""TSP / QUBO challenge scene (embeddable, desktop + browser).

Refactored from the original standalone ``qubo_minigame.py`` script into a
``QuboMiniGame`` scene that draws on a shared display surface and is launched
from the overworld (press Q), returning on ESC / Back. The heavy solve runs via
:class:`qubo_challenge.SolveQubo` - D-Wave annealing on desktop, a pure-Python
simulated annealer in the browser - and the city graphs are drawn with pygame
(:func:`tsp_render.draw_tsp_graph`), so there is no matplotlib/PNG dependency.

Run standalone for quick testing with ``python qubo_minigame.py`` (desktop).
"""

import pygame
from core.settings import *

from quantum.qubo_challenge import SolveQubo
from quantum.tsp_render import draw_tsp_graph


class Button:
    def __init__(self, x, y, image, scale=1):
        width, height = image.get_width(), image.get_height()
        self.image = pygame.transform.scale(image, (int(width * scale), int(height * scale))).convert_alpha()
        self.rect = self.image.get_rect(topleft=(x, y))
        self.clicked = False

    def draw(self, surface):
        """Blit the button; return True once per click (rising edge)."""
        action = False
        pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
                self.clicked = True
                action = True
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        surface.blit(self.image, self.rect)
        return action


class Bar:
    def __init__(self, x, y, w, h, range_min, range_max, horizontal=False):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.range_min, self.range_max = range_min, range_max
        self.current = range_max
        self.horizontal = horizontal

    def draw(self, surface):
        span = (self.range_max - self.range_min) or 1
        ratio = (self.current - self.range_min) / span
        ratio = max(0.0, min(1.0, ratio))
        pygame.draw.rect(surface, (255, 0, 0), (self.x, self.y, self.w, self.h))
        if self.horizontal:
            pygame.draw.rect(surface, (0, 255, 0), (self.x, self.y, self.w * ratio, self.h))
        else:
            pygame.draw.rect(surface, (0, 255, 0), (self.x, self.y, self.w, self.h * ratio))


class QuboMiniGame:
    """Embeddable TSP/QUBO challenge scene. Call :meth:`run` once per frame."""

    def __init__(self, surface, on_back=None, file_name="rat195.tsp"):
        self.surface = surface
        self.on_back = on_back
        self.file_name = file_name

        self.pf_max, self.pf_min = 1, 0
        self.r_max = PARAMETER_RANGE[file_name][0]
        self.r_min = PARAMETER_RANGE[file_name][1]

        self.qubo = SolveQubo(f"challenges/{file_name}")
        self.font = pygame.font.Font("graphics/ui/ARCADEPI.TTF", 20)

        self.pf_bar = Bar(906, 60, 45, 385, self.pf_min, self.pf_max)
        self.r_bar = Bar(150, 500, 980, 45, self.r_min, self.r_max, horizontal=True)

        increment = pygame.image.load("graphics/ui/increment.png")
        decrement = pygame.image.load("graphics/ui/decrement.png")
        calculate = pygame.image.load("graphics/ui/Calculate.png")
        calculate_qa = pygame.image.load("graphics/ui/Calculate(QA).png")
        back = pygame.image.load("graphics/ui/back.png")
        self.increment_button = Button(1141, 500, increment)
        self.decrement_button = Button(75, 500, decrement)
        self.calculate_button = Button(817, 622, calculate)
        self.calculate_button_qa = Button(400, 622, calculate_qa)
        self.back_button = Button(100, 600, back)

        self.bg = pygame.image.load("graphics/ui/minigame bg.png").convert_alpha()

        # Solve once up-front so the player sees an initial problem/solution.
        self.energy = 0.0
        self._solve(self.r_max)

    def _solve(self, relaxation):
        self.pf_current, self.energy = self.qubo.run(relaxation)
        self.pf_bar.current = self.pf_current

    def _graph_rects(self):
        # Two side-by-side graph panels (problem, solution), matching the bg art.
        return pygame.Rect(80, 60, 350, 400), pygame.Rect(485, 60, 350, 400)

    def draw_graphs(self):
        problem_rect, solution_rect = self._graph_rects()
        cities = self.qubo.last_cities
        draw_tsp_graph(self.surface, cities, None, problem_rect, font=self.font, title="Problem")
        if self.qubo.last_order is not None:
            draw_tsp_graph(self.surface, cities, self.qubo.last_order, solution_rect, font=self.font, title="Solution")

    def draw_text(self):
        energy_surface = self.font.render(f"Energy: {self.energy:.1f}", False, STATS_TEXT_COLOR)
        pf_surface = self.font.render(f"Pf: {self.pf_bar.current:.2f}", False, STATS_TEXT_COLOR)
        r_surface = self.font.render(f"R: {self.r_bar.current:.1f}", False, STATS_TEXT_COLOR)
        self.surface.blit(energy_surface, (970, 64))
        self.surface.blit(pf_surface, (970, 114))
        self.surface.blit(r_surface, (970, 164))

    def _adjust_r(self, delta):
        self.r_bar.current = max(self.r_min, min(self.r_max, self.r_bar.current + delta))

    def event_loop(self):
        key_step = (self.r_max - self.r_min) / 20  # bigger than the click step
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.on_back:
                        self.on_back()
                # Keyboard play: UP/DOWN adjust R, ENTER/SPACE solve.
                elif event.key == pygame.K_UP:
                    self._adjust_r(key_step)
                elif event.key == pygame.K_DOWN:
                    self._adjust_r(-key_step)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self._solve(self.r_bar.current)

    def input(self):
        step = (self.r_max - self.r_min) / 100
        if self.increment_button.draw(self.surface):
            self.r_bar.current = min(self.r_max, self.r_bar.current + step)
        if self.decrement_button.draw(self.surface):
            self.r_bar.current = max(self.r_min, self.r_bar.current - step)
        if self.calculate_button.draw(self.surface):
            self._solve(self.r_bar.current)
        if self.calculate_button_qa.draw(self.surface):
            self._solve(self.r_bar.current)
        if self.back_button.draw(self.surface) and self.on_back:
            self.on_back()

    def run(self, dt=0.0):
        self.event_loop()
        self.surface.blit(self.bg, (0, 0))
        self.draw_graphs()
        self.input()
        self.pf_bar.draw(self.surface)
        self.r_bar.draw(self.surface)
        self.draw_text()


# Standalone desktop entry (quick test): python qubo_minigame.py
if __name__ == '__main__':
    from core.paths import ensure_cwd

    ensure_cwd()
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("TSP QUBO Solver")
    clock = pygame.time.Clock()
    scene = QuboMiniGame(screen, on_back=lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)))
    running = True
    while running:
        dt = clock.tick(30) / 1000
        scene.run(dt)
        pygame.display.update()
