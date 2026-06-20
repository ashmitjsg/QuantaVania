"""Minimal scene / state machine for QuantaVania.

The game has a few top-level states - the overworld, an active level, and the
QUBO/TSP challenge (plus a level editor). Rather than branching on a string
``status`` in the main loop, the active state is a *scene object* and
:class:`SceneManager` delegates the per-frame tick to it. Scenes trigger
transitions through callbacks injected by ``Game`` (``create_level`` /
``create_overworld`` / ``create_qubo`` / ``back_to_overworld``), which swap the
manager's current scene.

This is the State pattern: the behaviour for each state lives in that state's
object, so adding or changing a state never touches the loop. Scenes are
duck-typed - any object with ``run(dt)`` qualifies (Overworld, CustomLevel and
QuboMiniGame all already have it); :class:`Scene` just documents the contract.
"""


class Scene:
    """Protocol for a top-level game state. ``run`` advances + draws one frame."""

    def run(self, dt):  # pragma: no cover - interface only
        raise NotImplementedError


class SceneManager:
    """Holds the active scene and forwards the per-frame tick to it."""

    def __init__(self):
        self._current = None
        self.exit = False

    @property
    def current(self):
        return self._current

    def go(self, scene):
        """Make ``scene`` the active state (replaces the previous one)."""
        self._current = scene

    def run(self, dt):
        if self._current is not None:
            self._current.run(dt)
