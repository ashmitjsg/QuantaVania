"""Backward-compatible aggregator for the split config/content modules.

Historically everything lived here as one god-module that the whole game imported
via ``from settings import *``. It is now split into:
  - config.py    - engine tunables (window, sizes, colors, layers, gate codes)
  - game_data.py - game content (editor palette, dialogues, basis states, QUBO ranges)

This module re-exports both so existing ``from settings import *`` callers keep
working unchanged. New code can import the specific module instead.
"""

from core.config import *  # noqa: F401,F403
from core.game_data import *  # noqa: F401,F403
