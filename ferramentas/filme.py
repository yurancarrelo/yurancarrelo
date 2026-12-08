"""Film strip of one animated SVG: the same file frozen at several instants.

    .venv/bin/python ferramentas/filme.py banner 0 0.6 1.2 1.8 2.4 3 4.5
    .venv/bin/python ferramentas/filme.py cartao-cofre 0 1 2 3 4 --largura 390 --en

Each row is one instant; the columns are the light and the dark file. The last
row is the file loaded with prefers-reduced-motion, which must equal the final
drawing. The instants are exact: every animation is paused and moved to that
time through the Web Animations API, so nothing depends on the machine's speed.

Needs requirements-dev.txt (Playwright driving the Chrome that is installed).
"""
import argparse
import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "capturas"

FREEZE = """t => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; } }"""
# An SVG opened as a document keeps its own size; an <img> scales it. Imitate the <img>.
FIT = """() => { const s = document.documentElement; s.removeAttribute('width'); s.removeAttribute('height'); }"""


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

    handler = functools.partial(Quiet, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def strip_html(base, name, times, width, ratio):
    height = round(width * ratio)
    cells = ""
    for t in times:
        for theme in ("light", "dark"):
            cells += (f'<figure><iframe data-t="{t}" src="{base}/assets/{name}-{theme}.svg" '
                      f'width="{width}" height="{height}"></iframe><figcaption>{name}-{theme} · t = {t} s</figcaption></figure>')
    return ("<!doctype html><meta charset=utf-8><style>body{margin:8px;background:#888;font:12px monospace}"
            "main{display:grid;grid-template-columns:repeat(2,max-content);gap:6px}figure{margin:0}"
            "iframe{border:0;display:block}figcaption{background:#fff;padding:1px 4px}</style><main>" + cells + "</main>")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name", help="file name in assets/ without -light.svg / -dark.svg")
    parser.add_argument("times", nargs="+", type=float)
    parser.add_argument("--largura", type=int, default=640)
    parser.add_argument("--en", action="store_true", help="also shoot the English file")
    args = parser.parse_args()
    SHOTS.mkdir(exist_ok=True)
    server, base = serve()
    names = [args.name] + ([f"{args.name}-en"] if args.en else [])
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        for name in names:
            first = (ROOT / "assets" / f"{name}-light.svg").read_text(encoding="utf-8")
            w, h = (float(v) for v in first.split('viewBox="0 0 ')[1].split('"')[0].split())
            for reduced in (False, True):
                times = [0.0, 1.0] if reduced else args.times
                tall = len(times) * (round(args.largura * h / w) + 26) + 40
                page = browser.new_page(reduced_motion="reduce" if reduced else "no-preference",
                                        viewport={"width": args.largura * 2 + 40, "height": tall})
                page.set_content(strip_html(base, name, times, args.largura, h / w), wait_until="load")
                page.wait_for_timeout(300)
                running = 0
                for frame in page.frames[1:]:
                    t = float(frame.frame_element().get_attribute("data-t"))
                    running += frame.evaluate("document.getAnimations().length")
                    frame.evaluate(FIT)
                    if not reduced:
                        frame.evaluate(FREEZE, t)
                    elif t:
                        page.wait_for_timeout(int(t * 1000))
                out = SHOTS / f"filme-{name}{'-reduzido' if reduced else ''}.png"
                page.screenshot(path=str(out), full_page=True)
                print(f"{out.relative_to(ROOT)}  ({running} animations found" + (", expected 0)" if reduced else ")"))
                page.close()
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
