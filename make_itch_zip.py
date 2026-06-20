"""Zip the pygbag web build for itch.io with index.html at the archive ROOT.

Use this instead of PowerShell's Compress-Archive, which can nest the files under
a folder so itch reports "Failed to find index.html at the root of the zip".

Usage:  python make_itch_zip.py [web-build/build/web] [quantavania-itch.zip]
"""

import os
import sys
import zipfile

src = sys.argv[1] if len(sys.argv) > 1 else os.path.join("web-build", "build", "web")
out = sys.argv[2] if len(sys.argv) > 2 else "quantavania-itch.zip"

if not os.path.isfile(os.path.join(src, "index.html")):
    raise SystemExit(f"no index.html in {src!r} - run build_web.sh first")

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _dirs, files in os.walk(src):
        for name in files:
            full = os.path.join(root, name)
            arc = os.path.relpath(full, src)  # index.html lands at the zip root
            z.write(full, arc)

print(f"wrote {out} from {src}")
