# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools"]
# ///
"""Prints every plate of the profile README into ../assets.

    uv run press/press.py

All lettering is outlined to <path>, so the SVGs need no fonts, scripts or
external requests, which GitHub's image proxy would block.
"""

import json
import math
import random
import urllib.request
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
CACHE = HERE / ".cache"
GF = "https://github.com/google/fonts/raw/main/ofl/"
FONTS = {
    "a": GF + "anton/Anton-Regular.ttf",
    "m": GF + "ibmplexmono/IBMPlexMono-Medium.ttf",
    "b": GF + "ibmplexmono/IBMPlexMono-Bold.ttf",
}

BLUE, INK, PAPER, RED = "#1f5cff", "#0a1316", "#e4f3f1", "#ff4b1f"
W = 840


class Font:
    def __init__(self, key):
        path = CACHE / f"{key}.ttf"
        if not path.exists():
            CACHE.mkdir(exist_ok=True)
            urllib.request.urlretrieve(FONTS[key], path)
        self.tt = TTFont(path)
        self.key, self.upm = key, self.tt["head"].unitsPerEm
        self.cmap, self.glyphs = self.tt.getBestCmap(), self.tt.getGlyphSet()
        self.cap = self.tt["OS/2"].sCapHeight / self.upm

    def adv(self, ch):
        return self.glyphs[self.cmap[ord(ch)]].width

    def width(self, s, size):
        return sum(map(self.adv, s)) * size / self.upm

    def path(self, ch):
        pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
        self.glyphs[self.cmap[ord(ch)]].draw(pen)
        return pen.getCommands()


F = {k: Font(k) for k in FONTS}


class Plate:
    def __init__(self, name, w, h, ground, label):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.defs, self.css = {}, ""
        self.body = [f'<path fill="{ground}" d="M0 0h{w}v{h}H0z"/>']
        self.rng = random.Random(name)

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, extra=""):
        self.add(f'<path fill="{fill}" d="M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}z"{extra}/>')

    def line(self, d, color, width=1, extra=""):
        self.add(f'<path fill="none" stroke="{color}" stroke-width="{width}" d="{d}"{extra}/>')

    def text(self, x, y, s, size, fill, font="m", anchor="start", extra=""):
        f = F[font]
        width = f.width(s, size)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        uses, cx = [], 0
        for ch in s:
            if ch != " ":
                gid = f"{font}{ord(ch):x}"
                self.defs[gid] = f.path(ch)
                uses.append(f'<use href="#{gid}" x="{cx}"/>')
            cx += f.adv(ch)
        k = size / f.upm
        self.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})"{extra}>{"".join(uses)}</g>')
        return width

    def fit(self, x, top, s, width, fill, off=None):
        """Set a line in Anton to an exact width; returns its cap height."""
        size = width / F["a"].width(s, 1)
        cap = size * F["a"].cap
        if off:
            self.text(x + off[0], top + cap + off[1], s, size, off[2], "a")
        self.text(x, top + cap, s, size, fill, "a")
        return cap

    def scuff(self, x, y, w, h, color, n, big=2.6):
        """Dry-ink wear: clustered flecks in the ground colour, printed over type."""
        r, d = self.rng, []
        for _ in range(max(1, n // 14)):
            cx, cy = x + r.random() * w, y + r.random() * h
            spread = r.uniform(5, 26)
            for _ in range(14):
                px, py = r.gauss(cx, spread * 1.5), r.gauss(cy, spread * 0.6)
                if x <= px <= x + w and y <= py <= y + h:
                    a, b = r.uniform(0.5, big), r.uniform(0.4, big * 0.6)
                    d.append(f"M{px:.1f} {py:.1f}l{a:.1f} {-b:.1f} {b:.1f} {a:.1f} {-a:.1f} {b / 2:.1f}z")
        self.add(f'<path fill="{color}" d="{"".join(d)}"/>')

    def registration(self, x, y, color=RED):
        self.line(f"M{x - 9} {y}h18M{x} {y - 9}v18M{x - 5} {y}a5 5 0 1 0 10 0a5 5 0 1 0-10 0", color)

    def save(self):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items())
        style = f"<style>{self.css}</style>" if self.css else ""
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
            f'height="{self.h}" role="img" aria-label="{escape(self.label)}">'
            f"{style}<defs>{defs}</defs>{''.join(self.body)}</svg>\n"
        )
        (OUT / f"{self.name}.svg").write_text(svg, encoding="utf-8")
        print(f"{self.name:12} {len(svg) / 1024:6.0f} KB")


