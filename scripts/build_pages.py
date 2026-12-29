#!/usr/bin/env python3
"""Make one share page for each GIF, plus sitemap.xml and robots.txt.

You do not have to run this by hand. The GitHub Action runs it after
build_gif_list.py. It reads gifs.json and writes:

  g/<name>/index.html   the page for one GIF
  previews/<name>.jpg   the picture that chats and social apps show for the link
  sitemap.xml, robots.txt

These files are not kept in git. Pillow makes the preview pictures. Without
Pillow, the GIF itself is the preview picture.
"""
import json, os, shutil, sys
from html import escape
from urllib.parse import quote

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD = (1200, 630)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{plain} GIF | SICCCMAYNE</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SICCCMAYNE">
<meta property="og:title" content="{name}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="{iw}">
<meta property="og:image:height" content="{ih}">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../favicon.ico" sizes="16x16 32x32 48x48">
<link rel="apple-touch-icon" href="../../apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bagel+Fat+One&family=Rubik:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../style.css">
</head>
<body>
<header class="one-top"><a href="../../"><img src="../../logo.svg" alt="SICCCMAYNE" width="5992" height="1043"></a></header>
<main class="one">
  <img src="../../{file}" alt="{alt}" width="{w}" height="{h}">
  <h1>{name}</h1>{caption}{tags}
  <div class="one-actions">
    <a class="main" href="../../">See all the GIFs</a>
    <button type="button" id="copy">Copy link</button>
    <a href="../../{file}" download>Download</a>
  </div>
  <nav class="one-nav" aria-label="More GIFs">
    <a href="../{prev}/">‹ Previous</a>
    <a href="../{next}/">Next ›</a>
  </nav>
  <p class="one-social">More siccc on Instagram: <a href="https://www.instagram.com/sicccmayne" target="_blank" rel="me noopener">@sicccmayne</a></p>
</main>
<script>
document.getElementById('copy').addEventListener('click', async e => {{
  try {{
    await navigator.clipboard.writeText(document.querySelector('link[rel=canonical]').href);
    e.target.textContent = 'Copied';
  }} catch {{ e.target.textContent = 'Copy failed'; }}
}});
</script>
</body>
</html>
"""


def base_url():
    with open(os.path.join(ROOT, "CNAME")) as f:
        return "https://" + f.read().strip() + "/"


def make_preview(src, dest):
    """Put a late frame (the action is under way) on a card in its own edge colour."""
    with Image.open(src) as im:
        im.seek(getattr(im, "n_frames", 1) * 2 // 3)
        frame = im.convert("RGB")
    edge = frame.crop((0, 0, max(2, frame.width // 50), frame.height // 2))
    card = Image.new("RGB", CARD, edge.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0)))
    scale = min(CARD[0] / frame.width, CARD[1] / frame.height)
    frame = frame.resize((round(frame.width * scale), round(frame.height * scale)),
                         Image.Resampling.LANCZOS)
    card.paste(frame, ((CARD[0] - frame.width) // 2, (CARD[1] - frame.height) // 2))
    card.save(dest, quality=85)


def main():
    with open(os.path.join(ROOT, "gifs.json"), encoding="utf-8") as f:
        items = json.load(f)
    base = base_url()
    for folder in ("g", "previews"):
        shutil.rmtree(os.path.join(ROOT, folder), ignore_errors=True)
        os.makedirs(os.path.join(ROOT, folder))

    urls = [(base, None)]
    for i, it in enumerate(items):
        slug = it["page"].split("/")[1]
        url = base + it["page"]
        gif_url = base + quote(it["file"])
        if Image:
            make_preview(os.path.join(ROOT, it["file"]),
                         os.path.join(ROOT, "previews", slug + ".jpg"))
            image, (iw, ih) = f"{base}previews/{slug}.jpg", CARD
        else:
            image, iw, ih = gif_url, it["w"], it["h"]
        name = it["title"][:1].upper() + it["title"][1:]
        plain = name.rstrip(".")
        caption, tags = it.get("caption", ""), it.get("tags", [])
        desc = f"{plain} GIF on SICCCMAYNE, a gallery of GIFs of characters throwing up."
        html = PAGE.format(
            name=escape(name), plain=escape(plain),
            caption=f'\n  <p class="cap">{escape(caption)}</p>' if caption else "",
            tags=f'\n  <p class="tags">{escape(" ".join("#" + t.replace(" ", "") for t in tags))}</p>' if tags else "", alt=escape(it["alt"]),
            desc=escape(f"{caption} {desc}".strip()),
            url=escape(url), image=escape(image), iw=iw, ih=ih,
            file=escape(quote(it["file"])), w=it["w"], h=it["h"],
            prev=items[i - 1]["page"].split("/")[1],
            next=items[(i + 1) % len(items)]["page"].split("/")[1])
        os.makedirs(os.path.join(ROOT, "g", slug))
        with open(os.path.join(ROOT, "g", slug, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)
        urls.append((url, gif_url))

    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
        for url, gif in urls:
            img = f"<image:image><image:loc>{escape(gif)}</image:loc></image:image>" if gif else ""
            f.write(f"<url><loc>{escape(url)}</loc>{img}</url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n")
    print(f"g/: {len(items)} pages")


if __name__ == "__main__":
    sys.exit(main())
