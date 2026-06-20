"""The player avatar and the qubit bullets it fires."""

import pygame
from core.settings import ANIMATION_SPEED, GRAVITY, PLAYER_SPEED, WINDOW_HEIGHT, WINDOW_WIDTH
from core.support import load_images_dict_cached
from core.timer import Timer
from pygame.math import Vector2 as vector

from .base import Generic


class Player(Generic):
    def __init__(self, position, assets, group, collision_sprites, jump_sound, qubit_bullet_group, qubit_bullet=30):
        ## Animation
        self.animation_frames = assets
        self.frame_index = 0
        self.status = 'idle'
        self.orientation = 'right'
        surface = self.animation_frames[f'{self.status}_{self.orientation}'][self.frame_index]

        ## Stats
        self.max_health_damage = 100
        initial_health = initial_shield = 99
        self.health_damage = self.max_health_damage - initial_health
        self.max_shield_damage = 100
        self.shield_damage = self.max_shield_damage - initial_shield

        ## Qubit Bullets
        self.quantum_state = 0
        self.qubit_bullets = qubit_bullet
        self.qubit_bullet_group = qubit_bullet_group

        super().__init__(position, surface, group)
        self.mask = pygame.mask.from_surface(self.image)

        ## Movement
        self.direction = vector()
        self.position = vector(self.rect.center)
        self.speed = PLAYER_SPEED
        self.gravity = GRAVITY
        self.on_floor = False

        ## Collision
        self.collision_sprites = collision_sprites
        self.hitbox = self.rect.inflate(-50, 0)  # tuned

        ## Invulnerability Timer
        self.invulnerability_timer = Timer(200)

        ## Sounds
        self.jump_sound = jump_sound
        self.jump_sound.set_volume(0.1)

    def get_status(self):
        if self.direction.y < 0:
            self.status = 'jump'
        elif self.direction.y > 1:
            self.status = 'fall'
        else:
            self.status = 'run' if self.direction.x != 0 else 'idle'

    def animate(self, dt):
        current_animation = self.animation_frames[f'{self.status}_{self.orientation}']
        self.frame_index += ANIMATION_SPEED * dt
        if self.frame_index >= len(current_animation):
            self.frame_index = 0
        self.image = current_animation[int(self.frame_index)]
        self.mask = pygame.mask.from_surface(self.image)

        if self.invulnerability_timer.active:
            invulnerability_mode_surface = self.mask.to_surface()
            invulnerability_mode_surface.set_colorkey('black')
            self.image = invulnerability_mode_surface

    def input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RIGHT]:
            self.direction.x = 1
            self.orientation = 'right'
        elif keys[pygame.K_LEFT]:
            self.direction.x = -1
            self.orientation = 'left'
        else:
            self.direction.x = 0

        ## Jump
        if keys[pygame.K_SPACE] and self.on_floor:
            self.jump_sound.play()
            self.direction.y = -2

    def move(self, dt):
        ## Horizontal Movement
        self.position.x += self.direction.x * self.speed * dt
        self.hitbox.centerx = round(self.position.x)
        self.rect.centerx = self.hitbox.centerx
        self.collision('horizontal')

        ## Vertical Movement
        self.position.y += self.direction.y * self.speed * dt
        self.hitbox.centery = round(self.position.y)
        self.rect.centery = self.hitbox.centery
        self.collision('vertical')

    def apply_gravity(self, dt):
        self.direction.y += self.gravity * dt
        self.rect.y += self.gravity

    def check_on_floor(self):
        floor_rect = pygame.Rect(self.hitbox.bottomleft, (self.hitbox.width, 2))
        floor_sprites = [sprite for sprite in self.collision_sprites if sprite.rect.colliderect(floor_rect)]
        self.on_floor = True if floor_sprites else False

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox):
                if direction == 'horizontal':
                    if self.direction.x > 0:  # moving right
                        self.hitbox.right = sprite.rect.left
                    if self.direction.x < 0:  # moving left
                        self.hitbox.left = sprite.rect.right
                    self.rect.centerx = self.hitbox.centerx
                    self.position.x = self.hitbox.centerx
                else:  # vertical
                    if self.direction.y < 0:  # moving up
                        self.hitbox.top = sprite.rect.bottom
                    if self.direction.y > 0:  # moving down
                        self.hitbox.bottom = sprite.rect.top
                    self.rect.centery = self.hitbox.centery
                    self.position.y = self.hitbox.centery
                    self.direction.y = 0  # reset vertical speed (and gravity)

    def damage(self):
        if not self.invulnerability_timer.active:
            self.invulnerability_timer.activate()
            self.direction.y -= 1.5
            if self.shield_damage:
                self.shield_damage += 10
            if self.shield_damage > 100:
                self.shield_damage = 99
                self.health_damage += 10
            if self.health_damage > 100:
                self.health_damage = 100

    def create_qubit_bullet(self, qubit_bullet_state, num_qubits=3):
        bullet_start_position = (WINDOW_WIDTH / 2 + 44, WINDOW_HEIGHT / 2)
        bullet_direction = 1 if self.orientation == 'right' else -1
        return QubitBullet(
            qubit_bullet_state, self.qubit_bullet_group, bullet_start_position, bullet_direction, num_qubits
        )

    def update(self, dt):
        self.apply_gravity(dt)
        self.move(dt)
        self.check_on_floor()
        self.invulnerability_timer.update()
        self.get_status()
        self.animate(dt)


class QubitBullet(Generic):
    def __init__(self, qubit_bullet_state, group, position, direction=1, num_qubits=3):
        self.qubit_bullet_state = qubit_bullet_state
        self.direction = direction

        self.qubit_bullet_graphics = load_images_dict_cached('graphics/qubit_bullets')
        self.image = self.qubit_bullet_graphics[f'qb_{num_qubits}_{self.qubit_bullet_state}']

        if self.direction == -1:
            self.image = pygame.transform.flip(self.image, True, False)
        self.rect = self.image.get_rect(center=position)

        self.mask = pygame.mask.from_surface(self.image)
        super().__init__(position, self.image, group)

        # Speed in px/sec, dt-scaled so it's frame-rate independent (a fixed
        # per-frame step crawled at the browser's ~60fps vs uncapped desktop).
        self.speed = 230
        self._pos_x = float(self.rect.x)

    def update(self, dt=0.0):
        self._pos_x += self.speed * self.direction * dt
        self.rect.x = round(self._pos_x)
        if self.rect.x >= WINDOW_WIDTH + 200 or self.rect.x <= -200:
            self.kill()
