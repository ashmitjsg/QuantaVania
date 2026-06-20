"""Enemy sprites and their projectiles: CrabMonster, ShootMonster, ShootMonsterBullet."""

from random import choice, randint

import pygame
from core.settings import ANIMATION_SPEED, DIALOG_TEXT_COLOR, TILE_SIZE
from core.support import load_images_cached, load_images_dict_cached
from core.timer import Timer
from pygame.math import Vector2 as vector

from .base import Generic, ParticleEffect


class CrabMonster(Generic):
    def __init__(self, assets, position, group, collision_sprites, all_sprites_group, num_qubits=3):
        ## Health & State
        self.state = randint(0, 2**num_qubits - 1)
        self.max_health = 100
        self.health = 100
        self.explosion_surfaces = load_images_cached('graphics/items/explosion')
        self.all_sprites_group = all_sprites_group

        ## Animation
        self.animation_frames = assets
        self.frame_index = 0
        self.orientation = 'right'
        surface = self.animation_frames[f'run_{self.orientation}'][self.frame_index]
        super().__init__(position, surface, group)
        self.rect.bottom = self.rect.top + TILE_SIZE
        self.mask = pygame.mask.from_surface(self.image)
        self.image.set_alpha((self.health / self.max_health) * 255)

        ## Movement
        self.direction = vector(choice((1, -1)), 0)
        self.orientation = 'left' if self.direction.x < 0 else 'right'
        self.position = vector(self.rect.topleft)
        self.speed = 120
        self.collision_sprites = collision_sprites

        ## Destroy crab monster at the beginning if he is not on the floor
        if not [
            sprite for sprite in self.collision_sprites if sprite.rect.collidepoint(self.rect.midbottom + vector(0, 10))
        ]:
            self.kill()

        ## Blit State of Enemy on it's face
        self.state_bg_surface = pygame.surface.Surface((30, 24))
        self.state_bg_surface.fill("white")
        self.image.blit(self.state_bg_surface, (40, 8))
        self.font = pygame.font.Font("graphics/ui/ARCADEPI.TTF", 10)
        self.state_text = self.font.render(f"|{bin(self.state)[2:].zfill(num_qubits)}>", False, DIALOG_TEXT_COLOR)
        self.state_text_rect = self.state_text.get_rect(center=(18, 12))
        self.state_bg_surface.blit(self.state_text, self.state_text_rect)

    def animate(self, dt):
        current_animation = self.animation_frames[f'run_{self.orientation}']
        self.frame_index += ANIMATION_SPEED * dt
        self.frame_index = 0 if self.frame_index >= len(current_animation) else self.frame_index
        self.image = current_animation[int(self.frame_index)]
        self.mask = pygame.mask.from_surface(self.image)
        self.image.blit(self.state_bg_surface, (40, 8))
        self.image.set_alpha((self.health / self.max_health) * 255)

    def move(self, dt):
        right_gap = self.rect.bottomright + vector(1, 1)  # detect cliff on the right
        right_block = self.rect.midright + vector(1, 0)  # detect wall on the right
        left_gap = self.rect.bottomleft + vector(-1, 1)  # detect cliff on the left
        left_block = self.rect.midleft + vector(-1, 0)  # detect wall on the left

        if self.direction.x > 0:  # moving right
            floor_sprites = [sprite for sprite in self.collision_sprites if sprite.rect.collidepoint(right_gap)]
            wall_sprites = [sprite for sprite in self.collision_sprites if sprite.rect.collidepoint(right_block)]
            if wall_sprites or not floor_sprites:
                self.direction.x *= -1
                self.orientation = 'left'

        if self.direction.x < 0:  # moving left
            floor_sprites = [sprite for sprite in self.collision_sprites if sprite.rect.collidepoint(left_gap)]
            wall_sprites = [sprite for sprite in self.collision_sprites if sprite.rect.collidepoint(left_block)]
            if wall_sprites or not floor_sprites:
                self.direction.x *= -1
                self.orientation = 'right'

        self.position.x += self.direction.x * self.speed * dt
        self.rect.x = round(self.position.x)

    def check_death(self):
        if self.health <= 30:
            ParticleEffect(self.explosion_surfaces, self.rect.center, self.all_sprites_group)
            self.kill()

    def update(self, dt):
        self.animate(dt)
        self.move(dt)
        self.check_death()


