#!/usr/bin/env bash
# Apply the QuantaVania theme to pygbag's generated index.html.
# `pygbag --build` regenerates index.html each time, so build_web.sh calls this
# after every build. Usage: bash patch_index.sh <path/to/index.html>
set -euo pipefail
f="${1:-web-build/build/web/index.html}"

# allow a clean tab close (drop pygbag's "Leave site?" guard, which also freezes
# the loop and leaves audio looping while it is shown)
sed -i 's/can_close : 0/can_close : 1/' "$f"

# page / loader background -> QuantaVania sky (#27005d). Replace every hard-coded
# pygbag background colour, regardless of which one this template version uses.
BG='#27005d'
sed -i "s/#7f7f7f/$BG/g"            "$f"   # default grey page background
sed -i "s/background-color:powderblue;/background-color:$BG;/" "$f"
sed -i "s/background: green;/background: $BG;/"                "$f"

# loader strings
sed -i 's/Loading, please wait \.\.\./QuantaVania loading.../'          "$f"
sed -i 's/Ready to start ! Please click\/touch page/click to start/'    "$f"

# style overrides: white centred loader text; centre the two pre-load overlays
# (Downloading bar + loading infobox) without overlap; no canvas outline.
read -r -d '' CSS <<'EOF' || true
        html, body { background: #27005d !important; }
        #infobox, #status { color: #ffffff !important; text-align: center; font-family: monospace !important; background: transparent !important; }
        #transfer { position: fixed !important; left: 0 !important; right: 0 !important; top: 44% !important; transform: translateY(-50%) !important; text-align: center !important; }
        #status { margin: 0 !important; display: block !important; }
        #infobox { left: 50% !important; top: 56% !important; transform: translate(-50%, -50%) !important; }
        canvas, #canvas, .emscripten { outline: none !important; border: none !important; box-shadow: none !important; }
        canvas:focus, #canvas:focus, .emscripten:focus, *:focus, *:focus-visible { outline: none !important; box-shadow: none !important; }
    </style>
EOF
awk -v css="$CSS" '{ if ($0 ~ /<\/style>/ && !done) { print css; done=1 } else print }' "$f" > "$f.tmp" && mv "$f.tmp" "$f"

echo "themed $f"
