"""Generate Proof.pdf for the 891 and 1671 square packing results.

This editable reconstruction uses the original certificate tables, verifier
logs and recorded CPU times. The text and design follow the five-page note
Proof.pdf in ../s891_s1671_proof. No PDF is read. Run with Python 3.10 or
later, NumPy, Pillow and ReportLab. The data are read from ../s891_s1671_proof.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

BASE = Path(__file__).resolve().parent
DATA = BASE.parent / "s891_s1671_proof"
FONTS = BASE / "fonts"
WIDTH, HEIGHT = A4
LEFT, RIGHT = 47, WIDTH - 47
INK = HexColor("#122632")
TEAL = HexColor("#00655e")
MUTED = HexColor("#415662")
LINE = HexColor("#bcccd1")
TINT = HexColor("#eef5f4")
SCALE = 2**32
Q = 24


@dataclass
class Case:
    k: int
    n: int
    area: np.ndarray
    totals: tuple[int, int, int]
    mass: Fraction
    counts: tuple[int, int, int, int]
    minimum: int
    seconds: str

    @property
    def intervals(self):
        return Q * ((self.k + 1) // 2)

    @property
    def starts(self):
        return self.intervals**2 * 27

    @property
    def gap(self):
        # The note truncates the exact gap after twelve decimal places.
        ticks = (self.n - self.mass) * 10**12 // 1
        return f"{ticks // 10**12}.{ticks % 10**12:012d}"


def read_case(folder: Path, k: int, n: int, seconds: str) -> Case:
    """Recompute the table sums and read the complete recorded run."""
    file = folder / f"side{k}.txt"
    with file.open(encoding="utf-8") as src:
        if src.readline().split() != ["FINITE", str(k), str(Q), str(SCALE)]:
            raise ValueError(f"Unexpected table header in {file}")
        rows = np.loadtxt(src, dtype=np.int64)
    h = Q * k // 2
    if rows.shape != (h + k // 2, h) or rows.min() < 0:
        raise ValueError(f"Invalid certificate dimensions or weights in {file}")
    area, lines = rows[:h], rows[h:]
    if not np.array_equal(area, area.T):
        raise ValueError(f"Asymmetric area table for side {k}")
    # Sum as Python integers before forming the exact rational mass.
    a = sum(map(int, area.flat))
    line_sum = sum(map(int, lines.flat))
    z = sum(map(int, lines[-1])) if k % 2 == 0 else 0
    mass = Fraction(4 * a + 4 * Q * (2 * line_sum - z), Q**2 * SCALE)
    if not 0 < n - mass < 1:
        raise ValueError(f"Unexpected mass for side {k}")

    log = (folder / "logs" / f"side{k}.log").read_text(encoding="utf-8").splitlines()
    deficit = re.match(r"K\^2 - total mass = (\d+) / (\d+)", log[0])
    if not deficit or Fraction(*map(int, deficit.groups())) != k*k - mass:
        raise ValueError(f"Certificate and transcript disagree for side {k}")
    column = re.compile(
        r"start column\s+(\d+) done: bounds (\d+), accepted boxes (\d+), "
        r"special (\d+), open (\d+), \d+ s"
    )
    if len(log) != 3 + (k + 1) // 2:
        raise ValueError(f"Missing columns for side {k}")
    for i, line in enumerate(log[1:-2]):
        match = column.fullmatch(line)
        if not match or int(match[1]) != i or int(match[5]) != 0:
            raise ValueError(f"Invalid column {i} for side {k}")
        counts = tuple(map(int, match.groups()[1:]))
    minimum = re.fullmatch(r"smallest accepted bound: ([1-9]\d*) ticks of 1/\(576\*2\^44\)", log[-2])
    if not minimum or log[-1] != f"PROVED: s({k}^2-{k*k-n}) = s({n}) = {k}":
        raise ValueError(f"Incomplete run for side {k}")
    return Case(k, n, area, (a, line_sum, z), mass, counts, int(minimum[1]), seconds)


def read_cases(folder):
    # The bundle includes the timing row. The original archive has the full README.
    source = folder / "timings.md"
    if not source.exists():
        source = folder / "README.md"
    report = source.read_text(encoding="utf-8")
    row = next(line for line in report.splitlines() if line.startswith("| AVX-512 CPU seconds |"))
    cpu30, cpu41 = (v.strip() for v in row.split("|")[2:4])
    return [read_case(folder, 30, 891, cpu30), read_case(folder, 41, 1671, cpu41)]


def density_image(values):
    """Interpolate the five colours, truncating each channel to a byte."""
    palette = np.array([[30, 63, 109], [97, 158, 187], [249, 249, 245],
                        [237, 168, 96], [170, 59, 12]])
    channels = [np.interp(values, [0, 0.5, 1, 1.5, 2], col) for col in palette.T]
    rgb = np.stack(channels, axis=-1).astype(np.uint8)
    return ImageReader(Image.fromarray(rgb))


def register_fonts():
    for alias, name in [
        ("Body", "DejaVuSans"), ("Bold", "DejaVuSans-Bold"),
        ("Title", "Lora_700Bold"), ("Math", "DejaVuSerif"), ("Mono", "DejaVuSansMono")
    ]:
        pdfmetrics.registerFont(TTFont(alias, str(FONTS / (name + ".ttf"))))
    pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")


class Note:
    """Place content from top to bottom using dimensions in points."""

    def __init__(self, path, cases):
        self.cases = cases
        self.cv = Canvas(str(path), pagesize=A4, pageCompression=1)
        self.cv.setTitle("Packing 891 and 1671 unit squares in a square")
        self.cv.setAuthor("Prepared with GPT-6.3 Astra under the direction of Joost de Winter")

    def label(self, x, y, text, font, size, colour=INK, align="left"):
        cv = self.cv
        cv.setFillColor(colour)
        cv.setFont(font, size)
        draw = {"left": cv.drawString, "right": cv.drawRightString, "center": cv.drawCentredString}
        draw[align](x, HEIGHT - y, str(text))

    def rule(self, y, colour=LINE, weight=0.45):
        self.cv.setStrokeColor(colour)
        self.cv.setLineWidth(weight)
        self.cv.line(LEFT, HEIGHT - y, RIGHT, HEIGHT - y)

    def start(self, number, section, title):
        self.label(LEFT, 38, "UNIT SQUARE PACKING", "Bold", 8.4, TEAL)
        self.label(RIGHT, 38, f"{number:02d}   {section}", "Bold", 8.4, MUTED, "right")
        self.rule(49, TEAL, 1)
        self.label(LEFT, 88, title, "Title", 24)
        self.rule(791, LINE, 0.65)
        self.label(LEFT, 811, "29 December 2026     /     Computer-assisted proof", "Body", 8.3, MUTED)
        self.label(RIGHT, 811, f"{number}    /    5", "Bold", 8.3, TEAL, "right")
        self.y = 106

    def paragraph(self, text, gap=0, size=10.4, leading=15.4, colour=INK, bold_term=None):
        text = escape(" ".join(text.split()))
        if bold_term:
            text = text.replace(bold_term, f"<b>{bold_term}</b>", 1)
        style = ParagraphStyle("text", fontName="Body", fontSize=size,
                               leading=leading, textColor=colour)
        para = Paragraph(text, style)
        _, height = para.wrap(RIGHT - LEFT, HEIGHT)
        self.y += gap + height
        para.drawOn(self.cv, LEFT, HEIGHT - self.y)

    def heading(self, title, gap=23):
        self.y += gap
        self.label(LEFT, self.y, title, "Bold", 12, TEAL)
        self.y += 10

    def formula(self, text, size, after=15):
        self.y += 10 + size
        self.label(WIDTH / 2, self.y, text, "Math", size, INK, "center")
        self.y += after

    def table(self, headers, rows, anchors, height, size, gap=3):
        self.y += gap
        self.cv.setFillColor(TINT)
        self.cv.rect(LEFT, HEIGHT - self.y - height, RIGHT - LEFT, height, fill=1, stroke=0)
        for index, row in enumerate([headers, *rows]):
            font, colour = ("Body", INK) if index else ("Bold", TEAL)
            baseline = self.y + height / 2 + size * 0.35
            self.label(LEFT + 7, baseline, row[0], font, size, colour)
            for x, cell in zip(anchors, row[1:]):
                self.label(x, baseline, cell, font, size, colour, "right")
            self.y += height
            self.rule(self.y)

    def density_plots(self):
        self.y += 11
        for x, case in zip((LEFT + 10, RIGHT - 217), self.cases):
            self.label(x + 103.5, self.y, f"K = {case.k}", "Bold", 9, MUTED, "center")
            image = density_image(case.area.T[::-1] / SCALE)
            self.cv.drawImage(image, x, HEIGHT - self.y - 211, 207, 207)
        self.y += 229
        legend = density_image(np.tile(np.linspace(0, 2, 500), (5, 1)))
        self.cv.drawImage(legend, 165, HEIGHT - self.y, WIDTH - 330, 8)
        for i, label in enumerate(["0", "0.5", "1", "1.5", "≥ 2"]):
            self.label(165 + (WIDTH - 330) * i / 4, self.y + 12, label, "Body", 8.1, MUTED, "center")
        self.y += 20

    def result(self):
        self.start(1, "THE RESULT", "Packing 891 and 1671 unit squares")
        self.paragraph("""
            Let s(n) be the least side of a square that contains n unit squares with disjoint
            interiors. Rotations and contact are allowed.
        """, size=11.1, leading=16.3, bold_term="s(n)")
        self.formula("s(891) = 30                   s(1671) = 41", 18)
        self.paragraph("""
            More generally, s(n) = 30 for 891 ≤ n ≤ 900 and s(n) = 41 for 1671 ≤ n ≤ 1681. The
            endpoint arguments below imply both ranges by monotonicity.
        """)
        self.heading("A covering measure rules out every smaller side")
        self.paragraph("""
            For each pair (K, n), let D be the open square (0, K) × (0, K). The accompanying
            table defines a finite nonnegative measure μ on D. The two facts used are
        """)
        self.formula("μ(D) < n,        μ(Q) ≥ 1  for every closed unit square Q ⊂ D.", 12.4)
        self.paragraph("""
            Suppose n tiles fit in a square of side L < K. Choose a scale factor strictly between
            1 and K/L. Dilate the entire packing by that factor and centre the enlarged board
            inside D. Within each enlarged tile, take the concentric unit square in the same
            orientation.
        """)
        self.paragraph("""
            These closed unit squares lie strictly inside the enlarged tiles. They are pairwise
            disjoint, even if the original tiles touched. Adding their masses gives μ(D) ≥ n, a
            contradiction. A K × K unit grid with K² − n tiles removed supplies the upper bound.
        """, gap=8)
        self.heading("Exact totals from the tables")
        rows = [(c.k, c.n, f"{c.mass.numerator} / {c.mass.denominator}", c.gap)
                for c in self.cases]
        self.table(["Side K", "Tiles n", "Total mass μ(D)", "Gap below n"],
                   rows, [176, 411, RIGHT - 6], 26, 9.5)
        self.paragraph("""
            The two decimal gaps are rounded down. The proof uses integer arithmetic for both the
            mass comparison and the continuous covering test.
        """, gap=10)
        self.heading("Scope of the calculation")
        self.paragraph("""
            The proof uses the covering method of asa.jp with two finite tables. Pages 2–4
            explain their construction and the verification. Page 5 records the full runs. The
            accompanying mathematical supplements give the detailed inequalities and rounding
            estimates. The calculation does not assume optimality of the weights or rely on any
            other packing record.
        """)

    def measure(self):
        self.start(2, "THE MEASURE", "How the tables assign mass")
        self.paragraph("""
            Each unit is divided into q = 24 cells. The measure consists of an area density on
            each small cell and a length density on each segment of length 1/q along x = j and y
            = j, for integers 1 ≤ j < K. Endpoints carry no atoms. Both densities are stored as
            nonnegative integers divided by d = 2³².
        """)
        self.heading("Reconstructing the board")
        self.paragraph("""
            Let h = 12K. The first h rows give a symmetric h × h area array in the lower-left
            quarter. The remaining rows give vertical line segments in order of increasing
            height. Reflect across the two midlines and exchange coordinates to recover the full
            measure.
        """)
        self.paragraph("""
            Let A and L be the sums of the stored area and line integers. Let Z be the sum of the
            central line row when K is even and zero otherwise. Each area entry occurs four
            times. Each line entry occurs eight times, except on the central line where it occurs
            four times. Hence
        """, gap=8)
        self.formula("μ(D) = [4A + 4q(2L − Z)] / (q²d).", 13)
        rows = [(c.k, *(f"{value:,}" for value in c.totals)) for c in self.cases]
        self.table(["K", "A", "L", "Z"], rows, [248, 402, RIGHT - 6], 23, 9.5)
        self.heading("Area densities in the stored quarters", gap=25)
        self.density_plots()
        self.paragraph("""
            The lower-left corner of each plot is a board corner. The upper right is the centre.
            Values above 2 share the darkest orange. Line densities are omitted from the plots.
        """, size=8.8, leading=12.6, colour=MUTED)

    def domain(self):
        self.start(3, "SEARCH DOMAIN", "Covering every position and angle")
        self.heading("Reduction by symmetry", gap=15)
        self.paragraph("""
            Reflect the board to put the tile centre in the lower-left quarter. A further
            exchange of coordinates preserves that quarter and reverses the sign of the tilt
            modulo a right angle. It is enough to check angles θ between zero and π/4.
        """)
        self.paragraph("""
            For an upright tile strictly inside D, small positive rotations about its centre
            remain inside D. Every closed neighbourhood of the tile eventually contains all these
            rotations. If their masses are at least one, continuity from above of the finite
            measure gives the same inequality for the limiting tile. This also handles a face
            lying exactly on a weighted line.
        """, gap=8)
        self.heading("Parameters of a tilted tile")
        self.paragraph("""
            Use cell lengths as units. Let (x, y) be the lower-left corner of the bounding box
            and u = tan(θ/2). The projection lengths of a tile edge are
        """)
        self.formula("C = q(1 − u²)/(1 + u²),             S = 2qu/(1 + u²).", 12.1)
        self.paragraph("""
            The four vertices in counterclockwise order are
        """)
        self.formula("(x, y+C),   (x+S, y),   (x+S+C, y+S),   (x+C, y+S+C).", 11.9)
        self.paragraph("""
            The checker starts with 0 ≤ x, y ≤ q⌈K/2⌉ and 0 ≤ u ≤ √2 − 1. It rounds the last
            endpoint up on a grid with step 2⁻⁵⁰. Each initial box has width one in x and y and
            width 1/64 in u, with the last tilt interval clipped at this rounded endpoint.
        """)
        self.heading("Exhaustive subdivision")
        rows = [(c.k, c.intervals, 27, f"{c.starts:,}") for c in self.cases]
        self.table(["K", "Intervals per axis", "Tilt intervals", "Starting boxes"],
                   rows, [252, 378, RIGHT - 6], 24, 10)
        self.paragraph("""
            The centre has coordinates x + (C + S)/2 and y + (C + S)/2. Since C + S increases up
            to π/4, the lower endpoint in u gives a lower bound for both offsets, with outward
            rounding. A box can be discarded if this proves that every centre in it is outside
            the quarter.
        """, gap=10)
        self.paragraph("""
            For every remaining box, either a lower bound proves μ(Q) ≥ 1 throughout or both
            halves are checked recursively. The splitting rule only chooses a coordinate. It
            cannot remove a region. A failed bound at the subdivision limit causes rejection.
        """, gap=8)

    def bounds(self):
        self.start(4, "LOCAL INEQUALITIES", "What the integer checker proves")
        self.paragraph("""
            Write g for area density minus one. In cell units, q²(μ(Q) − 1) equals the integral F
            of g over Q plus the chord integrals of q times the respective line densities.
        """)
        self.heading("Area and motion of the edges")
        self.paragraph("""
            A horizontal primitive of g is piecewise linear on each row. Integrate it against dy
            around the four edges, splitting at every grid crossing, to obtain F at a reference
            placement. Integrals of the edge densities give the first-order coefficients G. For
            displacement Δ in (x, y, θ) with coordinate radii h, the bound has the form
        """)
        self.formula("F(p) ≥ F(p₀) + G · Δ − ∑ hᵢVᵢ.", 14)
        self.paragraph("""
            Here V bounds the integrated change of the gradient along the straight path from the
            reference placement to p. On each edge, the reference density stays constant between
            successive cell crossings. Changes come from the smooth motion of the edge and from
            jumps across grid lines. The proof bounds the parameter length affected by each jump,
            averaged over that path.
        """)
        self.paragraph("""
            The small-angle calculation uses a separate estimate for the slowly moving
            coordinate. For other tilts, local crossing speeds limit which jumps can contribute.
            Opposite edges cancel part of the smooth change. The optional vector path also uses
            the sign of a jump when the direction of motion permits it.
        """, gap=8)
        self.heading("Line mass and rounding")
        self.paragraph("""
            At small tilt a shared parameter couples chord endpoints on consecutive lines. Minima
            can then be checked at endpoints and breakpoints of piecewise linear primitives. A
            second bound combines the linear parts of the line and area terms before minimization
            and subtracts bounds for curvature and changes in line density. Either successful
            test suffices.
        """)
        self.paragraph("""
            All comparisons use integers with directed rounding. A final subtraction of 2²⁰ ticks
            covers the remaining errors. One tick is 1/(576 × 2⁴⁴) of mass. Signed overflow or a
            failed conversion aborts the check.
        """, gap=8)
        self.heading("Where to audit the inequalities")
        self.paragraph("""
            Sections 2 and 5 of rigorous/CORE-PROOF.md give the original argument. In extend/,
            CHECK24.md gives the scaling and error budget. SmallTilt.md and AllTilts.md prove the
            estimates for moving edges and line endpoints. Arithmetic.md details the integer
            implementation, including the vector path.
        """, size=9.8, leading=14.4)

    def reproduction(self):
        self.start(5, "REPRODUCTION", "Full verification results")
        self.paragraph("""
            The fast checker ran with three OpenMP threads on Linux x86-64, GCC 14.2.0, using the
            AVX-512 path. These counts include trial evaluations used to choose a split. The
            smaller number of terminal boxes reflects the fact that one box can cover a continuum
            of placements.
        """)
        rows = [["Starting boxes", *(f"{c.starts:,}" for c in self.cases)]]
        labels = ["Bound evaluations", "Terminal boxes accepted",
                  "Terminal boxes outside the quarter", "Unresolved boxes"]
        for i, label in enumerate(labels):
            rows.append([label, *(f"{c.counts[i]:,}" for c in self.cases)])
        rows.append(["Smallest accepted bound in ticks", *(f"{c.minimum:,}" for c in self.cases)])
        rows.append(["Combined CPU time in seconds", *(c.seconds for c in self.cases)])
        self.table(["Quantity", "Side 30", "Side 41"], rows, [415, RIGHT - 6], 22, 9.8, gap=11)
        self.paragraph("""
            The two exact mass comparisons and the two covering checks complete the argument on
            page 1. The file logs/sideK.log for each K contains the output by column. The scalar
            build can use a different subdivision. The launcher checks its own reference counts.
        """, gap=10)
        self.heading("Replay from the extracted directory")
        self.label(LEFT + 10, self.y + 11, "python replay.py --threads 8", "Mono", 10.7, TEAL)
        self.y += 22
        self.paragraph("""
            Use Python 3.9 or later and 64-bit GCC with OpenMP, signed 128-bit integers and
            arithmetic right shifts. On Windows, use MinGW-w64 and put gcc on PATH. The launcher
            verifies both tables, compiles the C source and checks all output. A partial run,
            unresolved box, trap or missing completion line gives no conclusion.
        """)
        self.heading("Provenance and scope")
        self.paragraph("""
            asa.jp supplied the covering method, base integer checker and starting data. Side 30
            builds on the side-31 search for 952 tiles. Side 41 adapts the 1/24 data from the
            project for k² − 10 tiles at k ≥ 42. The two finite tables were reoptimized
            separately. The proof uses neither a periodic continuation nor any theorem at larger
            sides.
        """)
        self.paragraph("""
            GPT-6.3 Astra performed the numerical search, adapted the verifier and prepared this
            note under the direction of Joost de Winter. These are computer-assisted proofs
            awaiting independent review. There is no Lean formalization of these two cases.
            Source links and licensing information appear in README.md.
        """, gap=8, size=9.7, leading=14.2, colour=MUTED)

    def render(self):
        for draw in (self.result, self.measure, self.domain, self.bounds, self.reproduction):
            draw()
            if self.y >= 785:
                raise ValueError(f"Page content exceeds the available height in {draw.__name__}")
            self.cv.showPage()
        self.cv.save()


def build(output=BASE / "Proof.pdf", folder=DATA):
    register_fonts()
    Note(output, read_cases(folder)).render()
    print(f"Wrote {output}")


if __name__ == "__main__":
    build()
