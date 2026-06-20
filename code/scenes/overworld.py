import sys

import pygame
from core.settings import *
from core.support import import_images_from_folder


class Node(pygame.sprite.Sprite):
    def __init__(self, position, status, icon_speed, path):
        super().__init__()
        self.animation_frames = import_images_from_folder(path)
        self.frame_index = 0
        self.image = self.animation_frames[self.frame_index]
        if status == 'available':
            self.status = 'available'
        else:
            self.status = 'locked'
        self.rect = self.image.get_rect(center=position)

        self.detection_zone = pygame.Rect(
            self.rect.centerx - (icon_speed / 2), self.rect.centery - (icon_speed / 2), icon_speed, icon_speed
        )

    def animate(self, dt):
        self.frame_index += ANIMATION_SPEED * dt
        if self.frame_index >= len(self.animation_frames):
            self.frame_index = 0
        self.image = self.animation_frames[int(self.frame_index)]

    def update(self, dt):
        if self.status == 'available':
            self.animate(dt)
        else:
            # Locked: show a DIMMED copy of the base frame. Build a fresh copy each
            # frame (never blit the tint back onto the shared animation frame, which
            # multiplied it toward solid black and corrupted the cached art).
            dimmed = self.animation_frames[0].copy()
            dimmed.fill((110, 110, 110), None, pygame.BLEND_RGBA_MULT)
            self.image = dimmed