# --- braille -----------------------------------------------------------------
# A cell is 2x4 dots with a wider gutter between cells, as a terminal sets U+28xx.

BAYER = [[0]]
for _ in range(3):
    BAYER = [[4 * v for v in r] + [4 * v + 2 for v in r] for r in BAYER] + [
        [4 * v + 3 for v in r] + [4 * v + 1 for v in r] for r in BAYER
    ]


def dot_xy(i, j):
    return i // 2 * 20 + i % 2 * 9, j // 4 * 40 + j % 4 * 9.5


def dither(cols, rows, shade):
    """shade(x, y) in cell units of 20x40 -> 0..1; returns the lit dots."""
    lit = set()
    for j in range(rows * 4):
        for i in range(cols * 2):
            if shade(*dot_xy(i, j)) > (BAYER[j % 8][i % 8] + 0.5) / 64:
                lit.add((j, i))
    return lit


def dots(lit):
    out, px, py = [], 0, 0
    for j, i in sorted(lit):
        x, y = dot_xy(i, j)
        out.append(f"m{x - px:g} {y - py:g}h0" if out else f"M{x:g} {y:g}h0")
        px, py = x, y
    return "".join(out)


def braille(p, x, y, k, color, inner, r=7.4):
    p.add(
        f'<g transform="translate({x} {y}) scale({k})" fill="none" stroke="{color}" '
        f'stroke-width="{r}" stroke-linecap="round">{inner}</g>'
    )


# --- plates ------------------------------------------------------------------


def hero():
    H = 580
    p = Plate("hero", W, H, BLUE, "Rafael Marins Florenzano. AI systems, post-training and inference.")
    # Scanlines, broken up like a tired xerox drum.
    r, d = p.rng, []
    for y in range(52, H - 50, 8):
        x = 300 + r.randint(0, 160)
        while x < W:
            run = r.randint(40, 260)
            d.append(f"M{x} {y}H{min(W, x + run)}")
            x += run + r.choice([2, 3, 5, 14])
    p.line("".join(d), INK, 1.6)

    # The fan: nine blades, so eight 5-degree frames loop seamlessly.
    blades, frames, R = 9, 8, 640
    cols, rows, c = 66, 33, 650

    def shade(frame):
        def f(x, y):
            dx, dy = (x - c) / R, (y - c) / R
            q, th = math.hypot(dx, dy), math.atan2(dy, dx)
            light = 0.5 + 0.5 * math.cos(th + 2.3)
            if q > 1:
                return 0
            if q > 0.955:
                return 0.45 + 0.6 * light
            if q > 0.925:
                return 0
            if q < 0.27:
                if q > 0.245:
                    return 1
                return 0.12 + 0.75 * max(0, 1 - math.hypot(dx + 0.09, dy + 0.1) / 0.25)
            if q < 0.295:
                return 0
            u = ((th + 1.25 * q**1.4) / math.tau * blades - frame / frames) % 1
            if u > 0.86:
                return 0
            if u < 0.07:
                return 1
            return (1 - u / 0.86) ** 1.25 * (0.42 + 0.75 * light)

        return f

    k, fx, fy = 0.4, 326, 38
    p.add(f'<circle cx="{fx + c * k}" cy="{fy + c * k}" r="{R * k + 5}" fill="{BLUE}"/>')
    sets = [dither(cols, rows, shade(i)) for i in range(frames)]
    still = set.intersection(*sets)
    inner = f'<path d="{dots(still)}"/>' + "".join(
        f'<path class="f" style="animation-delay:{(i - frames) * 0.15:.2f}s" '
        f'{"" if i == 0 else "visibility=\"hidden\" "}d="{dots(s - still)}"/>'
        for i, s in enumerate(sets)
    )
    braille(p, fx, fy, k, PAPER, inner)
    p.css = (
        "@media (prefers-reduced-motion:no-preference){"
        ".f{animation:f 1.2s step-end infinite}.c{animation:c 1.1s step-end infinite}}"
        "@keyframes f{0%{visibility:visible}12.5%{visibility:hidden}}"
        "@keyframes c{50%{visibility:hidden}}"
    )

    y = 60
    for s in ("RAFAEL", "MARINS", "FLORENZANO"):
        cap = p.fit(36, y, s, 436, INK, (4, 3, RED))
        y += cap + 13
    p.scuff(36, 60, 436, y - 74, BLUE, 1000)

    p.rect(0, H - 88, W, 54, BLUE)
    p.text(36, H - 65, "Turning raw data into systems people trust enough to use daily,", 16, PAPER, "b")
    p.text(36, H - 45, "backed by preregistered evaluation.", 16, PAPER, "b")

    p.rect(0, 0, W, 34, INK)
    n = p.text(18, 22, "rafael@fortaleza:~$ ", 14.5, RED, "b")
    n += p.text(18 + n, 22, "./run --from raw-data --to silicon", 14.5, PAPER)
    p.rect(18 + n + 6, 9, 9, 17, PAPER, ' class="c"')
    p.rect(0, H - 34, W, 34, INK)
    p.text(18, H - 12, "AI systems / post-training / inference", 14.5, PAPER, "b")
    p.text(W - 18, H - 12, "BR + IT (EU citizen)  Comp. Eng. '26", 14.5, PAPER, "m", "end")
    p.registration(W - 24, 58)
    p.registration(W - 24, H - 104)
    p.save()


