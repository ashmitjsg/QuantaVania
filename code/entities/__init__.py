"""Game entities (pygame sprites), split by role.

Re-exported flat so callers can ``from entities import Player, CrabMonster, ...``
without caring which submodule a class lives in.
"""

from .base import AnimatedSprite, CollidableBlock, Generic, ParticleEffect
from .enemies import CrabMonster, ShootMonster, ShootMonsterBullet
from .environment import Cloud, Coin, Spikes
from .player import Player, QubitBullet

__all__ = [
    "Generic",
    "CollidableBlock",
    "AnimatedSprite",
    "ParticleEffect",
    "Cloud",
    "Coin",
    "Spikes",
    "CrabMonster",
    "ShootMonster",
    "ShootMonsterBullet",
    "Player",
    "QubitBullet",
]