class CurrentLevelMarkerIcon(pygame.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self.pos = position
        self.image = pygame.image.load('graphics/overworld/hat.png').convert_alpha()
        self.rect = self.image.get_rect(center=position)

    def update(self):
        self.rect.center = self.pos


class Overworld:
    def __init__(self, levels, start_level, max_level, surface, create_level, create_qubo=None, create_editor=None):

        # setup
        self.overworld_display_surface = surface
        self.levels = levels
        self.max_level = max_level
        self.current_level = start_level
        self.create_level = create_level
        self.create_qubo = create_qubo
        self.create_editor = create_editor

        # movement logic. Speed is in PIXELS PER SECOND and scaled by dt, so the
        # cursor moves at the same rate regardless of frame rate (desktop runs
        # uncapped/fast, the browser ~60fps - a per-frame speed made web feel slow).
        self.moving = False
        self.move_direction = pygame.math.Vector2(0, 0)
        self.speed = 600

        # sprites
        self.setup_nodes()
        self.setup_icon()
        # self.sky = Sky(8,'overworld')

        # Horizontal camera: the map is a long left-to-right wave, so scroll to keep
        # the active node on screen. camera_x is the world-x of the left screen edge.
        self.camera_x = 0.0
        self.update_camera(snap=True)

        # on-screen controls hint (no icon art exists, so use text)
        self.hint_font = pygame.font.Font('graphics/ui/ARCADEPI.TTF', 16)

        # Build button -> opens the level editor. Drawn as a plain labelled button
        # (no save-icon art, which read as "save").
        self.build_button_rect = pygame.Rect(0, 0, 150, 48)
        self.build_button_rect.topright = (WINDOW_WIDTH - 20, 20)

        # time
        self.start_time = pygame.time.get_ticks()
        self.allow_input = False
        self.timer_length = 300

    ### SUPPORT FUNCTIONS
    def setup_nodes(self):
        self.nodes = pygame.sprite.Group()

        for index, node_data in enumerate(self.levels.values()):
            # Story levels unlock by progression; player-built custom levels
            # (index >= DEFAULT_LEVEL_COUNT) are always available.
            available = index <= self.max_level or index >= DEFAULT_LEVEL_COUNT
            status = 'available' if available else 'locked'
            node_sprite = Node(node_data['node_position'], status, self.speed, node_data['node_graphics'])
            self.nodes.add(node_sprite)

    def setup_icon(self):
        self.icon = pygame.sprite.GroupSingle()
        icon_sprite = CurrentLevelMarkerIcon(self.nodes.sprites()[self.current_level].rect.center)
        self.icon.add(icon_sprite)

    def get_movement_data(self, target):
        start = pygame.math.Vector2(self.nodes.sprites()[self.current_level].rect.center)

        if target == 'next':
            end = pygame.math.Vector2(self.nodes.sprites()[self.current_level + 1].rect.center)
        else:
            end = pygame.math.Vector2(self.nodes.sprites()[self.current_level - 1].rect.center)

        return (end - start).normalize()

    ### CAMERA
    def update_camera(self, snap=False):
        """Scroll so the cursor stays centred, clamped to the map extent. Follows the
        moving icon (not just the node) so it never slides off-screen mid-move."""
        nodes = self.nodes.sprites()
        if not nodes:
            return
        focus_x = self.icon.sprite.pos[0] if self.icon.sprite else nodes[self.current_level].rect.centerx
        target = focus_x - WINDOW_WIDTH / 2
        content_right = max(n.rect.centerx for n in nodes) + 220
        max_off = max(0, content_right - WINDOW_WIDTH)
        target = max(0, min(target, max_off))
        self.camera_x = target if snap else self.camera_x + (target - self.camera_x) * 0.15

    ### FUNCTIONS TO DRAW THINGS
    def draw_paths(self):
        off = round(self.camera_x)
        if len(self.nodes.sprites()) > 1:
            points = [(node['node_position'][0] - off, node['node_position'][1]) for node in self.levels.values()]
            pygame.draw.lines(self.overworld_display_surface, '#a04f45', False, points, 6)

            ### FUNCTIONS TO HANDLE INPUTS

    def event_loop(self):
        for event in pygame.event.get():
            # Detect if user wants to quit the game
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            # Click the Build button -> open the level editor
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.create_editor
                and self.build_button_rect.collidepoint(event.pos)
            ):
                self.create_editor()

    def input(self):
        keys = pygame.key.get_pressed()

        # Cursor can slide across EVERY node (so the player can reach unlocked
        # custom levels past locked default ones); only entering is gated.
        last_node = len(self.nodes.sprites()) - 1

        if not self.moving and self.allow_input:
            if keys[pygame.K_RIGHT] and self.current_level < last_node:
                self.move_direction = self.get_movement_data('next')
                self.current_level += 1
                self.moving = True
            elif keys[pygame.K_LEFT] and self.current_level > 0:
                self.move_direction = self.get_movement_data('previous')
                self.current_level -= 1
                self.moving = True
            elif keys[pygame.K_SPACE] or keys[pygame.K_RETURN] or keys[pygame.K_KP_ENTER]:
                # Only open the level if it's unlocked; locked nodes can be hovered
                # but not entered.
                if self.nodes.sprites()[self.current_level].status == 'available':
                    self.create_level(self.current_level)
            elif keys[pygame.K_q] and self.create_qubo:
                self.create_qubo()
            elif keys[pygame.K_b] and self.create_editor:
                self.create_editor()

    def update_icon_pos(self, dt):
        if self.moving and self.move_direction:
            step = self.speed * dt
            self.icon.sprite.pos += self.move_direction * step
            target = self.nodes.sprites()[self.current_level].rect.center
            # Stop once within one step of the target and snap exactly onto the node,
            # so the cursor always lands on a node (never overshoots off-screen).
            if pygame.math.Vector2(self.icon.sprite.pos).distance_to(target) <= max(step, 2):
                self.icon.sprite.pos = pygame.math.Vector2(target)
                self.moving = False
                self.move_direction = pygame.math.Vector2(0, 0)

    def input_timer(self):
        if not self.allow_input:
            current_time = pygame.time.get_ticks()
            if current_time - self.start_time >= self.timer_length:
                self.allow_input = True

    ### FUNCTION TO RUN & UPDATE EVERYTHING
    def run(self, dt):
        ## Updating
        self.event_loop()
        self.input_timer()
        self.input()
        self.update_icon_pos(dt)
        self.icon.update()
        self.nodes.update(dt)

        self.update_camera()

        ## Drawing (everything in world space is shifted left by the camera)
        self.overworld_display_surface.fill(SKY_COLOR)
        off = round(self.camera_x)
        self.draw_paths()
        for node in self.nodes.sprites():
            self.overworld_display_surface.blit(node.image, node.rect.move(-off, 0))
        icon = self.icon.sprite
        self.overworld_display_surface.blit(icon.image, icon.rect.move(-off, 0))
        self.draw_hint()

    def draw_hint(self):
        hint = "ARROWS move   ENTER/SPACE play   Q QUBO   B build"
        surf = self.hint_font.render(hint, False, STATS_TEXT_COLOR)
        self.overworld_display_surface.blit(surf, (20, WINDOW_HEIGHT - 36))

        # Build button (top-right): plain labelled button.
        if self.create_editor:
            pygame.draw.rect(self.overworld_display_surface, BUTTON_BG_COLOR, self.build_button_rect, border_radius=6)
            pygame.draw.rect(
                self.overworld_display_surface, BUTTON_LINE_COLOR, self.build_button_rect, 2, border_radius=6
            )
            label = self.hint_font.render("+ BUILD", False, STATS_TEXT_COLOR)
            self.overworld_display_surface.blit(label, label.get_rect(center=self.build_button_rect.center))