def production():
    H = 470
    p = Plate("production", W, H, PAPER, "Production architecture in four stages.")
    p.line(f"M14 14H{W - 14}V{H - 14}H14z", INK, 5)
    cap = p.fit(36, 40, "SHIPPED TO PRODUCTION", 470, INK, (3, 2, BLUE))
    p.text(W - 36, 58, "AWS / GCP", 15, INK, "b", "end")
    p.text(W - 36, 79, "self-hosted and managed", 15, INK, "m", "end")
    p.scuff(36, 40, 470, cap, PAPER, 260, 2)
    stages = [
        ("INGEST + GOVERN", "Incremental connectors → S3, write-time PII anonymization",
         "Step Functions, Airflow, dbt, RLS, Lake Formation policy"),
        ("SEMANTIC + RAG", "MetricFlow registry, deterministic SQL (no LLM SQL)",
         "Hybrid RAG on ~750K Qdrant: BGE-M3 + BM25, Neo4j, pgvector"),
        ("INFERENCE + AGENTS", "Distillation, QLoRA, vLLM, local GPU llama.cpp and OCR",
         "LangGraph, Pydantic AI, FastAPI, async Postgres, Redis"),
        ("VERIFY + AUDIT", "Pre-delivery number checks, small-group suppression",
         "Immutable per-token ledger, CDK gates, chat = BI parity"),
    ]
    y, rh = 40 + cap + 24, 70
    top = y
    for i, (name, a, b) in enumerate(stages):
        p.rect(36, y, 226, rh - 8, INK)
        p.text(50, y + 41, name, 25, PAPER, "a")
        if i < 3:
            p.add(f'<path fill="{RED}" d="M139 {y + rh - 9}h20l-10 11z"/>')
        p.line(f"M262 {y + rh - 8.5}H{W - 36}", INK, 1.5)
        p.text(282, y + 25, a, 14.6, INK, "b")
        p.text(282, y + 47, b, 14.6, INK)
        y += rh
    p.scuff(36, top, 226, y - top, PAPER, 420, 1.8)
    p.text(36, y + 22, "Also: Teams, QuickSight, Athena, Bedrock, ClickHouse, Entra ID, least privilege,", 14.6, INK)
    p.text(36, y + 42, "build-vs-buy and fallback design.", 14.6, INK)
    p.save()


