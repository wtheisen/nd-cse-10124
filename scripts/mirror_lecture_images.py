#!/usr/bin/env python3
"""Mirror the rendered lecture slide images into the built site.

The slide PNGs are rendered by wtheisen/nd-cse-10124-lectures (lecture-images.yml, on the
course Mac) and published to that repository's GitHub Pages site. This script copies the
current manifest and every slide image (stable by-id/ and numbered slide-NNN.png) into
docs/Lecture_Images/ so notebooks can embed

    https://10124.williamtheisen.com/Lecture_Images/<Deck>/by-id/<slide-id>.png

Notability PDFs are not mirrored; they stay on the lectures Pages site.

Usage: python3 scripts/mirror_lecture_images.py [output_dir] [source_base_url]
"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/Lecture_Images")
SOURCE = (sys.argv[2] if len(sys.argv) > 2 else
          "https://wtheisen.github.io/nd-cse-10124-lectures/Lecture_Images").rstrip("/")


def fetch(url, attempts=4):
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read()
        except Exception as error:  # noqa: BLE001 - retried, then re-raised
            if attempt == attempts:
                raise RuntimeError(f"{url}: {error}") from error
            time.sleep(3 * attempt)


def main():
    manifest_bytes = fetch(f"{SOURCE}/manifest.json")
    manifest = json.loads(manifest_bytes)
    paths = sorted({path
                    for deck in manifest.get("decks", {}).values()
                    for slide in deck.get("slides", [])
                    for path in (slide.get("image"), slide.get("numbered_image"))
                    if path})
    if not paths:
        raise SystemExit("ERROR: lecture image manifest lists no slides")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_bytes(manifest_bytes)

    def copy(path):
        destination = OUT / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(fetch(f"{SOURCE}/{path}"))

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(copy, paths))

    print(f"Mirrored {len(paths)} slide images from {len(manifest['decks'])} decks "
          f"(manifest generated {manifest.get('generated_at')}) into {OUT}")


if __name__ == "__main__":
    main()
