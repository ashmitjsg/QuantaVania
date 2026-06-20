"""Resolve the asset root and make it the working directory.

Every asset path in the game is relative to the asset root (``graphics/``,
``audio/``, ``challenges/``, ``saved_levels/``). On desktop this module lives in
``code/core/`` with the assets at the repo root two levels up; the pygbag build
co-locates ``main.py``/packages with the assets at the bundle root. :func:`ensure_cwd`
walks up from this file until it finds the asset marker and ``chdir()``s there, so
the game runs no matter where it was launched from (e.g. ``python code/main.py``).
"""

import os

_MARKER = "graphics"  # a directory that only exists at the asset root
_MAX_UP = 4  # search this file's dir + up to 4 ancestors


def ensure_cwd():
    """chdir to the asset root and return it. Idempotent."""
    current = os.path.dirname(os.path.abspath(__file__))
    for _ in range(_MAX_UP + 1):
        if os.path.isdir(os.path.join(current, _MARKER)):
            os.chdir(current)
            return current
        parent = os.path.dirname(current)
        if parent == current:  # reached filesystem root
            break
        current = parent
    return os.getcwd()
