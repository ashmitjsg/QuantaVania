"""Camera-offset sprite group: draws level sprites relative to the player.

Extracted from custom_level.py so the level scene focuses on game logic while the
camera/rendering concern lives here (single responsibility).
"""

import pygame
from core.settings import (
    HORIZON_COLOR,
    HORIZON_TOP_COLOR,
    LEVEL_LAYERS,
    SEA_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from pygame.math import Vector2 as vector


class CameraGroup(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = vector()

    def draw_horizon(self):
        horizon_position = self.horizon_y - self.offset.y

        if horizon_position < 0:
            self.display_surface.fill(SEA_COLOR)

        if horizon_position < WINDOW_HEIGHT:
            # Sea
            sea_rect = pygame.Rect(0, horizon_position, WINDOW_WIDTH, WINDOW_HEIGHT - horizon_position)
            pygame.draw.rect(self.display_surface, SEA_COLOR, sea_rect)

            # Horizon Lines
            horizon_rect_1 = pygame.Rect(0, horizon_position - 10, WINDOW_WIDTH, 10)
            horizon_rect_2 = pygame.Rect(0, horizon_position - 16, WINDOW_WIDTH, 4)
            horizon_rect_3 = pygame.Rect(0, horizon_position - 20, WINDOW_WIDTH, 2)
            pygame.draw.rect(self.display_surface, HORIZON_TOP_COLOR, horizon_rect_1)
            pygame.draw.rect(self.display_surface, HORIZON_TOP_COLOR, horizon_rect_2)
            pygame.draw.rect(self.display_surface, HORIZON_TOP_COLOR, horizon_rect_3)
            pygame.draw.line(
                self.display_surface, HORIZON_COLOR, (0, horizon_position), (WINDOW_WIDTH, horizon_position), 3
            )

    def custom_draw(self, player):
        ## offset should be relative to player
        self.offset.x = player.rect.centerx - WINDOW_WIDTH / 2
        self.offset.y = player.rect.centery - WINDOW_HEIGHT / 2

        ## Draw Clouds
        for sprite in self:
            if sprite.z_index == LEVEL_LAYERS['clouds']:
                offset_rect = sprite.rect.copy()
                offset_rect.center -= self.offset
                # self.display_surface.blit(sprite.image, offset_rect)

        ## Draw Horizon
        # self.draw_horizon()

        ## Draw everything except clouds
        for sprite in self:
            ## Drawing everything according to their z-index
            for layer in LEVEL_LAYERS.values():
                if sprite.z_index == layer and sprite.z_index != LEVEL_LAYERS['clouds']:
                    ## draw everything relative to the player
                    offset_rect = sprite.rect.copy()
                    offset_rect.center -= self.offset
                    self.display_surface.blit(sprite.image, offset_rect)
