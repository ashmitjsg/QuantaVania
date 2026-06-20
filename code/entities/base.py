"""Base sprite types shared by every entity: Generic + simple animated variants."""

import pygame
from core.settings import ANIMATION_SPEED, LEVEL_LAYERS


class Generic(pygame.sprite.Sprite):
    def __init__(self, position, surface, group, z_index=LEVEL_LAYERS['main']):
        super().__init__(group)
        self.image = surface
        self.rect = self.image.get_rect(topleft=position)
        self.z_index = z_index


## Simple invisible collidable block placed over shoot_monsters / foreground tree
## tops, so the player collides with the tree top and not the trunk.
class CollidableBlock(Generic):
    def __init__(self, position, size, group):
        surface = pygame.Surface(size)
        super().__init__(position, surface, group)


## Simple animated sprite (loops forever)
class AnimatedSprite(Generic):
    def __init__(self, assets, position, group, z_index=LEVEL_LAYERS['main']):
        self.animation_frames = assets
        self.frame_index = 0
        super().__init__(position, self.animation_frames[self.frame_index], group, z_index)

    def animate(self, dt):
        self.frame_index += ANIMATION_SPEED * dt
        if self.frame_index >= len(self.animation_frames):
            self.frame_index = 0
        self.image = self.animation_frames[int(self.frame_index)]

    def update(self, dt):
        self.animate(dt)


class ParticleEffect(AnimatedSprite):
    def __init__(self, assets, position, group):
        super().__init__(assets, position, group)
        self.rect = self.image.get_rect(center=position)

    def animate(self, dt):  # Animate only once (not forever)
        self.frame_index += ANIMATION_SPEED * dt
        if self.frame_index < len(self.animation_frames):
            self.image = self.animation_frames[int(self.frame_index)]
        else:
            self.kill()  # destroy the particle effect after one animation
