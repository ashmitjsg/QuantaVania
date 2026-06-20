"""Ambient + collectible sprites: Cloud, Coin, Spikes."""

from random import randint

import pygame
from core.settings import LEVEL_LAYERS
from pygame.math import Vector2 as vector

from .base import AnimatedSprite, Generic


class Cloud(Generic):
    def __init__(self, position, surface, group, left_limit):
        super().__init__(position, surface, group, LEVEL_LAYERS['clouds'])
        self.left_limit = left_limit

        # Movement
        self.position = vector(self.rect.topleft)
        self.speed = randint(20, 30)

    def update(self, dt):
        self.position.x -= self.speed * dt
        self.rect.x = self.position.x

        if self.rect.x <= self.left_limit:
            self.kill()


class Coin(AnimatedSprite):
    def __init__(self, coin_type, assets, position, group):
        super().__init__(assets, position, group)
        self.rect = self.image.get_rect(center=position)
        self.coin_type = coin_type


class Spikes(Generic):
    def __init__(self, surface, position, group):
        super().__init__(position, surface, group)
        self.mask = pygame.mask.from_surface(self.image)