class ShootMonster(Generic):
    def __init__(self, orientation, assets, position, group, damage_sprites, num_qubits=3):
        self.orientation = orientation
        self.num_qubits = num_qubits

        # Copy the assets because we flip shoot_monster_left to make shoot_monster_right;
        # copying keeps the originally imported assets unflipped.
        self.animation_frames = assets.copy()
        if orientation == 'right':
            for key, value in self.animation_frames.items():
                self.animation_frames[key] = [pygame.transform.flip(surface, True, False) for surface in value]

        self.frame_index = 0
        self.status = 'idle'
        surface = self.animation_frames[self.status][self.frame_index]
        super().__init__(position, surface, group)
        self.rect.bottom = self.rect.top + TILE_SIZE

        ## Player reference is injected by CustomLevel after the level is built.
        self.player = None

        ## ShootMonsterBullets
        self.has_shot = False
        self.attack_cooldown = Timer(2000)
        self.damage_sprites = damage_sprites

    def get_status(self):
        # No player wired yet (level still building) -> stay idle.
        if self.player is None:
            self.status = 'idle'
            return
        # if player is close enough (distance < 500px) and not on cooldown
        distance = vector(self.player.rect.center).distance_to(vector(self.rect.center))
        if distance < 500 and not self.attack_cooldown.active:
            self.status = 'attack'
        else:
            self.status = 'idle'

    def animate(self, dt):
        current_animation = self.animation_frames[self.status]
        self.frame_index += ANIMATION_SPEED * dt
        if self.frame_index >= len(current_animation):
            self.frame_index = 0
            if self.has_shot:
                self.attack_cooldown.activate()
                self.has_shot = False
        self.image = current_animation[int(self.frame_index)]

        # Only shoot when at frame 3 (showing the shooting mouth)
        if int(self.frame_index) == 2 and self.status == 'attack' and not self.has_shot:
            shoot_monster_bullet_direction = vector(-1, 0) if self.orientation == 'left' else vector(1, 0)
            # place the bullet inside the monster mouth (tuned offset)
            offset = (
                (shoot_monster_bullet_direction * 50)
                if self.orientation == 'left'
                else (shoot_monster_bullet_direction * 20)
            )
            offset += vector(0, -10)  # vertically centre to the mouth
            ShootMonsterBullet(
                self.rect.center + offset,
                shoot_monster_bullet_direction,
                [self.groups()[0], self.damage_sprites],
                self.num_qubits,
            )
            self.has_shot = True

    def update(self, dt):
        self.get_status()
        self.animate(dt)
        self.attack_cooldown.update()


class ShootMonsterBullet(Generic):
    def __init__(self, position, direction, group, num_qubits=3):
        self.quantum_state = randint(0, 2**num_qubits - 1)
        self.qubit_bullet_graphics = load_images_dict_cached('graphics/qubit_bullets')

        self.image = self.qubit_bullet_graphics[f'qb_{num_qubits}_{self.quantum_state}']
        self.rect = self.image.get_rect(center=position)

        super().__init__(position, self.image, group)
        self.mask = pygame.mask.from_surface(self.image)

        ## Movement
        self.position = vector(self.rect.topleft)
        self.direction = direction
        self.speed = 150

        ## Self destruct
        self.timer = Timer(6000)
        self.timer.activate()

    def update(self, dt):
        self.position.x += self.direction.x * self.speed * dt
        self.rect.x = round(self.position.x)

        self.timer.update()
        if not self.timer.active:
            self.kill()