def thesis():
    H = 586
    p = Plate("thesis", W, H, INK, "semantic-compression-tcc: a compact BPMN language with 81% fewer tokens than XML.")
    xml = (HERE / "data/order.xml").read_text()
    dsl = (HERE / "data/order.bpmndsl").read_text()
    # The XML, whole, as a wall of type.
    flat = " ".join(xml.split())
    size, per = 12.4, 53
    lines = [flat[i : i + per] for i in range(0, len(flat), per)]
    for i, s in enumerate(lines):
        p.text(24, 66 + i * 12.6, s, size, BLUE, "b")
    bottom = 66 + len(lines) * 12.6
    p.scuff(24, 50, 396, bottom - 50, INK, 1100, 2.2)
    p.rect(0, 0, W, 34, BLUE)
    p.text(18, 22, "semantic-compression-tcc", 14.5, PAPER, "b")
    p.text(W - 18, 22, "B.Eng. thesis + paper → open repo", 14.5, PAPER, "m", "end")
    # The same process in the DSL.
    p.rect(438, 56, 378, 192, PAPER)
    for i, s in enumerate(dsl.rstrip().splitlines()):
        lead = len(s) - len(s.lstrip())
        lead = min(lead, 6) if lead > 4 else lead
        p.text(452 + lead * 7.2, 82 + i * 14.2, s.strip(), 12, INK, "b")
    p.text(438, 274, f"One process, {len(dsl)} characters of DSL.", 14.5, PAPER)
    p.text(438, 294, f"On the left, the same in XML: {len(xml):,}.", 14.5, PAPER)

    cap = p.fit(438, 326, "−81%", 262, PAPER, (5, 3, RED))
    p.scuff(438, 326, 262, cap, INK, 260)
    p.text(714, 326 + 16, "output", 15, PAPER, "b")
    p.text(714, 326 + 35, "tokens", 15, PAPER, "b")
    p.text(714, 326 + 54, "vs XML", 15, PAPER, "b")
    y = 500
    p.line(f"M24 {y}H{W - 24}", PAPER, 2)
    for x, big, a, b in (
        (24, "9.4×", "lower cost per valid", "output than frontier XML"),
        (296, "87.0%", "valid from a 7B; XML", "gets 97.8%: a tradeoff"),
        (604, "$0.47", "QLoRA run,", "61 min on an A40"),
    ):
        n = p.text(x, y + 56, big, 38, PAPER, "a")
        p.text(x + n + 10, y + 36, a, 12.6, PAPER)
        p.text(x + n + 10, y + 54, b, 12.6, PAPER)
    p.save()


CW, CH = 412, 428


def jump():
    p = Plate("jump-forward", CW, CH, BLUE, "grammar-jump-forward: 1.358x end-to-end on Qwen3-8B with no draft model.")
    p.rect(0, 0, CW, 34, INK)
    p.text(14, 22, "grammar-jump-forward", 14.5, PAPER, "b")
    p.text(CW - 14, 22, "→", 14.5, RED, "b", "end")
    cap = p.fit(22, 56, "1.358×", 368, INK, (4, 3, PAPER))
    p.scuff(22, 56, 368, cap, BLUE, 330)
    y = 56 + cap + 28
    p.text(22, y, "end-to-end on Qwen3-8B (4B: 1.122×)", 15, PAPER, "b")
    p.text(22, y + 20, "decode alone: 1.658×", 15, PAPER, "b")
    # Trace simple_31, compact grammar: forced tokens are marked, sampled ones are not.
    trace = [
        ('{"name":"calculate_final_velocity","arguments":{"initial_velocity', 1), ('":0,"', 0),
        ("acceleration", 1), ('":9.8,"', 0), ("time", 1), ('":5}}', 0),
    ]
    size, cw, per, lh = 14.4, 14.4 * 0.6, 42, 24
    y += 40
    chars = [(ch, f) for s, f in trace for ch in s]
    for i in range(0, len(chars), per):
        row, yy = chars[i : i + per], y + i // per * lh
        for j, (_, f) in enumerate(row):
            if f:
                p.rect(22 + j * cw, yy, cw + 0.4, lh - 4, PAPER)
        for forced, color in ((1, INK), (0, PAPER)):
            p.text(22, yy + 15, "".join(ch if f == forced else " " for ch, f in row), size, color, "b")
    y += 3 * lh + 22
    for i, s in enumerate((
        "Marked: 15 of 25 tokens the grammar",
        "forces, batched instead of stepped.",
        "C++ in llama.cpp, no draft model,",
        "0 extra VRAM, 800 requests.",
    )):
        p.text(22, y + i * 19, s, 14.5, PAPER)
    p.save()


