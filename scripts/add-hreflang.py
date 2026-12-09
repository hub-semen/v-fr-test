#!/usr/bin/env python3
"""Insert hreflang links (vodds.fr <-> vodds.com <-> vodds.bet) into the <head> of mapped pages.

Source: "Vodds.fr _ Internal Linking Plan" -> sheet "hreflang",
plus "hreflang for vodds.com, vodds.fr, vodds.bet" (pt cluster member).
The same clusters are emitted on vodds.com by the vodds_main theme
(functions.php, vodds_fr_hreflang_map) and on vodds.bet by its own
scripts/add-hreflang.py - keep all maps in sync.

Idempotent: the block between the markers is replaced on every run.
Usage: python3 scripts/add-hreflang.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FR = "https://vodds.fr/"
COM = "https://vodds.com/"
BET = "https://vodds.bet/"

# fr slug -> (vodds.com path or None, vodds.bet path).
# None = the page has no vodds.com version: only fr + pt, no x-default.
# A None vodds.bet path leaves pt out (page not live on vodds.bet yet).
# Pages left out of the map get their block removed.
CLUSTERS = {
    "": ("", ""),
    "bookmakers/": ("bookmakers/", "casas-de-apostas/"),
    "comment-utiliser-vodds/": (None, "como-usar-vodds/"),
    "comparateur-de-cotes/": ("odds-scanner/", "comparador-de-odds/"),
    "paris-sportifs/": ("sports/", None),
    "paiements/": ("payment-policy/", "pagamentos/"),
    "promotions/": ("promotions/", "promocoes/"),
    "contact/": ("contact-us/", "contacto/"),
    "conditions-generales/": ("terms-and-conditions/", "termos-e-condicoes/"),
    "a-propos/": ("about-us/", "sobre-nos/"),
}

START, END = "<!-- hreflang:start -->", "<!-- hreflang:end -->"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END) + r"\n?", re.S)
CANONICAL_RE = re.compile(r'^<link rel="canonical"[^>]*>\n', re.M)


def build_block(fr_slug, paths):
    com_path, bet_path = paths
    if com_path is None:
        alts = [("fr", FR + fr_slug), ("pt", BET + bet_path)]
    else:
        alts = [
            ("fr", FR + fr_slug),
            ("en", COM + com_path),
            ("es", COM + "es/" + com_path),
            ("ru", COM + "ru/" + com_path),
            ("pt", BET + bet_path if bet_path is not None else None),
            ("x-default", COM + com_path),
        ]
        alts = [a for a in alts if a[1] is not None]
    lines = [f'<link rel="alternate" hreflang="{lang}" href="{url}">' for lang, url in alts]
    return "\n".join([START, *lines, END]) + "\n"


def files_for(fr_slug):
    if fr_slug == "":
        # accueil.html is kept in sync with the served homepage (index.html)
        return [ROOT / "index.html", ROOT / "accueil.html"]
    return [ROOT / fr_slug / "index.html"]


def main():
    mapped = {path for fr_slug in CLUSTERS for path in files_for(fr_slug)}
    for path in sorted({*ROOT.glob("*.html"), *ROOT.glob("*/index.html")} - mapped):
        html = path.read_text(encoding="utf-8")
        if START in html:
            path.write_text(BLOCK_RE.sub("", html), encoding="utf-8")
            print(f"{path.relative_to(ROOT)}: hreflang removed")

    for fr_slug, paths in CLUSTERS.items():
        block = build_block(fr_slug, paths)
        for path in files_for(fr_slug):
            html = BLOCK_RE.sub("", path.read_text(encoding="utf-8"))
            canonical = CANONICAL_RE.search(html)
            if not canonical:
                raise SystemExit(f"no canonical in {path}")
            html = html[: canonical.end()] + block + html[canonical.end():]
            path.write_text(html, encoding="utf-8")
            print(f"{path.relative_to(ROOT)}: {block.count('hreflang=')} hreflang")


if __name__ == "__main__":
    main()
