"""Build the demo plugin: Python -> WebAssembly component, then update the manifest.

    python build.py            # builds dist/demo_quick_toggle.wasm and updates ha-desktop-plugins.json

Needs componentize-py (pip install componentize-py). The WIT files in wit/ are a copy of the app's
plugin API (ha-desktop-poc/wit), so this repo builds on its own.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
MANIFEST = ROOT / "ha-desktop-plugins.json"
PLUGIN_ID = "demo-quick-toggle"


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    entry = next(p for p in manifest["plugins"] if p["id"] == PLUGIN_ID)
    out = DIST / entry["asset"]
    DIST.mkdir(exist_ok=True)
    exe = shutil.which("componentize-py") or str(Path(sys.executable).parent / "componentize-py")
    cmd = [exe, "-d", str(ROOT / "wit"), "-w", "plugin", "componentize", "app", "-p", str(ROOT / "src"), "-o", str(out)]
    t0 = time.time()
    subprocess.run(cmd, check=True, cwd=ROOT)
    data = out.read_bytes()
    entry["sha256"] = hashlib.sha256(data).hexdigest()
    entry["release_tag"] = f"v{entry['version']}"
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"built {out.name}: {len(data) / 1e6:.1f} MB in {time.time() - t0:.0f} s, sha256 {entry['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
