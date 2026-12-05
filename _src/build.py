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
GRADES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D"]
e = html.escape

data = json.loads((SRC / "projects.json").read_text(encoding="utf-8"))
groups = {g["id"]: g["label"] for g in data["groups"]}
projects = data["projects"]


def rank(p):
    g = p.get("grade")
    return GRADES.index(g) if g in GRADES else len(GRADES)


order = {p["slug"]: i for i, p in enumerate(projects)}
ranked = sorted(projects, key=lambda p: (rank(p), not p.get("featured"), order[p["slug"]]))
host = lambda u: u.split("//", 1)[1].rstrip("/")
has = lambda kind, p: (ROOT / "images" / kind / p["slug"]).parent.exists() and any(
    (ROOT / "images" / kind).glob(p["slug"] + "-*.jpg"))


def ini(p):
    return "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", p["title"])[:2]).upper()


def ph(p, cls):
    return f'<span class="{cls} ph" aria-hidden="true">{e(ini(p))}</span>'


def thumb(p):
    if has("thumb", p):
        return f'<img src="images/thumb/{p["slug"]}-240.jpg" width="240" height="150" alt="" loading="lazy" />'
    return f'<span class="thumb ph" aria-hidden="true">{e(ini(p))}<small>no image yet</small></span>'


def stamp(p):
    return f'<b class="stamp"><span class="sr-only">Grade </span>{e(p["grade"])}</b>' if p.get("grade") else ""


def concept(p):
    return p["line"].lower().startswith("concept") or any(t.lower().startswith("concept") for t in p.get("tags", []))


def tile(p, i):
    g = p.get("grade", "")
    lab = f'{p["title"]}, {groups[p["group"]]}' + (f", grade {g}" if g else ", not yet graded")
    return (f'\n          <li><button type="button" class="tile g-{p["group"]}" data-i="{i}" '
            f'aria-label="{e(lab)}. Open details.">{thumb(p)}{stamp(p)}{'<i class="cn">Concept</i>' if concept(p) else ''}</button></li>')


def card(p):
    tags = "".join(f"<li>{e(t)}</li>" for t in p.get("tags", []))
    img = (f'<img src="images/work/{p["slug"]}-600.jpg" srcset="images/work/{p["slug"]}-600.jpg 600w, '
           f'images/work/{p["slug"]}-1200.jpg 1200w" sizes="(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 33vw" '
           f'width="600" height="375" alt="" loading="lazy" />') if has("work", p) else ph(p, "shot")
    return f"""
          <li class="card g-{p['group']}" id="work-{p['slug']}">
            <a href="{e(p['url'])}" target="_blank" rel="noopener">
              {img}
              <span class="meta"><span class="row">{stamp(p)}<span class="title">{e(p['title'])}</span></span>
              <span class="line">{e(p['line'])}</span>
              <span class="host mono">{e(host(p['url']))}<span class="sr-only"> (opens in a new tab)</span></span></span>
            </a>
            <ul class="tags">{tags}</ul>
          </li>"""


wall = "".join(tile(p, i) for i, p in enumerate(ranked))
filters = "".join(
    f'<button type="button" class="chip" data-filter="{g["id"]}" aria-pressed="false">'
    f'<span class="sw g-{g["id"]}" aria-hidden="true"></span>{e(g["label"])} <b>{sum(p["group"] == g["id"] for p in projects)}</b></button>'
    for g in data["groups"])

sheets = ""
for g in data["groups"]:
    ps = [p for p in ranked if p["group"] == g["id"]]
    sheets += f"""
        <section class="sheet g-{g['id']}" id="sheet-{g['id']}" aria-labelledby="h-{g['id']}">
          <h2 id="h-{g['id']}"><span class="sw g-{g['id']}" aria-hidden="true"></span>{e(g['label'])} <span class="n">{len(ps)}</span></h2>
          <ul class="cards">{''.join(card(p) for p in ps)}
          </ul>
        </section>"""

graded = [p for p in projects if p.get("grade")]
rows = []
mx = 1
for gr in GRADES:
    ps = [p for p in graded if p["grade"] == gr]
    if ps:
        rows.append((gr, ps))
        mx = max(mx, len(ps))
ladder = '<ul class="bars">'
for gr, ps in rows:
    segs = "".join(
        f'<i class="g-{g["id"]}" style="flex:{n}">{n}</i>'
        for g in data["groups"] if (n := sum(p["group"] == g["id"] for p in ps)))
    desc = ", ".join(f'{n} {groups[gid].lower()}' for gid in groups if (n := sum(p["group"] == gid for p in ps)))
    ladder += (f'<li><span class="gl">{e(gr)}</span><span class="track" style="width:{len(ps) * 100 // mx}%" '
               f'role="img" aria-label="Grade {e(gr)}: {len(ps)} sites ({e(desc)})">{segs}</span>'
               f'<span class="gn mono">{len(ps)}</span></li>')
ladder += "</ul>"
ladder += '<ul class="key" aria-label="Type colours">' + "".join(
    f'<li><span class="sw g-{g["id"]}" aria-hidden="true"></span>{e(g["label"])} ({sum(p["group"] == g["id"] for p in graded)} graded)</li>'
    for g in data["groups"]) + "</ul>"

dataj = json.dumps([
    {"t": p["title"], "u": p["url"], "g": p["group"], "gl": groups[p["group"]], "gr": p.get("grade", ""),
     "l": p["line"], "tags": p.get("tags", []), "s": p["slug"], "img": has("work", p)}
    for p in ranked], ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

out = (SRC / "template.html").read_text(encoding="utf-8")
for k, v in {"count": len(projects), "origin": ORIGIN, "wall": wall, "filters": filters, "sheets": sheets,
             "ladder": ladder, "data": dataj, "concepts": sum(concept(p) for p in projects), "graded": len(graded), "ungraded": len(projects) - len(graded)}.items():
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
n = len(re.findall(r'class="tile ', out))
if n != len(projects) or len(re.findall(r'class="card ', out)) != len(projects):
    bad.append("tile/card count differs from data")
if f'<span class="num">{len(projects)}</span>' not in out:
    bad.append("hero count differs from data")
if sum(len(ps) for _, ps in rows) != len(graded):
    bad.append("ladder total differs from graded count")
if bad:
    print("BUILD CHECK FAILED:", "; ".join(bad))
    sys.exit(1)
print("checks passed")
