# Copyright (c) 2026 Esad Kopru (https://github.com/efkopru/nearmap-building-footprints). Copies must keep this notice.
# SPDX-License-Identifier: MIT
"""Draw the diagram and charts used in DETAILS.md and the Lewisville results page.

Needs only Python 3.12 or later. From the repository root:

    python scripts/make_charts.py

The numbers come from the CSV files in results/lewisville. Each figure is written to
docs/images twice: NAME.svg for light pages and NAME-dark.svg for dark ones. The credit stands in a
strip of its own below each figure and in its metadata, so that a copy names its author.
"""

import argparse
import csv
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "lewisville"
CREDIT = "© 2026 Esad Kopru, CC BY 4.0, github.com/efkopru/nearmap-building-footprints"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

# Esri's Mask R-CNN is red, SAM 3 blue and "found by both" violet in every chart. The local raw
# run is the same Esri model, so it takes a second step of the Esri red, not a colour of its own.
# Colours drawn side by side pass the dataviz palette checks (colour-blind separation, normal-vision
# separation and contrast) on both surfaces.
THEMES = {
    "light": dict(surface="#fcfcfb", border="#e1e0d9", card="#f3f2ee", ink="#0b0b0b", ink2="#52514e",
                  muted="#898781", grid="#e1e0d9", esri="#e34948", esri_local="#ee9591", sam3="#2a78d6",
                  both="#4a3aa7", missed="#d6d5ce", on_color="#ffffff"),
    "dark": dict(surface="#1a1a19", border="#2c2c2a", card="#242422", ink="#ffffff", ink2="#c3c2b7",
                 muted="#898781", grid="#383835", esri="#e66767", esri_local="#a34a4a", sam3="#3987e5",
                 both="#9085e9", missed="#46463f", on_color="#0b0b0b"),
}

# Area classes of the historical inventory, as named in citywide_by_size.csv.
SIZES = ["100 m² and up", "50–100 m²", "20–50 m²", "under 20 m²"]
ESRI = "Esri Mask R-CNN"
ESRI_NOTE = "Esri Mask R-CNN: the city's run of Esri's Building Footprint Extraction – USA model."


class Svg:
    def __init__(self, width, height, theme):
        self.width, self.height, self.t, self.parts = width, height, theme, []

    def rect(self, x, y, w, h, fill, rx=0, stroke=None):
        line = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{line}/>')

    def bar(self, x, y, w, h, fill, r=4):
        """A horizontal bar with a rounded end, anchored square at the baseline."""
        if w <= r:
            self.rect(x, y, max(w, 0), h, fill)
            return
        self.parts.append(f'<path d="M{x:g} {y:g}h{w - r:g}a{r} {r} 0 0 1 {r} {r}v{h - 2 * r:g}'
                          f'a{r} {r} 0 0 1 -{r} {r}h-{w - r:g}z" fill="{fill}"/>')

    def column(self, x, y, w, h, fill, r=4):
        """A vertical bar with a rounded top, anchored square at the baseline."""
        if h <= r:
            self.rect(x, y, w, max(h, 0), fill)
            return
        self.parts.append(f'<path d="M{x:g} {y + h:g}v-{h - r:g}a{r} {r} 0 0 1 {r} -{r}h{w - 2 * r:g}'
                          f'a{r} {r} 0 0 1 {r} {r}v{h - r:g}z" fill="{fill}"/>')

    def line(self, x1, y1, x2, y2, stroke, width=1):
        self.parts.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{width}"/>')

    def path(self, d, stroke="none", width=2, fill="none"):
        self.parts.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" '
                          'stroke-linejoin="round" stroke-linecap="round"/>')

    def text(self, x, y, value, size=14, fill=None, weight=400, anchor="start"):
        self.parts.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" '
                          f'text-anchor="{anchor}" fill="{fill or self.t["ink"]}">{escape(value)}</text>')

    def header(self, title, subtitle):
        self.text(32, 44, title, 21, weight=700)
        self.text(32, 70, subtitle, 14, self.t["ink2"])

    def legend(self, y, items):
        x = 32
        for name, color in items:
            self.rect(x, y - 11, 14, 14, color, rx=3)
            self.text(x + 22, y + 1, name, 14, self.t["ink2"])
            x += 22 + 8.2 * len(name) + 28

    def save(self, path):
        self.text(32, self.height + 4, CREDIT, 12, self.t["ink2"])
        self.height += 22
        body = "\n".join(self.parts)
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" font-family="{FONT}">\n'
            f'<metadata>{CREDIT}. Reuse must credit Esad Kopru: '
            'https://github.com/efkopru/nearmap-building-footprints/blob/main/CREDITS.md</metadata>\n'
            f'<rect x="0.5" y="0.5" width="{self.width - 1}" height="{self.height - 1}" rx="12" '
            f'fill="{self.t["surface"]}" stroke="{self.t["border"]}"/>\n{body}\n</svg>\n',
            encoding="utf-8", newline="\n")


def read_csv(name, key):
    """Rows of a results CSV, by the value in their `key` column."""
    lines = (RESULTS / name).read_text(encoding="utf-8").splitlines()
    return {row[key]: row for row in csv.DictReader(lines)}


