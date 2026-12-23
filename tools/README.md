# tools

Scripts that build and check the site. None of this is served; GitHub Pages only uses the HTML, CSS, images and fonts.

| Script | What it does |
|---|---|
| `build_cases.py` | Generates every page in `case-studies/` and `sitemap.xml` from the content in this file. Edit the content here, never the generated HTML, then re-run it. |
| `check_site.py` | Checks every page: local links, images and `#anchors` resolve, the sitemap matches the pages, no console errors or failed requests, no horizontal scroll at 1440 px and 390 px, and no axe accessibility violations (WCAG 2.1 A/AA plus best practices). |
| `test_behaviour.py` | Tests the interactive parts of `index.html`: project filters and the show-all toggle, the "Try to break it" lab (benign messages allowed, attacks not, user text never rendered as HTML), the evidence counters and replay, nav and deep-link scroll positions, the About reveal, and the hero's screen-reader text. |
| `serve.py` | Serves the site at `http://127.0.0.1:8000/Portfolio/`, the same path GitHub Pages uses, so absolute links and the 404 page behave as they do live. |
| `lighthouse_gate.py` | Reads Lighthouse JSON reports and fails if accessibility, best practices or SEO drop below 90. Performance is printed, not gated, because throttled scores on shared runners vary too much. |

## Run locally

```bash
pip install playwright && python -m playwright install chromium
npm install --prefix tools --no-save axe-core@4

python tools/build_cases.py      # after editing case-study content
python tools/check_site.py
python tools/test_behaviour.py
python tools/serve.py 8000       # then open http://127.0.0.1:8000/Portfolio/
```

## In CI

`.github/workflows/site-checks.yml` runs all of the above on every push to `main` and `portfolio-refresh` and on pull requests. It also fails if the committed case-study pages differ from what `build_cases.py` generates, and it uploads the Lighthouse HTML reports as a build artifact.

## Where the facts come from

Every figure on a case-study page comes from that project's own README or docs on GitHub. Role and timeline come from the repository's contributor list and commit history (`REPO_FACTS` in `build_cases.py`); update them there if a repository changes.
