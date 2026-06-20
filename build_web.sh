#!/usr/bin/env bash
# Build the browser (pygbag/WebAssembly) bundle for QuantaVania.
#
# One command, reproducible: it generates an ephemeral, gitignored staging dir
# (web-build/) from the repo source, copying the code/ package tree (main.py +
# core/ entities/ scenes/ quantum/) to the staging root so pygbag's main.py sits
# next to its packages and the asset folders, and vendors qcge FROM THE INSTALLED
# PACKAGE so the browser runs the exact same qcge version as the desktop.
#
# Browser specifics:
#   - qcge backend="auto" -> pure-Python statevector sim (Qiskit can't run in Pyodide).
#   - The QUBO challenge auto-selects its pure-Python simulated annealer (pyqubo/
#     neal/dwave have no Pyodide wheels); it is NOT vendored.
#   - The bundle stays numpy-free (importing numpy inside pygbag breaks the SDL display).
#
# Usage:  bash build_web.sh
# Output: web-build/build/web/  -> upload its contents to itch.io
set -euo pipefail
cd "$(dirname "$0")"                       # repo root
export PYGAME_HIDE_SUPPORT_PROMPT=1

REPO="$(pwd)"
PY="${PYTHON:-$REPO/.venv/Scripts/python.exe}"   # venv python (has qcge + pygbag)
STAGING="web-build"

command -v "$PY" >/dev/null 2>&1 || { echo "python not found at $PY (set PYTHON=...)"; exit 1; }

echo ">> clean staging dir: $STAGING"
rm -rf "$STAGING"
mkdir -p "$STAGING/qcge"

echo ">> copy game source (code/ package tree -> staging root)"
cp -r code/. "$STAGING/"

echo ">> copy assets (graphics, audio, challenges, saved_levels)"
cp -r graphics audio challenges saved_levels "$STAGING/"
find "$STAGING" \( -name '*.mp4' -o -name '*.pyc' \) -delete 2>/dev/null || true
find "$STAGING" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

echo ">> vendor qcge from the installed package (matches desktop)"
# Do the copy in Python (shutil.copytree) so it works regardless of which bash
# (Git Bash / WSL) runs this script - cp chokes on the Windows-style site-packages
# path. importlib (not `import qcge`) avoids pygame's stdout banner.
QCGE_VER="$("$PY" -c 'from importlib.metadata import version; print(version("qcge"))' | tr -d '\r')"
"$PY" -c "import importlib.util as u, shutil, os; src=u.find_spec('qcge').submodule_search_locations[0]; shutil.copytree(src, os.path.join('$STAGING','qcge'), dirs_exist_ok=True)"
echo "   qcge $QCGE_VER vendored -> $STAGING/qcge"
find "$STAGING/qcge" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

echo ">> pygbag build"
( cd "$STAGING" && "$PY" -m pygbag --build main.py )

echo ">> apply QuantaVania theme to index.html"
bash patch_index.sh "$STAGING/build/web/index.html"

echo
echo "Done. Browser bundle (qcge $QCGE_VER): $STAGING/build/web/"
echo "Upload the *contents* of that folder to itch.io (index.html at the zip root)."
