"""Build site/index.html from _src/template.html and _src/projects.json, then check it.

To add a site: put a 1440x900 screenshot through the image step (see README),
add an entry to projects.json, then run:  python3 _src/build.py
The build fails when the Shadw/Vercel files disagree, an image is missing
without a placeholder, or a figure on the page differs from the data.
"""
import html
import json
import pathlib
import re
import sys

SRC = pathlib.Path(__file__).resolve().parent
REPO = SRC.parent
ROOT = REPO / "site"
REPO_NAME = "personalportfolio"
ORIGIN = f"https://{REPO_NAME}.shadw.app"
e = html.escape

data = json.loads((SRC / "projects.json").read_text(encoding="utf-8"))
groups = {g["id"]: g["label"] for g in data["groups"]}
projects = data["projects"]

# Order: chapters in the data's group order, A to Z by title inside each. Grades are not used.
gorder = {g["id"]: i for i, g in enumerate(data["groups"])}
ranked = sorted(projects, key=lambda p: (gorder[p["group"]], p["title"].casefold()))
idx = {p["slug"]: i for i, p in enumerate(ranked)}
host = lambda u: u.split("//", 1)[1].rstrip("/")
has = lambda kind, p: any((ROOT / "images" / kind).glob(p["slug"] + "-*.jpg"))
MOSAIC = 12


def ini(p):
    return "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", p["title"])[:2]).upper()


def thumb_btn(p):
    i = idx[p["slug"]]
    inner = (f'<img src="images/thumb/{p["slug"]}-240.jpg" width="240" height="150" alt="" />'
             if has("thumb", p) else f'<span class="ph" aria-hidden="true">{e(ini(p))}</span>')
    return (f'<li><button type="button" class="tile" data-i="{i}" aria-label="{e(p["title"])}. Look closer.">{inner}</button></li>')


cabinet = ""
for g in data["groups"]:
    ps = [p for p in ranked if p["group"] == g["id"]]
    shown = [p for p in ps if has("thumb", p)][:MOSAIC]
    cabinet += f"""
          <li class="pane g-{g['id']}">
            <a class="pane-head" href="#chapter-{g['id']}"><span class="n">{len(ps)}</span><span class="lbl">{e(g['label'])}</span><span class="blurb">{e(g['blurb'])}</span></a>
            <ul class="mosaic">{''.join(thumb_btn(p) for p in shown)}</ul>
          </li>"""


def card(p):
    tags = "".join(f"<li>{e(t)}</li>" for t in p.get("tags", []))
    img = (f'<img src="images/work/{p["slug"]}-600.jpg" srcset="images/work/{p["slug"]}-600.jpg 600w, '
           f'images/work/{p["slug"]}-1200.jpg 1200w" sizes="(max-width: 700px) 112px, (max-width: 1000px) 50vw, 25vw" '
           f'width="600" height="375" alt="" loading="lazy" />') if has("work", p) else f'<span class="shot ph" aria-hidden="true">{e(ini(p))}</span>'
    return f"""
          <li class="card" data-i="{idx[p['slug']]}">
            <a href="{e(p['url'])}" target="_blank" rel="noopener">
              {img}
              <span class="meta"><span class="title">{e(p['title'])}</span>
              <span class="line">{e(p['line'])}</span>
              <span class="host mono">{e(host(p['url']))}<span class="sr-only"> (opens in a new tab)</span></span></span>
            </a>
            <ul class="tags">{tags}</ul>
          </li>"""


filters = "".join(
    f'<button type="button" class="chip g-{g["id"]}" data-filter="{g["id"]}" aria-pressed="false">'
    f'<span class="sw" aria-hidden="true"></span>{e(g["label"])} <b>{sum(p["group"] == g["id"] for p in projects)}</b></button>'
    for g in data["groups"])

chapters = ""
for g in data["groups"]:
    ps = [p for p in ranked if p["group"] == g["id"]]
    chapters += f"""
        <section class="chapter g-{g['id']}" id="chapter-{g['id']}" data-g="{g['id']}" aria-labelledby="h-{g['id']}">
          <header><span class="n" aria-hidden="true">{len(ps)}</span><div><h3 id="h-{g['id']}">{e(g['label'])}</h3><p>{e(g['blurb'])}</p></div></header>
          <ul class="cards">{''.join(card(p) for p in ps)}
          </ul>
        </section>"""

dataj = json.dumps([
    {"t": p["title"], "u": p["url"], "g": p["group"], "gl": groups[p["group"]],
     "l": p["line"], "tags": p.get("tags", []), "s": p["slug"], "img": has("work", p)}
    for p in ranked], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

out = (SRC / "template.html").read_text(encoding="utf-8")
for k, v in {"count": len(projects), "origin": ORIGIN, "cabinet": cabinet, "filters": filters, "chapters": chapters, "data": dataj}.items():
    out = out.replace("{{" + k + "}}", str(v))
assert "{{" not in out, "unfilled placeholder"
(ROOT / "index.html").write_text(out, encoding="utf-8", newline="\n")
print("built index.html with", len(projects), "projects")

# ---- checks -----------------------------------------------------------------
bad = []
j = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))
rv, iv, fl = j("vercel.json"), j("site/vercel.json"), j("fluid.json")
if rv.get("framework") is not None or rv.get("outputDirectory") != "site" or rv.get("cleanUrls") is not True or rv.get("fluid") is not True:
    bad.append("root vercel.json fields")
if iv.get("outputDirectory") != ".":
    bad.append("site/vercel.json outputDirectory")
if fl.get("static_dir") != "site" or fl.get("routes") != [{"pattern": "/", "target": "static"}] or not fl.get("project"):
    bad.append("fluid.json fields")
if "site/index.html" not in (REPO / "index.html").read_text(encoding="utf-8"):
    bad.append("root index.html redirect")
ign = [l.strip() for l in (REPO / ".vercelignore").read_text().split() if l.strip()]
if not ign or any(not l.startswith("/") for l in ign):
    bad.append(".vercelignore entries must be root-anchored")
if not (ROOT / "images" / "og.jpg").exists():
    bad.append("site/images/og.jpg missing")
for p in projects:
    if not has("thumb", p) or not has("work", p):
        print("note: placeholder used for", p["slug"])
if len(re.findall(r'class="card"', out)) != len(projects):
    bad.append("card count differs from data")
pn = [int(x) for x in re.findall(r'<span class="n">(\d+)</span><span class="lbl">', out)]
if pn != [sum(p["group"] == g["id"] for p in projects) for g in data["groups"]] or sum(pn) != len(projects):
    bad.append("pane counts differ from data")
if f'<span class="num">{len(projects)}</span>' not in out:
    bad.append("hero count differs from data")
if bad:
    print("BUILD CHECK FAILED:", "; ".join(bad))
    sys.exit(1)
print("checks passed")
