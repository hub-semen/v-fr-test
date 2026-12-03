#!/usr/bin/env python3
"""Move SEO tags from <helmet> (inside <body>) into the real <head> of every page.

The dc runtime (support.js) copies <helmet> children into <head> only at runtime,
so crawlers reading the raw HTML saw title/robots/canonical/hreflang in <body>.
Tags placed directly in <head> are left alone by the runtime.

Moved: title, meta description/keywords/robots/twitter:*, meta og:*,
link canonical, hreflang links (with their markers). Everything else
(styles, scripts, resource metas) stays in <helmet>.

Idempotent: pages without SEO tags in <helmet> are skipped.
Usage: python3 scripts/seo-to-head.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SEO_LINE = re.compile(
    r'^\s*(<title>|<meta name="(description|keywords|robots|twitter:[^"]*)"'
    r'|<meta property="og:|<link rel="canonical"|<link rel="alternate" hreflang'
    r'|<!-- hreflang:)'
)
HELMET_RE = re.compile(r"(<helmet[^>]*>)(.*?)(</helmet>)", re.S)
ANCHOR_RE = re.compile(r'^<meta name="viewport"[^>]*>\n|^<meta charset="[^"]*">\n', re.M)


def main():
    pages = [ROOT / "index.html", ROOT / "accueil.html", *sorted(ROOT.glob("*/index.html"))]
    for path in pages:
        html = path.read_text(encoding="utf-8")
        helmet = HELMET_RE.search(html)
        if not helmet:
            continue
        lines = helmet.group(2).split("\n")
        seo = [l.strip() for l in lines if SEO_LINE.match(l)]
        if not seo:
            continue
        rest = "\n".join(l for l in lines if not SEO_LINE.match(l))
        html = html[: helmet.start(2)] + rest + html[helmet.end(2):]

        head_end = html.index("</head>")
        anchors = list(ANCHOR_RE.finditer(html, 0, head_end))
        if not anchors:
            raise SystemExit(f"no charset/viewport meta in <head> of {path}")
        at = max(anchors, key=lambda m: m.end()).end()
        html = html[:at] + "\n".join(seo) + "\n" + html[at:]
        path.write_text(html, encoding="utf-8")
        print(f"{path.relative_to(ROOT)}: {len(seo)} tags moved to <head>")


if __name__ == "__main__":
    main()