def quant():
    p = Plate("quantization", CW, CH, PAPER, "quantization-ptbr: binary quantization drops nDCG@10 from 0.4655 to 0.0773.")
    p.rect(0, 0, CW, 34, INK)
    p.text(14, 22, "quantization-ptbr", 14.5, PAPER, "b")
    p.text(CW - 14, 22, "→", 14.5, RED, "b", "end")
    data = json.loads((HERE / "data/sign_geometry.json").read_text())
    n, cell, x0, y0 = 32, 11.5, 22, 56
    dead, live = [], []
    for i, f in enumerate(data["positive_fraction"]):
        x, y = x0 + i % n * cell, y0 + i // n * cell * 0.72
        if max(f, 1 - f) >= data["degeneracy_threshold"]:
            dead.append(f"M{x:g} {y:.1f}h10v6.8h-10z")
        else:
            live.append(f"M{x + 3:g} {y + 3.4:.1f}h4")
    p.add(f'<path fill="{INK}" d="{"".join(dead)}"/>')
    p.line("".join(live), BLUE, 2.6)
    y = y0 + 24 * cell * 0.72 + 24
    p.text(22, y, f"Black: {len(dead)} of 768 dimensions with", 14.5, INK)
    p.text(22, y + 19, "one sign ≥95% of the time. Dead bits.", 14.5, INK)
    y += 42
    a = p.text(22, y + 47, "0.4655", 52, INK, "a")
    b = F["a"].width("0.0773", 52)
    p.text(CW - 22 - b, y + 47, "0.0773", 52, BLUE, "a")
    p.line(f"M{22 + a + 14} {y + 26}H{CW - 22 - b - 22}", RED, 4)
    p.add(f'<path fill="{RED}" d="M{CW - 22 - b - 26:.1f} {y + 17}l14 9-14 9z"/>')
    p.scuff(22, y, 368, 48, PAPER, 160, 1.8)
    p.text(22, y + 70, "float32", 14.5, INK, "b")
    p.text(CW - 22, y + 70, "binary, nDCG@10", 14.5, INK, "b", "end")
    p.text(22, y + 94, "1M Portuguese passages in Qdrant", 14.5, INK)
    p.save()


def roadmap():
    H = 470
    p = Plate("roadmap", W, H, INK, "2027 focus: moving down the inference stack.")
    cols, rows, k = 105, 59, 0.4

    # Four strata, denser with depth, with a wavering bedding plane.
    def shade(x, y):
        x, y = x * k, y * k
        wob = 9 * math.sin(x / 61) + 5 * math.sin(x / 23 + 1)
        depth = (y - 104 + wob) / 88
        if depth < 0:
            return 0
        s = min(3, int(depth))
        edge = 1 if depth % 1 < 0.07 and depth < 3.5 else 0
        right = max(0, (x - 430) / 410)
        return max(edge * right * 6, (0.07 + 0.29 * s) * right**0.8)

    braille(p, 1, 2, k, BLUE, f'<path d="{dots(dither(cols, rows, shade))}"/>')
    cap = p.fit(36, 32, "2027: DOWN THE STACK", 520, PAPER, (4, 3, RED))
    p.scuff(36, 32, 520, cap, INK, 260, 2)
    y = 128
    for name, when, a, b in (
        ("SHIP RESEARCH", "active", "Thesis → peer-reviewed paper, jump-forward", "write-up, reproducible artifacts and evals"),
        ("CUDA KERNELS", "starting", "Bandwidth probe, reduction, online softmax,", "fused RMSNorm, profiled in Nsight"),
        ("GGUF + LLAMA.CPP", "mid '27", "C++ mmap GGUF reader, Q8_0 (dp4a) and Q4_0", "GEMV, upstream PRs"),
        ("SERVING + QUANT", "late '27", "Fine-tune → quantize → eval, mismatched", "dual-GPU splits, TTFT / TPOT / quality curves"),
    ):
        p.text(36, y + 26, name, 29, PAPER, "a")
        on = when == "active"
        tw = F["b"].width(when, 14.5)
        if on:
            p.rect(36, y + 36, tw + 14, 21, RED)
        p.text(43 if on else 36, y + 51, when, 14.5, INK if on else PAPER, "b")
        for i, s in enumerate((a, b)):
            p.rect(256, y + 4 + i * 23, F["b"].width(s, 14.6) + 16, 23, INK)
            p.text(264, y + 20 + i * 23, s, 14.6, PAPER, "b")
        y += 85
    p.save()


def stamp(name, s, ground, ink):
    w = round(F["a"].width(s, 24)) + 44
    p = Plate(name, w, 48, ground, s.title())
    p.line(f"M5 5H{w - 5}V43H5z", ink, 2.5)
    p.text(22, 34, s, 24, ink, "a")
    p.scuff(4, 4, w - 8, 40, ground, 60, 1.6)
    p.save()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero(), production(), thesis(), jump(), quant(), roadmap()
    stamp("linkedin", "LINKEDIN", BLUE, PAPER)
    stamp("email", "EMAIL ME", RED, INK)
