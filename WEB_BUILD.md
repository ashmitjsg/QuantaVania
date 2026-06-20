# Browser build (pygbag → itch.io)

QuantaVania runs in the browser via [pygbag](https://github.com/pygame-web/pygbag),
which compiles the pygame game to WebAssembly (Pyodide). The same `code/main.py`
is the entry point for desktop and web (it is an `asyncio` loop that yields a frame
to the browser each tick; on desktop that yield is a no-op).

## What changes in the browser

| Subsystem | Desktop | Browser |
|-----------|---------|---------|
| Circuit grid (qcge) | real Qiskit (`backend="auto"`) | qcge pure-Python statevector sim |
| QUBO / TSP challenge | D-Wave annealing (`pyqubo`+`neal`, or a real QPU with a token) | pure-Python simulated annealer |
| TSP graph drawing | pygame (`tsp_render`) | pygame (`tsp_render`) |

Both quantum paths auto-select: qcge's `backend="auto"` and
`qubo_challenge.get_qubo_backend()` fall back to their pure-Python implementations
when Qiskit / the D-Wave stack are absent (they are in Pyodide).

## CRITICAL: the browser build must stay numpy-free

Importing **numpy** inside pygbag breaks the SDL display (`set_mode()` hangs /
*"The video driver did not add any displays"* → grey screen). pygbag preloads the
numpy wheel at boot from a scan of `main.py`, and merely loading it poisons display
init. So:

- `main.py` must not import numpy, and nothing on its startup path may either.
  `import qcge` is numpy-free (its numpy/qiskit backends are lazy); the QUBO web
  path (`qubo_challenge` pysim + `tsp_render`) is standard-library + pygame only.
- The D-Wave / pyqubo / neal stacks are **not** vendored into the bundle.

## Build - one command

The browser bundle is a **generated artifact**, not source. `build_web.sh` makes an
ephemeral, gitignored staging dir (`web-build/`), flattens `code/*.py` to its root,
copies the asset folders (`graphics/ audio/ challenges/ saved_levels/`), **vendors
qcge from the installed package** (so the browser runs the exact same qcge as the
desktop), runs pygbag, and re-applies the theme.

```bash
# from QuantaVania/  (deps installed in .venv: pip install -r requirements-dev.txt)
bash build_web.sh
```

Result: `web-build/build/web/` - `index.html` + `*.apk` bundle. Check the Network
tab on first load: only `pygame_ce-*.whl` should fetch, never `numpy-*.whl`.

> `web-build/` is throwaway (gitignored) - never edit it by hand; change the source
> (`code/`, the asset folders, or qcge) and rebuild.

Playtest locally:

```bash
python -m http.server 8000 -d web-build/build/web   # open http://localhost:8000
```

## Package for itch.io

```bash
python make_itch_zip.py        # -> quantavania-itch.zip (index.html at the root)
```

Use this rather than PowerShell's `Compress-Archive`, which can nest the files so
itch reports *"Failed to find index.html at the root of the zip."*

Then on itch.io: project → **Kind: HTML**, upload the zip, tick **"This file will be
played in the browser"**, set the viewport to **1280×720**, enable fullscreen.

## Controls reminder (overworld)

- **← / →** move between level nodes, **Space** enter a level.
- **Q** open the TSP / QUBO challenge; **Esc** returns to the overworld.
- In a level, **WASD** drives the circuit cursor (arrows are free for the player).
