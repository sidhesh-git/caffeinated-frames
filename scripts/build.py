#!/usr/bin/env python3
"""Builds the portfolio site into _site/ from the photos/ folder.

Each folder inside photos/ is one series. Its title and description come
from series.json; a folder that isn't listed there still appears, titled
from its folder name. Photos are ordered by file name.

A folder may also hold _captions.json, mapping a file name to its
title/place/caption/date. Those values win over what's in the file.

A photo's title, place, caption and date are read from the file itself
(the Studio page writes them in). Photos added without the Studio get a
title from their file name and a date from the camera, if it recorded one.
"""
import html, json, os, re, shutil, sys
from datetime import datetime
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
E = html.escape
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
SHOW_FIRST = 12  # featured series show this many photos, then a "Show all" button
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def load(name, default):
    p = os.path.join(ROOT, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def title_from_name(stem):
    s = re.sub(r"^\d{4}-\d{2}-", "", stem)      # leading 2026-11-
    s = re.sub(r"^\d+[-_ ]+", "", s)              # leading 01-
    s = re.sub(r"[-_]+", " ", s).strip()
    return s[:1].upper() + s[1:] if s else "Untitled"


def read_meta(im, stem):
    meta = {}
    exif = im.getexif()
    desc = exif.get(0x010E)
    if desc:
        try:
            meta = json.loads(desc)
        except Exception:
            pass
    if not meta.get("date"):
        taken = exif.get_ifd(0x8769).get(0x9003) or exif.get(0x0132)
        if taken and re.match(r"\d{4}:\d{2}", str(taken)):
            meta["date"] = str(taken)[:7].replace(":", "-")
    if not meta.get("title"):
        meta["title"] = title_from_name(stem)
    return meta


def nice_date(d):
    m = re.match(r"(\d{4})-(\d{2})", d or "")
    return f"{MONTHS[int(m.group(2)) - 1]} {m.group(1)}" if m else ""


def main():
    site = load("site.json", {})
    known = {s["folder"]: s for s in load("series.json", [])}
    pdir = os.path.join(ROOT, "photos")
    folders = sorted(f for f in os.listdir(pdir) if os.path.isdir(os.path.join(pdir, f)))
    # series.json order first, then any new folders alphabetically
    order = [f for f in known if f in folders] + [f for f in folders if f not in known]

    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, "img"))
    series, n, years, by_path = [], 0, [], {}
    for folder in order:
        files = [f for f in os.listdir(os.path.join(pdir, folder)) if f.lower().endswith(IMG_EXT)]
        # hand-numbered picks (01-, 02-…) lead in number order; everything else follows, newest first
        picked = sorted(f for f in files if re.match(r"\d{1,3}-(?!\d{2}-)", f) and not re.match(r"\d{4}-\d{2}", f))
        files = picked + sorted((f for f in files if f not in picked), reverse=True)
        if not files:
            continue
        info = known.get(folder, {})
        side_p = os.path.join(pdir, folder, "_captions.json")
        side = json.load(open(side_p, encoding="utf-8")) if os.path.exists(side_p) else {}
        title = info.get("title") or title_from_name(folder)
        photos = []
        os.makedirs(os.path.join(OUT, "img", folder), exist_ok=True)
        for fn in files:
            src = os.path.join(pdir, folder, fn)
            stem = os.path.splitext(fn)[0]
            try:
                im = Image.open(src)
                meta = read_meta(im, stem)
                meta.update({k: v for k, v in side.get(fn, {}).items() if v})
                im = ImageOps.exif_transpose(im).convert("RGB")
            except Exception as e:
                print(f"Skipping {folder}/{fn}: {e}", file=sys.stderr)
                continue
            n += 1
            big, th = im.copy(), im.copy()
            big.thumbnail((2000, 2000))
            th.thumbnail((720, 720))
            # saved without EXIF, so camera location data never reaches the site
            big.save(os.path.join(OUT, "img", folder, stem + ".jpg"), quality=86, optimize=True, progressive=True)
            th.save(os.path.join(OUT, "img", folder, stem + "_t.jpg"), quality=80, optimize=True, progressive=True)
            if meta.get("date"):
                years.append(meta["date"][:4])
            p = dict(no=f"{n:02d}", src=f"img/{folder}/{stem}", w=th.width, h=th.height,
                     title=meta.get("title", ""), place=meta.get("place", ""),
                     caption=meta.get("caption", ""), date=nice_date(meta.get("date")))
            photos.append(p)
            by_path[f"{folder}/{fn}"] = p
        series.append(dict(id=re.sub(r"^\d+-", "", folder) or folder, title=title,
                           blurb=info.get("blurb", ""), photos=photos,
                           nav=info.get("nav", True), nav_label=info.get("nav_label") or title,
                           compact=info.get("compact", "-feed-" in f"-{folder}-")))

    total = n
    # contact-sheet strip: photos named in site.json, else the first of each series
    hero = [by_path[h] for h in site.get("hero", []) if h in by_path]
    if len(hero) < 3:
        hero = [s["photos"][0] for s in series][:6]
    keeper = by_path.get(site.get("keeper", ""), hero[0] if hero else None)

    def frame(p, i):
        mark = " marked" if p is keeper else ""
        return (f'<figure class="frame{mark}"><img src="{p["src"]}_t.jpg" alt="{E(p["title"])}" '
                f'width="{p["w"]}" height="{p["h"]}"><figcaption><span>▸ {i+1}</span><span>{i+1}A</span></figcaption></figure>')

    featured, archive = [], []
    for si, s in enumerate(series):
        k = len(s["photos"])
        cards = []
        for p in s["photos"]:
            meta = " · ".join(x for x in [p["place"], p["date"]] if x)
            attrs = (f'class="ph" type="button" data-big="{p["src"]}.jpg" data-no="{p["no"]}" '
                     f'data-t="{E(p["title"])}" data-m="{E(meta)}" data-q="{E(p["caption"])}" aria-label="Open {E(p["title"])}"')
            img = f'<img src="{p["src"]}_t.jpg" alt="{E(p["title"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy">'
            if s["compact"]:
                cards.append(f'<li><button {attrs}>{img}</button></li>')
            else:
                q = f'<q>{E(p["caption"])}</q>' if p["caption"] else ""
                tt = f'<span class="tt">{E(p["title"])}</span>' if p["title"] != "Untitled" else ""
                more = ' class="more"' if len(cards) >= SHOW_FIRST else ""
                cards.append(f'<li{more}><button {attrs}>{img}</button><div class="cap">{tt}'
                             f'<span class="mt">{E(meta)}</span>{q}</div></li>')
        if s["compact"]:
            archive.append(f'<section class="period" id="{E(s["id"])}"><header class="ph-head"><h3>{E(s["title"].split("·")[-1].strip())}</h3>'
                           f'<span class="count">{k} photo{"s" if k != 1 else ""}</span></header>'
                           f'<ul class="grid compact">{"".join(cards)}</ul></section>')
        else:
            blurb = f'<p>{E(s["blurb"])}</p>' if s["blurb"] else ""
            featured.append(f'<section class="series" id="{E(s["id"])}"><header class="sh">'
                            f'<span class="idx">{len(featured)+1:02d}</span><h2>{E(s["title"])}</h2>{blurb}'
                            f'<span class="count">{k} photo{"s" if k != 1 else ""}</span></header>'
                            f'<ul class="grid">{"".join(cards)}</ul>'
                            + (f'<button class="more-btn" type="button" aria-expanded="false" data-n="{k}">Show all {k} photos</button>' if k > SHOW_FIRST else "")
                            + '</section>')
    secs = featured + archive
    archive_total = sum(len(s["photos"]) for s in series if s["compact"])

    t = site.get("title", "Photographs")
    words = t.split()
    mark = E(t) if len(words) < 2 else E(" ".join(words[:-1])) + " <b>" + E(words[-1]) + "</b>"
    yrs = sorted(set(years))
    years_txt = (yrs[0] if len(yrs) == 1 else f"{yrs[0]}–{yrs[-1]}") if yrs else str(datetime.now().year)
    desc = f"{t}: photographs by {site.get('handle', '')}".strip()
    og = [f'<meta property="og:title" content="{E(t)}">', f'<meta property="og:description" content="{E(desc)}">',
          '<meta property="og:type" content="website">', '<meta name="twitter:card" content="summary_large_image">']
    url = site.get("site_url", "").rstrip("/")
    if url and keeper:
        og.append(f'<meta property="og:image" content="{E(url)}/{keeper["src"]}.jpg">')
        og.append(f'<meta property="og:url" content="{E(url)}/">')

    rep = {
        "{{TITLE}}": E(t), "{{DESC}}": E(desc), "{{OG}}": "\n".join(og), "{{MARK}}": mark,
        "{{YEARS}}": years_txt, "{{TOTAL}}": str(total), "{{ROLLS}}": str(len(series)),
        "{{KEEPER}}": E(site.get("keeper_label") or (keeper["title"] if keeper else "")),
        "{{YEAR}}": str(datetime.now().year), "{{HANDLE}}": E(site.get("handle", "")),
        "{{NAV}}": "".join(f'<a href="#{E(s["id"])}">{E(s["nav_label"])}</a>' for s in series if s["nav"] and not s["compact"])
                   + ('<a href="#archive">Archive</a>' if archive else "") + '<a href="#about">About</a>',
        "{{ARCHIVE_NAV}}": "".join(f'<a href="#{E(s["id"])}">{E(s["title"].split("·")[-1].strip())}</a>' for s in series if s["compact"]),
        "{{SERIES_COUNT}}": str(len(featured)), "{{FEATURED}}": "".join(featured), "{{ARCHIVE}}": "".join(archive),
        "{{ARCHIVE_TOTAL}}": str(archive_total), "{{FEATURED_TOTAL}}": str(total - archive_total),
        "{{STRIP}}": "".join(frame(p, i) for i, p in enumerate(hero[:6])),
        "{{SECTIONS}}": "".join(secs),
    }
    page = open(os.path.join(ROOT, "templates", "index.html"), encoding="utf-8").read()
    if not archive:  # no archive folders left: drop the archive block from the page
        page = re.sub(r"<!--ARCHIVE-->.*?<!--/ARCHIVE-->", "", page, flags=re.S)
    for k, v in rep.items():
        page = page.replace(k, v)
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page)

    repo = site.get("github_repo", "").strip()
    studio = open(os.path.join(ROOT, "templates", "studio.html"), encoding="utf-8").read()
    studio = (studio.replace("{{TITLE}}", E(t))
              .replace("{{SERIES_JSON}}", json.dumps([{"folder": f, "title": known.get(f, {}).get("title") or title_from_name(f)} for f in order]))
              .replace("{{REPO_JSON}}", json.dumps(repo))
              .replace("{{BRANCH_JSON}}", json.dumps(site.get("branch", "main"))))
    os.makedirs(os.path.join(OUT, "studio"))
    open(os.path.join(OUT, "studio", "index.html"), "w", encoding="utf-8").write(studio)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(f"Built {total} photos in {len(series)} series → _site/")


if __name__ == "__main__":
    main()
