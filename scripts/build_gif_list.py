#!/usr/bin/env python3
"""Make gifs.json from all files in the gifs/ folder.

You do not have to run this by hand. The GitHub Action runs it each time
you push. To test on your computer: python3 scripts/build_gif_list.py
"""
import json, os, re, struct, subprocess, sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIF_DIR = os.path.join(ROOT, "gifs")
OUT = os.path.join(ROOT, "gifs.json")
TYPES = (".gif", ".webp")


def size_of(path):
    """Read width and height from the file header (GIF and WebP)."""
    with open(path, "rb") as f:
        head = f.read(30)
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", head[6:10])
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        kind = head[12:16]
        if kind == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            h = int.from_bytes(head[27:30], "little") + 1
            return w, h
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", head[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            b = head[21:25]
            w = 1 + (((b[1] & 0x3F) << 8) | b[0])
            h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            return w, h
    return 1, 1


DATE_IN_NAME = re.compile(r"(20\d\d)[-_.]?([01]\d)[-_.]?([0-3]\d)")


def load_dates():
    """Optional gifs/dates.json: {"file.gif": "2026-11-30"} sets a date by hand."""
    try:
        with open(os.path.join(GIF_DIR, "dates.json")) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def load_info():
    """gifs/info.json: {"file.gif": {"name": "...", "tags": [...], "caption": "..."}}.
    Each part is optional. The page address and the alt text still come from
    the file name, so a new name here does not break a shared link."""
    try:
        with open(os.path.join(GIF_DIR, "info.json"), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def added_date(path, dates):
    """Date order:
    1. gifs/dates.json, if the file is in it.
    2. A date in the file name, e.g. 2026-11-30-frog.gif or frog_20261130.gif.
    3. The date the file was first added to git.
    4. The file date.
    """
    name = os.path.basename(path)
    if name in dates:
        return str(dates[name])
    m = DATE_IN_NAME.search(name)
    if m:
        return f"{m[1]}-{m[2]}-{m[3]}"
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--follow", "--format=%cI", "--", path],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.split()
        if out:
            return out[-1]
    except (OSError, subprocess.CalledProcessError):
        pass
    ts = os.path.getmtime(path)
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds")


def title_of(name):
    base = os.path.splitext(name)[0]
    # "2026-12-17-03-pig-santa": the 03 is the order in that day, not the title.
    base = re.sub(r"^(20\d\d-[01]\d-[0-3]\d)-\d\d-", r"\1-", base)
    base = DATE_IN_NAME.sub(" ", base)
    base = base.replace("_", " ").replace("-", " ")
    return " ".join(base.split())


def slug_of(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "gif"


def alt_of(title):
    return title if "logo" in title.lower() else title + " throwing up"


def main():
    items = []
    dates, info = load_dates(), load_info()
    for name in sorted(os.listdir(GIF_DIR)):
        if name.startswith(".") or not name.lower().endswith(TYPES):
            continue
        path = os.path.join(GIF_DIR, name)
        w, h = size_of(path)
        items.append({"file": "gifs/" + name, "title": title_of(name),
                      "w": w, "h": h, "added": added_date(path, dates)})
    items.sort(key=lambda i: (i["added"], i["file"]), reverse=True)
    # Page addresses. The oldest GIF with a title gets the short address, so a
    # new GIF with the same title does not change a link that people shared.
    used = set()
    for it in reversed(items):
        file_title = it["title"]
        base = slug = slug_of(file_title)
        if slug in used:
            base = slug = f"{base}-{it['added'][:10]}"
        n = 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        it["page"] = f"g/{slug}/"
        it["alt"] = alt_of(file_title)
        extra = info.get(os.path.basename(it["file"]), {})
        it["title"] = extra.get("name") or file_title
        for key in ("caption", "tags"):
            if extra.get(key):
                it[key] = extra[key]
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"gifs.json: {len(items)} files")


if __name__ == "__main__":
    sys.exit(main())
