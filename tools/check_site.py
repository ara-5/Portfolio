"""Site checks: local links and anchors, console errors, failed requests,
horizontal overflow and axe accessibility rules, on every page at desktop and mobile widths.

    python tools/check_site.py                 # needs axe-core (see tools/README.md)
    python tools/check_site.py --axe path/to/axe.min.js
    python tools/check_site.py --no-axe

Exits 1 if anything fails."""
import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _site import PREFIX, ROOT, pages, serve  # noqa: E402

VIEWPORTS = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 390, "height": 844}}
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"]
problems = []


def fail(msg):
    problems.append(msg)
    print("  FAIL", msg)


# ── static: every local reference resolves ──────────────────────────────
class Refs(HTMLParser):
    ATTRS = {"href", "src", "poster"}

    def __init__(self):
        super().__init__()
        self.refs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k == "id" and v:
                self.ids.add(v)
            if k in self.ATTRS and v and not (tag == "a" and k == "src"):
                self.refs.append((tag, v))


_parsed = {}


def parse(rel):
    if rel not in _parsed:
        p = Refs()
        p.feed((ROOT / rel).read_text(encoding="utf-8"))
        _parsed[rel] = p
    return _parsed[rel]


def check_static():
    print("== static references")
    site = "https://ara-5.github.io" + PREFIX + "/"
    for rel in pages():
        base = site + rel
        for tag, ref in parse(rel).refs:
            if ref.startswith(("mailto:", "data:", "javascript:", "tel:")):
                continue
            url = urlparse(urljoin(base, ref))
            if url.netloc and url.netloc != "ara-5.github.io":
                continue  # external: not checked here (flaky in CI)
            if not url.path.startswith(PREFIX + "/") and url.path != PREFIX:
                if url.netloc == "ara-5.github.io":
                    continue  # another GitHub Pages project of the same account
                fail(f"{rel}: {ref} points outside the site")
                continue
            target_rel = unquote(url.path[len(PREFIX) + 1:]) or "index.html"
            if target_rel.endswith("/"):
                target_rel += "index.html"
            if not (ROOT / target_rel).is_file():
                fail(f"{rel}: <{tag}> {ref} -> missing file {target_rel}")
                continue
            if url.fragment and target_rel.endswith(".html"):
                if url.fragment not in parse(target_rel).ids:
                    fail(f"{rel}: <{tag}> {ref} -> no id '{url.fragment}' in {target_rel}")
    # sitemap lists exactly the real pages
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    locs = {l.replace(site, "") or "index.html" for l in re.findall(r"<loc>(.*?)</loc>", sm)}
    expected = {p for p in pages() if p != "404.html"}
    if locs != expected:
        fail(f"sitemap.xml mismatch: missing {sorted(expected - locs)}, extra {sorted(locs - expected)}")
    print(f"  {len(pages())} pages, {sum(len(parse(p).refs) for p in pages())} references checked")


# ── browser: errors, overflow, axe ──────────────────────────────────────
def check_browser(base, axe_src):
    print("== browser")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for rel in pages():
            for name, vp in VIEWPORTS.items():
                pg = browser.new_page(viewport=vp, reduced_motion="reduce", is_mobile=name == "mobile", has_touch=name == "mobile")
                errs = []
                pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
                pg.on("console", lambda m: errs.append(f"console: {m.text}") if m.type == "error" else None)
                pg.on("requestfailed", lambda r: errs.append(f"request failed: {r.url}") if r.url.startswith(base.split(PREFIX)[0]) else None)

                def on_response(r):
                    if r.url.startswith(base.split(PREFIX)[0]) and r.status >= 400 and not (rel == "404.html" and r.url.endswith("404.html")):
                        errs.append(f"HTTP {r.status}: {r.url}")
                pg.on("response", on_response)
                pg.goto(base + rel, wait_until="networkidle")
                if rel == "index.html":
                    # lay out every section and open the full project list so axe sees all of it
                    pg.evaluate("document.documentElement.classList.add('cv-all')")
                    if pg.locator("#projects-toggle").is_visible():
                        pg.click("#projects-toggle")
                    pg.wait_for_timeout(300)
                info = pg.evaluate("""() => ({
                    overflow: document.documentElement.scrollWidth - window.innerWidth,
                    broken: [...document.images].filter(i => i.complete && i.loading !== 'lazy' && i.naturalWidth === 0).map(i => i.getAttribute('src')),
                })""")
                tag = f"{rel} [{name}]"
                if info["overflow"] > 1:
                    fail(f"{tag}: page is {info['overflow']}px wider than the viewport")
                for src in info["broken"]:
                    fail(f"{tag}: image did not load: {src}")
                for e in errs:
                    fail(f"{tag}: {e}")
                if axe_src:
                    pg.add_script_tag(content=axe_src)
                    res = pg.evaluate("tags => axe.run(document, {runOnly: tags})", AXE_TAGS)
                    for v in res["violations"]:
                        where = ", ".join(str(n["target"]) for n in v["nodes"][:3])
                        fail(f"{tag}: axe [{v['impact']}] {v['id']}: {v['help']} ({len(v['nodes'])}: {where})")
                print(f"  ok  {tag}" if not any(m.startswith(tag) for m in problems) else f"  ..  {tag}")
                pg.close()
        browser.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--axe", help="path to axe.min.js (default: tools/node_modules/axe-core/axe.min.js)")
    ap.add_argument("--no-axe", action="store_true")
    a = ap.parse_args()
    axe_src = None
    if not a.no_axe:
        path = Path(a.axe) if a.axe else ROOT / "tools/node_modules/axe-core/axe.min.js"
        if not path.is_file():
            sys.exit(f"axe-core not found at {path}. Run `npm install --prefix tools axe-core@4` or pass --no-axe.")
        axe_src = path.read_text(encoding="utf-8")
    check_static()
    with serve() as base:
        check_browser(base, axe_src)
    print(f"\n{len(problems)} problem(s)" if problems else "\nAll site checks passed.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
