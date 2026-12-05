# SolutionsAsService — portfolio

A one-page atlas of live projects: four chapters, a search box and a card per site; each card opens the real site. Static site, deployed on Vercel.

## Add or change a project

1. Screenshot the live site at 1440×900 and save two copies in `site/images/work/`: `<slug>-1200.jpg` (1200×750) and `<slug>-600.jpg` (600×375).
2. Add an entry to `_src/projects.json` (the `url` is `https://<repo name in lower case>.shadw.app`, where the project is deployed; use a GitHub URL only for something that is not a deployed site): `slug`, `title`, `url`, `group` (`business`, `maps`, `tools` or `guides`), a one-line `line` and optional `tags`. Also save `images/thumb/<slug>-240.jpg` (240×150).
3. Order is neutral: chapters follow the `groups` list in `_src/projects.json`, and sites run A to Z by title inside each chapter. Grades are not displayed and do not order anything (the `grade` field may stay in the data as a private note). The hero shows the first 12 sites with a thumbnail in each chapter, A to Z.
4. Rebuild:

```bash
python _src/build.py
```

The page text lives in `_src/template.html`. Styles are in `site/css/style.css`, and the filter script is in `site/js/site.js`. The build writes `site/index.html`.

## Deploy

Vercel, with no build step. The root `vercel.json` serves `site/`, and `site/vercel.json` covers a Root Directory set to `site`. The root `index.html` redirects to `site/` for plain static hosts. All links are relative.

## To do

- Add a contact email to the Contact section in `_src/template.html`. It currently links to the GitHub org.

Design decisions and the critique rounds are in `DESIGN-LOG.md`.
