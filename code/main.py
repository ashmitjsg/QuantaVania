"""QuantaVania - entry point (desktop + browser via pygbag).

Browser-build rules, learned the hard way (see Quantum-Breakout):
  1. Bring the SDL display up (pygame.init + set_mode) BEFORE importing the game
     modules - importing image/font-loading code before the canvas exists breaks
     display init in pygbag.
  2. Never import numpy on the startup path. Importing numpy inside pygbag poisons
     the SDL display. qcge's backend="auto" resolves to its pure-Python simulator
     in the browser (real Qiskit on desktop), and the QUBO scene uses a pure-Python
     simulated annealer in the browser - so no numpy on the web path.

Assets (graphics/, challenges/, saved_levels/) are resolved relative to the
current working directory, so run from the repository root:  python code/main.py
(the web build co-locates main.py with the assets, see WEB_BUILD.md).
"""

import asyncio

import pygame
from core.paths import ensure_cwd
from core.settings import WINDOW_HEIGHT, WINDOW_WIDTH


async def main():
    # Resolve the asset root (works for desktop code/ layout and the web bundle)
    # before anything loads an asset.
    ensure_cwd()

    # Bring up the audio mixer with a LARGER BUFFER before pygame.init(), so the
    # browser/pygbag audio doesn't underrun (the small default buffer causes the
    # periodic stutter heard in the web build). Guarded: a machine with no audio
    # device shouldn't crash the game.
    try:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
    except pygame.error:
        pass

    # Display first, then import the (image/font-loading) game modules.
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("QuantaVania")

    game = Game(screen)
    await game.run()


