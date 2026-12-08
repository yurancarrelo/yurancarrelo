"""Local imitation of the profile page, to look at the README before it is merged.

    .venv/bin/python ferramentas/previsualizar.py            # README.md
    .venv/bin/python ferramentas/previsualizar.py --en       # README.en.md

The Markdown is converted by GitHub's own public endpoint (POST /markdown), so
the HTML is what GitHub would produce, sanitizer included. It is then placed in
a page with the width, type and colours of the profile column, and shot with
the SVG loaded the way GitHub loads them: as <img>.

Shots go to capturas/: desktop and phone widths, light and dark, with and
without prefers-reduced-motion, and the top of the page at several moments
after loading (real time, so these depend a little on the machine).

Needs network access (one request to api.github.com, no token) and
requirements-dev.txt.
"""
import argparse
import json
import urllib.request

from playwright.sync_api import sync_playwright

from filme import ROOT, SHOTS, serve

PAGE = """<!doctype html><html lang="{lang}"><meta charset="utf-8"><base href="/"><title>preview</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
:root{{--bg:#fff;--fg:#1f2328;--line:#d1d9e0;--link:#0969da;--code:#818b981f;--frame:#f6f8fa}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0d1117;--fg:#f0f6fc;--line:#3d444d;--link:#4493f8;--code:#656c7633;--frame:#010409}}}}
body{{margin:0;background:var(--frame);color:var(--fg);
font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}}
article{{box-sizing:border-box;max-width:896px;margin:24px auto;padding:24px;background:var(--bg);
border:1px solid var(--line);border-radius:6px;overflow-wrap:break-word}}
@media (max-width:767px){{article{{margin:0;padding:16px;border-width:1px 0;border-radius:0}}}}
article>*:first-child{{margin-top:0}}article>*:last-child{{margin-bottom:0}}
p,ul,table{{margin:0 0 16px}}h3{{margin:24px 0 16px;font-size:1.25em;line-height:1.25}}
a{{color:var(--link);text-decoration:none}}img{{max-width:100%;box-sizing:content-box}}
ul{{padding-left:2em}}li+li{{margin-top:.25em}}
code{{padding:.2em .4em;font:85% ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--code);border-radius:6px}}
table{{display:block;width:max-content;max-width:100%;overflow:auto;border-spacing:0;border-collapse:collapse}}
td,th{{padding:6px 13px;border:1px solid var(--line)}}sub{{font-size:75%}}
</style><article>{body}</article></html>
"""


def github_html(markdown):
    request = urllib.request.Request(
        "https://api.github.com/markdown",
        data=json.dumps({"text": markdown, "mode": "gfm"}).encode(),
        headers={"Accept": "application/vnd.github+json", "User-Agent": "azulejo-preview"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()
    source, lang = ("README.en.md", "en") if args.en else ("README.md", "pt")
    SHOTS.mkdir(exist_ok=True)
    page_file = SHOTS / f"pagina-{lang}.html"
    page_file.write_text(PAGE.format(lang=lang, body=github_html((ROOT / source).read_text(encoding="utf-8"))),
                         encoding="utf-8")
    server, base = serve()
    url = f"{base}/capturas/{page_file.name}"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        # DevTools emulation of prefers-reduced-motion does not reach SVG loaded as
        # <img> (measured: the page reports "reduce", the image keeps animating).
        # The system setting does, and this switch is how to fake the system setting.
        still = p.chromium.launch(channel="chrome", headless=True, args=["--force-prefers-reduced-motion"])

        def shoot(name, width, scheme, reduced=False, wait=6000, full=True, clip=None):
            page = (still if reduced else browser).new_page(viewport={"width": width, "height": 900}, color_scheme=scheme)
            failed = []
            page.on("requestfailed", lambda r: failed.append(r.url))
            page.on("response", lambda r: failed.append(f"{r.status} {r.url}") if r.status >= 400 else None)
            page.goto(url, wait_until="load")
            page.wait_for_timeout(wait)
            out = SHOTS / f"pagina-{lang}-{name}.png"
            page.screenshot(path=str(out), full_page=full, clip=clip)
            overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            print(out.relative_to(ROOT), "| horizontal overflow!" if overflow else "", f"| {len(failed)} requests failed: {failed[:2]}" if failed else "")
            page.close()

        for scheme in ("light", "dark"):
            shoot(f"desktop-{scheme}", 1280, scheme)
            shoot(f"telemovel-{scheme}", 375, scheme)
        shoot("desktop-light-reduzido", 1280, "light", reduced=True, wait=700)
        for ms in (150, 900, 1700, 2500, 4500):
            shoot(f"topo-{ms}ms", 1280, "light", wait=ms, full=False, clip={"x": 192, "y": 24, "width": 896, "height": 330})
        browser.close()
        still.close()
    server.shutdown()


if __name__ == "__main__":
    main()
