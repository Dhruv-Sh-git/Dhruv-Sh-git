"""Rebuild the profile: the artwork in assets/ and the live parts of README.md.

    python .github/scripts/build.py                 # fetch live data (needs GITHUB_TOKEN)
    python .github/scripts/build.py --cache d.json  # reuse d.json if it exists, else fetch and save it
"""

import json
import sys
from pathlib import Path

import art
import fetch
import readme

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"


def load():
    if "--cache" in sys.argv:
        cache = Path(sys.argv[sys.argv.index("--cache") + 1])
        if cache.exists():
            return json.loads(cache.read_text(encoding="utf-8"))
        data = fetch.collect()
        cache.write_text(json.dumps(data), encoding="utf-8")
        return data
    return fetch.collect()


def main():
    data = load()
    ASSETS.mkdir(exist_ok=True)
    images = art.everything(data)
    for stale in ASSETS.glob("*.svg"):
        if stale.name not in images:
            stale.unlink()
    for name, svg in images.items():
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
        print(f"{name:24} {len(svg) / 1024:6.1f} KB")
    readme.update(ROOT / "README.md", data)


if __name__ == "__main__":
    main()