class Game:
    def __init__(self, display_surface):
        # Imported here (not at module top) so the display exists first - required
        # for the pygbag/browser build.
        from os import walk

        from core.support import import_images_from_folder, import_images_from_folder_as_dict, import_levels
        from scenes.manager import SceneManager
        from scenes.overworld import Overworld

        self._walk = walk
        self._import_folder = import_images_from_folder
        self._import_folder_dict = import_images_from_folder_as_dict
        self._import_levels = import_levels
        self._Overworld = Overworld

        self.display_surface = display_surface
        self.clock = pygame.time.Clock()
        self.import_graphics()

        ## Game Attributes
        self.max_level = 1

        ## Scene/state machine: the active state (overworld / level / qubo) is a
        ## scene object; SceneManager forwards the per-frame tick to it.
        self.manager = SceneManager()

        ## Assets Data
        self.asset_dictionary = {
            'clouds': self.clouds,
            'land': self.land_tiles,
            'water bottom': self.water_bottom,
            'water top': self.water_top_animation,
            'gold': self.gold,
            'silver': self.silver,
            'diamond': self.diamond,
            'particles': self.particles,
            'qcomps': self.qcomps,
            'spikes': self.spikes,
            'crab_monster': self.crab_monster,
            'shoot_monster': self.shoot_monster,
            'explosion': self.explosion,
            'player': self.player_graphics,
        }

        ## Import Saved Levels
        self.all_levels = import_levels('saved_levels')

        ## Overworld is the base scene; keep a reference so the QUBO scene can
        ## return to it (preserving its current level).
        self.overworld = self._Overworld(
            self.all_levels,
            0,
            self.max_level,
            self.display_surface,
            self.create_level,
            self.create_qubo,
            self.create_editor,
        )
        self.manager.go(self.overworld)

        ## CURSOR
        cursor_surface = pygame.image.load('graphics/cursors/mouse.png').convert_alpha()
        cursor = pygame.cursors.Cursor((0, 0), cursor_surface)
        pygame.mouse.set_cursor(cursor)

    def create_level(self, current_level):
        from scenes.custom_level import CustomLevel

        self.manager.go(
            CustomLevel(
                current_level,
                self.all_levels[f'level_{current_level}']['unlock'],
                self.all_levels[f'level_{current_level}']['data'],
                self.switch,
                self.create_overworld,
                self.asset_dictionary,
                self.level_sounds,
            )
        )

    def create_overworld(self, current_level, new_max_level):
        # Only STORY-level completions advance the unlock. A story level's unlock
        # value is <= DEFAULT_LEVEL_COUNT; a custom level passes a large index
        # (or 0 on exit/death), which must NOT unlock story levels. Custom levels
        # are always available regardless of max_level.
        from core.config import DEFAULT_LEVEL_COUNT

        if self.max_level < new_max_level <= DEFAULT_LEVEL_COUNT:
            self.max_level = new_max_level
        # Reload from disk so levels just added in the editor show up immediately.
        self.all_levels = self._import_levels('saved_levels')
        self.overworld = self._Overworld(
            self.all_levels,
            current_level,
            self.max_level,
            self.display_surface,
            self.create_level,
            self.create_qubo,
            self.create_editor,
        )
        self.manager.go(self.overworld)

    def create_editor(self):
        """Open the level builder/editor scene (overworld -> press B). The editor
        exits via its in-canvas Save button (right-click it), which saves the level
        and returns to the overworld."""
        from scenes.editor import Editor

        self.manager.go(
            Editor(self.land_tiles, self.switch, self.create_overworld, self.overworld.current_level, self.max_level)
        )

    def create_qubo(self):
        """Launch the TSP/QUBO challenge scene (dual backend: D-Wave desktop,
        pure-Python sim in the browser). ESC / Back returns to the overworld."""
        from quantum.qubo_minigame import QuboMiniGame

        self.manager.go(QuboMiniGame(self.display_surface, on_back=self.back_to_overworld))

    def back_to_overworld(self):
        self.manager.go(self.overworld)

    def import_graphics(self):
        walk = self._walk
        load = pygame.image.load
        self.clouds = self._import_folder('graphics/clouds')

        self.land_tiles = self._import_folder_dict('graphics/terrain/land')
        self.water_bottom = load('graphics/terrain/water/water_bottom.png').convert_alpha()
        self.water_top_animation = self._import_folder('graphics/terrain/water/animation')

        self.gold = self._import_folder('graphics/items/gold')
        self.silver = self._import_folder('graphics/items/silver')
        self.diamond = self._import_folder('graphics/items/diamond')
        self.particles = self._import_folder('graphics/items/particle')

        self.qcomps = {
            folder: self._import_folder(f'graphics/terrain/qcomp/{folder}')
            for folder in list(walk('graphics/terrain/qcomp'))[0][1]
        }

        self.spikes = load('graphics/enemies/spikes/spikes.png').convert_alpha()
        self.crab_monster = {
            folder: self._import_folder(f'graphics/enemies/crab_monster/{folder}')
            for folder in list(walk('graphics/enemies/crab_monster'))[0][1]
        }
        self.shoot_monster = {
            folder: self._import_folder(f'graphics/enemies/shoot_monster_left/{folder}')
            for folder in list(walk('graphics/enemies/shoot_monster_left'))[0][1]
        }
        self.explosion = self._import_folder('graphics/items/explosion')

        self.player_graphics = {
            folder: self._import_folder(f'graphics/player/{folder}') for folder in list(walk('graphics/player'))[0][1]
        }

        # sounds
        self.level_sounds = {
            'coin': pygame.mixer.Sound('audio/coin.ogg'),
            'hit': pygame.mixer.Sound('audio/hit.ogg'),
            'jump': pygame.mixer.Sound('audio/jump.ogg'),
            'music': pygame.mixer.Sound('audio/SuperHero.ogg'),
        }

    def switch(self, custom_level_grid=None, level_index=0):
        """Editor -> playtest handoff: build and play the given grid immediately
        (without saving it). level_index sets the qubit count / dialogue context."""
        if custom_level_grid:
            from scenes.custom_level import CustomLevel

            self.manager.go(
                CustomLevel(
                    level_index,
                    level_index,
                    custom_level_grid,
                    self.switch,
                    self.create_overworld,
                    self.asset_dictionary,
                    self.level_sounds,
                )
            )

    async def run(self):
        while True:
            # Clamp dt so a slow frame (e.g. building a level) can't produce a huge
            # step that makes physics explode and the player die on level entry.
            dt = min(self.clock.tick() / 1000, 0.05)
            self.manager.run(dt)
            pygame.display.update()
            await asyncio.sleep(0)  # yield to the browser each frame (no-op on desktop)


if __name__ == '__main__':
    asyncio.run(main())