def grouped_bars(t, title, subtitle, rows, note):
    """rows: (label, sublabel, esri share, SAM 3 share), shares from 0 to 1."""
    x0, full, top, step = 300, 440, 128, 76
    bottom = top + step * len(rows) - 14
    height = bottom + 44 + 17 * len(note)
    svg = Svg(840, height, t)
    svg.header(title, subtitle)
    svg.legend(102, [(ESRI, t["esri"]), ("SAM 3", t["sam3"])])
    for share in (0, 0.5, 1):
        x = x0 + full * share
        svg.line(x, top - 8, x, bottom, t["grid"] if share else t["muted"])
        svg.text(x, bottom + 18, f"{share:.0%}", 12, t["muted"], anchor="middle")
    for i, (label, sublabel, esri, sam3) in enumerate(rows):
        y = top + step * i
        svg.text(32, y + 15, label, 15, weight=600)
        svg.text(32, y + 35, sublabel, 13, t["muted"])
        for j, (share, color) in enumerate([(esri, t["esri"]), (sam3, t["sam3"])]):
            bar_y = y + j * 22
            svg.bar(x0, bar_y, full * share, 18, color)
            svg.text(x0 + full * share + 8, bar_y + 14, f"{share:.0%}", 13, weight=600)
    for k, part in enumerate(note):
        svg.text(32, bottom + 50 + 17 * k, part, 12, t["muted"])
    return svg


def found_by_size(t):
    rows = read_csv("citywide_by_size.csv", "size")
    total = sum(int(r["outlines_2015"]) for r in rows.values())
    data = []
    for size in SIZES:
        r = rows[size]
        n = int(r["outlines_2015"])
        data.append((size.capitalize(), f"{n:,} buildings",
                     int(r["found_by_esri_city"]) / n, int(r["found_by_sam3"]) / n))
    return grouped_bars(
        t, "Both models find 9 in 10 large buildings, but few small ones",
        f"Recall by area: the share of {total:,} evaluated inventory outlines each model found",
        data, ["Primarily 2015 or earlier; 33 source features undated. Agreement, not reviewed 2026 accuracy.",
               ESRI_NOTE])


def test_area(t):
    rows = read_csv("test_area_scores.csv", "method")
    esri, sam3 = rows["Esri, city run"], rows["SAM 3"]
    n = int(esri["reference_20_m2_and_up"])

    def precision(r):
        return int(r["tp"]) / (int(r["tp"]) + int(r["fp"]))
    data = [("Recall", f"buildings found, of {n} inventory outlines", int(esri["tp"]) / n, int(sam3["tp"]) / n),
            ("Precision", "outlines that match the inventory", precision(esri), precision(sam3))]
    return grouped_bars(
        t, "Historical test-area inventory agreement",
        "Frozen settings against inventory outlines in the 700 m test square",
        data, ["Historical scores for at least 20 m²; see the scoring audit. Unmatched outlines need independent review.",
               ESRI_NOTE])


def outcomes(t):
    rows = read_csv("citywide_by_size.csv", "size")
    x0, full, top, step = 300, 500, 128, 52
    height = top + step * len(SIZES) + 57
    svg = Svg(840, height, t)
    svg.header("Both models find most large buildings; neither finds most small ones",
               "What happened to each evaluated inventory outline, by building area")
    keys = [("Found by both", "esri_city_and_sam3", t["both"]), (f"Only {ESRI}", "only_esri_city", t["esri"]),
            ("Only SAM 3", "only_sam3", t["sam3"]), ("Missed by both", "missed_by_esri_city_and_sam3", t["missed"])]
    svg.legend(102, [(name, color) for name, _, color in keys])
    for i, size in enumerate(SIZES):
        r, y = rows[size], top + step * i
        n = int(r["outlines_2015"])
        svg.text(32, y + 14, size.capitalize(), 15, weight=600)
        svg.text(32, y + 32, f"{n:,} buildings", 13, t["muted"])
        x = x0
        for _, key, color in keys:
            w = full * int(r[key]) / n
            if w >= 1:
                svg.rect(x, y, max(w - 2, 1), 30, color)
            if w >= 44:
                ink = t["ink"] if color == t["missed"] else t["on_color"]
                svg.text(x + 8, y + 20, f"{int(r[key]) / n:.0%}", 13, ink, weight=600)
            x += w
    svg.text(32, height - 35, "Whole city, May 2026 imagery. Missed inventory outlines do not establish demolition.",
             12, t["muted"])
    svg.text(32, height - 18, ESRI_NOTE, 12, t["muted"])
    return svg


