"""Checks that the atlas has the damage / death animations the scripts use.

Run: python tools/check_atlas.py
Exits with code 1 when an animation or any of its frames is missing.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from art_common import ROOT  # noqa: E402

ATLAS = os.path.join(ROOT, "assets", "main.atlas")
PREFIXES = ["player", "enemy_runner", "enemy_tank", "enemy_shooter",
            "ally_runner", "ally_tank", "ally_shooter"]
VARIANTS = ["knees_fall", "knock_back_fly", "side_fall", "crawl_collapse", "dead",
            "knees_fall_dead", "knock_back_fly_dead", "side_fall_dead", "crawl_collapse_dead"]


def top_level_blocks(text):
    """Splits the atlas into top-level `name { ... }` blocks (brace depth 0)."""
    blocks = []
    i = 0
    n = len(text)
    while i < n:
        m = re.compile(r"\b([a-z_]+)\s*\{").search(text, i)
        if not m:
            break
        name = m.group(1)
        depth = 1
        j = m.end()
        while j < n and depth > 0:
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
            j += 1
        blocks.append((name, text[m.start():j]))
        i = j
    return blocks


def parse(text):
    anims = {}
    for name, block in top_level_blocks(text):
        if name != "animations":
            continue
        aid = re.search(r'id:\s*"([^"]+)"', block)
        if not aid:
            continue
        images = re.findall(r'image:\s*"([^"]+)"', block)
        anims[aid.group(1)] = images
    return anims


def main():
    with open(ATLAS, "r", encoding="utf-8") as fh:
        anims = parse(fh.read())
    missing = []
    for prefix in PREFIXES:
        for variant in VARIANTS:
            name = "%s_%s" % (prefix, variant)
            if name not in anims:
                missing.append(name)
            elif not anims[name]:
                missing.append("%s (no frames)" % name)
            else:
                for img in anims[name]:
                    path = os.path.join(ROOT, img.lstrip("/").replace("/", os.sep))
                    if not os.path.exists(path):
                        missing.append("%s -> %s" % (name, img))
        for stage in (1, 2):
            for base in ("walk_w%d" % stage, "idle_w%d" % stage):
                name = "%s_%s" % (prefix, base)
                if name not in anims:
                    missing.append(name)
    if missing:
        print("MISSING atlas entries:")
        for m in missing:
            print("  ", m)
        return 1
    frames = sum(len(v) for v in anims.values())
    print("atlas OK: %d animations checked (%d frames)" % (len(anims), frames))
    return 0


if __name__ == "__main__":
    sys.exit(main())
