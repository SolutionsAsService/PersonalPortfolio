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


def concept(p):
    return p["line"].lower().startswith("concept") or any(t.lower().startswith("concept") for t in p.get("tags", []))


def shot(p, big=False):
    if has("work", p):
        w = "(max-width: 700px) 100vw, 66vw" if big else "(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 33vw"
        return (f'<img src="images/work/{p["slug"]}-600.jpg" srcset="images/work/{p["slug"]}-600.jpg 600w, '
                f'images/work/{p["slug"]}-1200.jpg 1200w" sizes="{w}" width="600" height="375" alt="" loading="lazy" />')
    return f'<span class="ph" aria-hidden="true">{e(ini(p))}</span>'


def work(p, big=False):
    tags = "".join(f"<li>{e(t)}</li>" for t in p.get("tags", [])[:3])
    cn = '<i class="cn">Concept</i>' if concept(p) else ""
    return f"""
          <li class="work{' big' if big else ''} g-{p['group']}" data-g="{p['group']}">
            <a href="{e(p['url'])}" target="_blank" rel="noopener">
              <span class="frame">{shot(p, big)}{cn}</span>
              <span class="meta"><span class="kind">{e(groups[p['group']])}</span>
              <span class="title">{e(p['title'])}</span>
              <span class="line">{e(p['line'])}</span>
              <span class="host">{e(host(p['url']))}<span class="sr-only"> (opens in a new tab)</span><span aria-hidden="true"> ↗</span></span></span>
            </a>
            <ul class="tags">{tags}</ul>
          </li>"""


featured = [p for p in ranked if p.get("featured")]
rest = [p for p in ranked if not p.get("featured")]
featured_html = "".join(work(p, True) for p in featured)
all_html = "".join(work(p) for p in rest)
filters = '<button type="button" class="pill" data-filter="all" aria-pressed="true">All <b>%d</b></button>' % len(rest) + "".join(
    f'<button type="button" class="pill" data-filter="{g["id"]}" aria-pressed="false">{e(g["label"])} <b>{sum(p["group"] == g["id"] for p in rest)}</b></button>'
    for g in data["groups"])
types = ", ".join(f'{sum(p["group"] == g["id"] for p in projects)} {g["label"].lower()}' for g in data["groups"])
hero_imgs = "".join(
    f'<img src="images/work/{p["slug"]}-1200.jpg" width="1200" height="750" alt="" {"fetchpriority=high " if i == 0 else "loading=lazy "}/>'
    for i, p in enumerate(featured[:3]) if has("work", p))

out = (SRC / "template.html").read_text(encoding="utf-8")
for k, v in {"count": len(projects), "origin": ORIGIN, "featured": featured_html, "works": all_html, "filters": filters,
             "types": types, "hero_imgs": hero_imgs, "nrest": len(rest)}.items():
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
if len(re.findall(r'<li class="work', out)) != len(projects):
    bad.append("work count differs from data")
if re.search(r'\bgrades?\b|class="stamp', out, re.I):
    bad.append("grades must not appear on the page")
if f'<span class="num">{len(projects)}</span>' not in out:
    bad.append("hero count differs from data")
if bad:
    print("BUILD CHECK FAILED:", "; ".join(bad))
    sys.exit(1)
print("checks passed")