def reviewed_test_accuracy(t):
    # Keep the cohorts separate: the 20 m² filter applies to both sets before matching.
    with (RESULTS / "reviewed_2026/test_area_scores.csv").open(encoding="utf-8", newline="") as stream:
        scores = {(r["cohort"], r["method_key"]): r for r in csv.DictReader(stream)}
    methods = [("esri_city", "Esri, city run", t["esri"]),
               ("esri_local", "Esri, local raw run", t["esri_local"]), ("sam3", "SAM 3", t["sam3"])]
    svg = Svg(840, 442, t)
    svg.header("Accuracy against independently reviewed 2026 labels",
               "Frozen settings in the held-out 700 m test square; IoU ≥0.5; review 15 October 2026")
    svg.legend(102, [(label, color) for _, label, color in methods])
    bottom, full, width, gap = 350, 185, 24, 3
    cluster = len(methods) * width + (len(methods) - 1) * gap
    # The primary cohort comes first.
    for panel, (cohort, label) in enumerate([("at_least_20m2", "At least 20 m²"), ("all_sizes", "All sizes")]):
        x0 = 58 + 398 * panel
        n = int(scores[cohort, "sam3"]["reference"])
        svg.text(x0, 141, f"{label}: {n:,} reviewed outlines", 15, weight=600)
        for value in (0, 0.5, 1):
            y = bottom - value * full
            svg.line(x0, y, x0 + 320, y, t["grid"] if value else t["muted"])
            svg.text(x0 - 8, y + 4, f"{value:.1f}", 11, t["muted"], anchor="end")
        for group, metric in enumerate(["precision", "recall", "f1"]):
            left = x0 + 16 + group * 107
            for index, (key, _, color) in enumerate(methods):
                value = float(scores[cohort, key][metric])
                x = left + index * (width + gap)
                y = bottom - value * full
                svg.column(x, y, width, value * full, color)
                svg.text(x + width / 2, y - 7, f"{value:.2f}", 11, weight=600, anchor="middle")
            svg.text(left + cluster / 2, bottom + 23, "F1" if metric == "f1" else metric.capitalize(), 13, anchor="middle")
    svg.text(32, 405, "Reference reviewed by hand against the May 2026 imagery, without seeing model output (reviewer's attestation).",
             12, t["muted"])
    svg.text(32, 423, "Left: both sets are filtered to 20 m² and up before matching. One test square, not a city-wide estimate.",
             12, t["muted"])
    return svg


def icon_image(svg, x, y, t):
    svg.rect(x, y, 48, 40, "none", rx=6, stroke=t["ink2"])
    for dx, dy, w, h in [(7, 7, 14, 11), (27, 6, 14, 9), (8, 24, 10, 9), (24, 21, 17, 13)]:
        svg.rect(x + dx, y + dy, w, h, t["muted"], rx=1)


def icon_tiles(svg, x, y, t):
    for row in range(2):
        for col in range(2):
            svg.parts.append(f'<rect x="{x + col * 20}" y="{y + row * 16}" width="28" height="24" rx="3" '
                             f'fill="{t["muted"]}" fill-opacity="0.35" stroke="{t["ink2"]}" stroke-width="1.5"/>')


def icon_outlines(svg, x, y, t):
    svg.path(f"M{x + 3} {y + 18}l14 -14l14 14v20h-28z", t["esri"], 2.5)
    svg.path(f"M{x + 20} {y + 22}h26v18h-26z", t["sam3"], 2.5)


def icon_score(svg, x, y, t):
    svg.line(x, y + 40, x + 48, y + 40, t["ink2"], 2)
    svg.rect(x + 6, y + 6, 14, 34, t["esri"])
    svg.rect(x + 26, y + 14, 14, 26, t["sam3"])


def how_it_works(t):
    steps = [(icon_image, "Aerial image", ["A GeoTIFF or VRT,", "never changed"]),
             (icon_tiles, "Cut into tiles", ["Overlap adds context", "at tile edges"]),
             (icon_outlines, "Extract outlines", ["SAM 3 and Esri's", "Mask R-CNN model"]),
             (icon_score, "Clean and score", ["Same rules and same", "map for each method"])]
    pad, gap, card_h = 20, 28, 160
    width = 880
    card_w = (width - 2 * pad - 3 * gap) / 4
    svg = Svg(width, card_h + 2 * pad, t)
    for i, (icon, title, lines) in enumerate(steps):
        x = pad + i * (card_w + gap)
        svg.rect(x, pad, card_w, card_h, t["card"], rx=10)
        icon(svg, x + 18, pad + 20, t)
        svg.text(x + 18, pad + 96, title, 16, weight=700)
        for k, line in enumerate(lines):
            svg.text(x + 18, pad + 120 + 19 * k, line, 13.5, t["ink2"])
        if i < 3:
            ax = x + card_w + 7
            ay = pad + card_h / 2
            svg.path(f"M{ax} {ay}h13m-5 -5l5 5l-5 5", t["muted"], 2)
    return svg


FIGURES = {"how-it-works": how_it_works, "found-by-size": found_by_size, "test-area": test_area,
           "outcomes-by-size": outcomes, "reviewed-test-accuracy": reviewed_test_accuracy}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--output-dir", type=Path, default=ROOT / "docs" / "images")
    args = p.parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, draw in FIGURES.items():
        for mode, theme in THEMES.items():
            draw(theme).save(args.output_dir / (f"{name}.svg" if mode == "light" else f"{name}-dark.svg"))
    print(f"Wrote {2 * len(FIGURES)} figures to {args.output_dir}")


if __name__ == "__main__":
    main()
