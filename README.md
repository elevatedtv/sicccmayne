# SICCCMAYNE

A static GIF gallery for GitHub Pages.

## How to add a GIF

1. Put the GIF file in the `gifs/` folder.
   - On github.com: open the `gifs` folder, click **Add file > Upload files**, drop the GIFs, click **Commit changes**.
2. Wait about 1 minute. The GitHub Action makes a new `gifs.json` and publishes the site.

That is all. You do not edit any code or list.

- The file name becomes the title, unless `gifs/info.json` gives a name. Example: `sad-frog-pukes.gif` shows as "sad frog pukes".
- "Newest" order (the default) uses this date:
  1. A date in the file name, if there is one. Examples: `2026-11-30-sad-frog.gif` or `sad-frog_20261130.gif`. The date is not shown in the title.
     To set the order in one day, add a number after the date: `2026-12-17-03-pig-santa.gif`. The number is not shown in the title.
  2. If not, the date that the file was first added to GitHub.
  3. To set a date by hand, add the file to `gifs/dates.json`, for example `{"sad-frog.gif": "2026-11-30"}`.
- Each GIF gets its own page. The address comes from the file name: `/g/sad-frog-pukes/`. If you rename the file, the address changes and old links stop.
- Use `.gif` or `.webp` files. Keep each file small (under about 5 MB) so the page loads fast.

## Names, tags and captions

`gifs/info.json` gives a GIF a name, tags and a caption. Each part is optional:

```
{"sad-frog-pukes.gif": {"name": "Sad frog", "tags": ["frog", "barf"], "caption": "Ribbit."}}
```

A new name here does not change the page address, so shared links continue to work.

## How to remove a GIF

Delete the file from `gifs/` and commit. The site updates by itself.

## Files

- `index.html`, `style.css`, `app.js`: the site.
- `logo.svg`, `logo-stacked.svg`: the name in bubble letters (one line, and two lines for phones).
- `favicon.ico`, `apple-touch-icon.png`: the browser tab icon and the phone home screen icon.
- `gifs/`: all GIFs.
- `CNAME`: the domain (www.sicccmayne.com).
- `gifs.json`: the GIF list. The Action makes it. You do not edit it.
- `share.jpg`: the preview picture for links to the home page.
- `scripts/build_gif_list.py`: makes `gifs.json`.
- `scripts/build_pages.py`: makes one page for each GIF (`g/`), the preview pictures, `sitemap.xml` and `robots.txt`. These are not kept in git.
- `.github/workflows/deploy.yml`: the GitHub Action that builds and publishes.

## Test on your computer (optional)

```
python3 scripts/build_gif_list.py
pip install pillow
python3 scripts/build_pages.py
python3 -m http.server 8000
```

Then open http://localhost:8000.
