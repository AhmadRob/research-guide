"""Research.guide figures: small SVG charts drawn with CSS variables so they follow light and dark mode.
Each function returns an SVG string. build.py replaces <fig k="name" cap="..."/> with a <figure>."""
import math, itertools

INK, MID, HAIR, ACC, OK, AMB, BLUE = "var(--ink)", "var(--mid)", "var(--hair2)", "var(--red)", "var(--ok)", "var(--amber)", "var(--blue)"

def npdf(x, m=0, s=1): return math.exp(-((x - m) / s) ** 2 / 2) / (s * math.sqrt(2 * math.pi))
def tpdf(x, v): return math.gamma((v + 1) / 2) / (math.sqrt(v * math.pi) * math.gamma(v / 2)) * (1 + x * x / v) ** (-(v + 1) / 2)

class P:
    """A plot area. x0..x1 / y0..y1 are data ranges; the box is in SVG units."""
    def __init__(s, W=640, H=300, x0=0, x1=1, y0=0, y1=1, pad=(46, 18, 22, 40)):
        s.W, s.H, s.x0, s.x1, s.y0, s.y1 = W, H, x0, x1, y0, y1
        s.l, s.r, s.t, s.b = pad; s.o = []
    def X(s, x): return s.l + (x - s.x0) / (s.x1 - s.x0) * (s.W - s.l - s.r)
    def Y(s, y): return s.H - s.b - (y - s.y0) / (s.y1 - s.y0) * (s.H - s.t - s.b)
    def add(s, t): s.o.append(t); return s
    def axes(s, xt=(), yt=(), xl="", yl="", xfmt=str, yfmt=str, grid=False, base=True):
        if base:
            s.add(f'<line x1="{s.l}" y1="{s.Y(s.y0):.1f}" x2="{s.W - s.r}" y2="{s.Y(s.y0):.1f}" stroke="{MID}" stroke-width="1"/>')
        for v in xt:
            x = s.X(v)
            s.add(f'<line x1="{x:.1f}" y1="{s.Y(s.y0):.1f}" x2="{x:.1f}" y2="{s.Y(s.y0) + 5:.1f}" stroke="{MID}"/>'
                  f'<text x="{x:.1f}" y="{s.Y(s.y0) + 18:.1f}" text-anchor="middle" class="ft">{xfmt(v)}</text>')
        if yt:
            s.add(f'<line x1="{s.l}" y1="{s.t}" x2="{s.l}" y2="{s.Y(s.y0):.1f}" stroke="{MID}"/>')
        for v in yt:
            y = s.Y(v)
            if grid: s.add(f'<line x1="{s.l}" y1="{y:.1f}" x2="{s.W - s.r}" y2="{y:.1f}" stroke="{HAIR}" stroke-dasharray="2 4"/>')
            s.add(f'<text x="{s.l - 7}" y="{y + 4:.1f}" text-anchor="end" class="ft">{yfmt(v)}</text>')
        if xl: s.add(f'<text x="{(s.l + s.W - s.r) / 2:.1f}" y="{s.H - 4}" text-anchor="middle" class="fl">{xl}</text>')
        if yl: s.add(f'<text x="12" y="{(s.t + s.H - s.b) / 2:.1f}" text-anchor="middle" class="fl" transform="rotate(-90 12 {(s.t + s.H - s.b) / 2:.1f})">{yl}</text>')
        return s
    def curve(s, f, a=None, b=None, n=160, col=INK, w=2, dash="", fill=None, close=False):
        a = s.x0 if a is None else a; b = s.x1 if b is None else b
        pts = [(a + (b - a) * i / n) for i in range(n + 1)]
        d = " ".join(f'{"M" if i == 0 else "L"}{s.X(x):.1f},{s.Y(f(x)):.1f}' for i, x in enumerate(pts))
        if fill:
            d2 = d + f' L{s.X(b):.1f},{s.Y(s.y0):.1f} L{s.X(a):.1f},{s.Y(s.y0):.1f} Z'
            s.add(f'<path d="{d2}" fill="{fill}" stroke="none"/>')
        else:
            s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')
        return s
    def pts(s, xy, col=INK, r=4, hollow=False):
        for x, y in xy:
            s.add(f'<circle cx="{s.X(x):.1f}" cy="{s.Y(y):.1f}" r="{r}" fill="{"var(--card)" if hollow else col}" stroke="{col}" stroke-width="1.6"/>')
        return s
    def line(s, x1, y1, x2, y2, col=INK, w=1.6, dash="", arrow=False):
        s.add(f'<line x1="{s.X(x1):.1f}" y1="{s.Y(y1):.1f}" x2="{s.X(x2):.1f}" y2="{s.Y(y2):.1f}" stroke="{col}" stroke-width="{w}"'
              f'{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}{" marker-end=" + chr(34) + "url(#arr)" + chr(34) if arrow else ""}/>')
        return s
    def text(s, x, y, t, anchor="middle", cls="ft", col=None, dy=0):
        s.add(f'<text x="{s.X(x):.1f}" y="{s.Y(y) + dy:.1f}" text-anchor="{anchor}" class="{cls}"{f" style={chr(34)}fill:{col}{chr(34)}" if col else ""}>{t}</text>')
        return s
    def rect(s, x1, y1, x2, y2, fill, stroke="none", rx=2, op=1):
        X1, X2, Y1, Y2 = s.X(x1), s.X(x2), s.Y(y1), s.Y(y2)
        s.add(f'<rect x="{min(X1, X2):.1f}" y="{min(Y1, Y2):.1f}" width="{abs(X2 - X1):.1f}" height="{abs(Y2 - Y1):.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" opacity="{op}"/>')
        return s
    def svg(s, label):
        return (f'<svg viewBox="0 0 {s.W} {s.H}" role="img" aria-label="{label}" class="gsvg">' + "".join(s.o) + '</svg>')

def ci_tails():
    p = P(640, 260, -3.6, 3.6, 0, 0.45)
    z = 1.645
    p.curve(npdf, -3.6, -z, fill="var(--red-soft)").curve(npdf, z, 3.6, fill="var(--red-soft)")
    p.curve(npdf, -z, z, fill="var(--blue-soft)").curve(npdf)
    p.axes(xt=[-1.645, 0, 1.645], xfmt=lambda v: {0: "x̄"}.get(v, ("−" if v < 0 else "+") + "1.645 SE"))
    p.text(0, 0.17, "1 − α = 90%", cls="fl").text(-2.5, 0.06, "α/2 = 5%", col=ACC).text(2.5, 0.06, "α/2 = 5%", col=ACC)
    return p.svg("Normal curve: middle 90 percent is the confidence interval, each tail holds alpha over 2")

def t_vs_z():
    p = P(640, 260, -4, 4, 0, 0.42)
    p.curve(npdf, w=2.4).curve(lambda x: tpdf(x, 3), col=ACC, dash="7 5").curve(lambda x: tpdf(x, 1), col=AMB, dash="2 4")
    p.axes(xt=[-3, -2, -1, 0, 1, 2, 3])
    p.text(2.9, 0.36, "N(0,1)", anchor="start", col=INK).text(2.9, 0.32, "t, 3 df", anchor="start", col=ACC).text(2.9, 0.28, "t, 1 df", anchor="start", col=AMB)
    return p.svg("t distributions have fatter tails than the normal curve; fewer degrees of freedom means fatter tails")

def errors():
    p = P(680, 280, -3.5, 6.5, 0, 0.45)
    c = 1.645
    p.curve(npdf, c, 6.5, fill="var(--red-soft)")
    p.curve(lambda x: npdf(x, 3), -3.5, c, fill="var(--amber-soft)")
    p.curve(npdf).curve(lambda x: npdf(x, 3), dash="7 5", col=MID)
    p.line(c, 0, c, 0.43, col=ACC, w=2)
    p.text(c, 0.43, "critical value", dy=-4, col=ACC)
    p.text(0, 0.41, "if H₀ is true", cls="fl").text(3, 0.41, "if H₀ is false", cls="fl")
    p.text(2.35, 0.03, "α", col=ACC, cls="fl").text(0.95, 0.03, "β", col=AMB, cls="fl")
    p.axes(xt=[0, 3], xfmt=lambda v: "μ₀" if v == 0 else "true μ")
    return p.svg("Two overlapping curves: alpha is the tail of the H0 curve beyond the critical value, beta is the part of the H1 curve before it")

def pvalue():
    p = P(640, 260, -4, 4, 0, 0.45)
    p.curve(npdf, -4, -1.96, fill="var(--red-soft)").curve(npdf, 1.96, 4, fill="var(--red-soft)")
    p.curve(npdf, -4, -2.83, fill=ACC).curve(npdf, 2.83, 4, fill=ACC).curve(npdf)
    p.line(-2.83, 0, -2.83, 0.2, col=ACC, w=2).text(-2.83, 0.2, "z = −2.83", dy=-6, col=ACC)
    p.axes(xt=[-1.96, 0, 1.96], xfmt=lambda v: f"{v:+.2f}".replace("-", "−") if v else "0")
    p.text(0, 0.18, "do not reject H₀", cls="fl").text(-3.2, 0.09, "α/2", col=ACC).text(3.2, 0.09, "α/2", col=ACC)
    return p.svg("The p-value is the dark tail area beyond the observed statistic; alpha is the lighter area beyond the critical values")

def ci_case_plot(cases, W=640, H=250, labels=True):
    n = len(cases)
    p = P(W, H, 0, n, 0, 10, pad=(16, 16, 16, 34))
    for i, (a, b, name) in enumerate(cases):
        for j, (lo, m, hi) in enumerate((a, b)):
            x = i + 0.38 + 0.26 * j
            col = INK if j == 0 else ACC
            p.line(x, lo, x, hi, col=col, w=2.4)
            p.line(x - 0.05, lo, x + 0.05, lo, col=col, w=2).line(x - 0.05, hi, x + 0.05, hi, col=col, w=2)
            p.pts([(x, m)], col=col, r=4.5)
            p.text(x, hi, "AB"[j], dy=-7, col=col)
        if labels: p.text(i + 0.5, 0, name, dy=22, cls="fl")
    return p.svg("Confidence intervals for systems A and B in several cases")

def ci_visual():
    return ci_case_plot([((6, 7.5, 9), (1.5, 3, 4.5), "1 · no overlap"), ((4, 6, 8), (4.5, 6.4, 8.3), "2 · mean inside"), ((5.2, 7, 8.8), (2.5, 4.3, 6.1), "3 · overlap only")])

def ci_exam():
    return ci_case_plot([((6.5, 7.6, 8.7), (1.5, 3, 4.5), "Case 1"), ((5.4, 6.6, 7.8), (4.8, 5.9, 7), "Case 2"),
                         ((4.6, 6.2, 7.8), (1.8, 3.4, 5), "Case 3"), ((3, 5.2, 7.4), (6.1, 6.9, 7.7), "Case 4"), ((3, 5.5, 8), (4.6, 5.4, 6.2), "Case 5")], W=700)

def qq_exam():
    A = [2, 4, 6, 8, 10]; B = [6, 12, 18, 24, 30]; C = [4, 16, 36, 64, 100]
    p = P(640, 300, 0, 11, 0, 105, pad=(48, 22, 18, 42))
    p.axes(xt=[2, 4, 6, 8, 10], yt=[0, 25, 50, 75, 100], xl="quantiles of A (sorted: 2, 4, 6, 8, 10)", yl="quantiles of B or C", grid=True)
    p.line(0, 0, 11, 33, col=ACC, dash="5 4", w=1.4)
    p.curve(lambda x: x * x, 1.5, 10.25, col=MID, dash="2 4", w=1.2)
    p.pts(list(zip(A, B)), col=ACC).pts(list(zip(A, C)), col=AMB, hollow=True)
    p.text(10.6, 33, "B = 3A: straight", anchor="end", dy=-10, col=ACC).text(8.2, 82, "C = A²: curves", anchor="end", col=AMB)
    return p.svg("Q-Q plot of the midterm data: A against B is a straight line, A against C curves")

def qq_patterns():
    out = []
    def mini(f, title):
        p = P(220, 200, -2.2, 2.2, -3.2, 3.2, pad=(14, 10, 26, 14))
        p.line(-2.2, -2.2, 2.2, 2.2, col=MID, dash="4 4", w=1.2)
        qs = [(-1.8 + 3.6 * i / 13) for i in range(14)]
        p.pts([(q, f(q)) for q in qs], col=ACC, r=3.2)
        p.add(f'<text x="110" y="16" text-anchor="middle" class="fl">{title}</text>')
        return p.svg(title)
    out.append(mini(lambda q: q, "normal: on the line"))
    out.append(mini(lambda q: q + 0.42 * q ** 3 / 3, "long tails: ends bend out"))
    out.append(mini(lambda q: q - 0.25 * q ** 3 / 3, "short tails: ends flatten"))
    out.append(mini(lambda q: 0.5 * (math.exp(0.75 * q) - 1.3), "right skew: one curve"))
    return '<div class="figs4">' + "".join(out) + '</div>'

def hist_bins():
    data = [-3.0, 0.8, 1.2, 1.5, 2.0, 2.3, 2.4, 3.3, 3.5, 4.0, 4.5, 5.5]
    def h(w, title, x0):
        p = P(320, 220, -3.5, 6.5, 0, 5.2, pad=(30, 10, 26, 34))
        e = -3.0
        while e < 6:
            c = sum(1 for d in data if e <= d < e + w)
            if c: p.rect(e + 0.03, 0, e + w - 0.03, c, "var(--red-soft)", stroke=ACC)
            e += w
        p.axes(xt=[-3, 0, 3, 6], yt=[0, 2, 4])
        p.add(f'<text x="170" y="16" text-anchor="middle" class="fl">{title}</text>')
        return p.svg(title)
    return '<div class="figs2">' + h(1.0, "cell width 1: one hump", 0) + h(0.5, "cell width 0.5: spiky", 0) + '</div>'

def boxplot():
    p = P(640, 150, 3.5, 13.5, 0, 2, pad=(20, 20, 10, 36))
    mn, q1, md, q3, mx = 4.26, 6.08, 7.35, 8.33, 12.74
    p.line(mn, 1, q1, 1, col=INK).line(q3, 1, mx, 1, col=INK)
    p.line(mn, 0.75, mn, 1.25).line(mx, 0.75, mx, 1.25)
    p.rect(q1, 0.55, q3, 1.45, "var(--red-soft)", stroke=ACC, rx=4)
    p.line(md, 0.55, md, 1.45, col=ACC, w=3)
    for v, t in ((mn, "min 4.26"), (q1, "Q1 6.08"), (md, "median 7.35"), (q3, "Q3 8.33"), (mx, "max 12.74")):
        p.text(v, 1.6, t, dy=-6)
    p.axes(xt=[4, 6, 8, 10, 12], xl="I/O time (ms), n = 22")
    return p.svg("Box plot: minimum, Q1, median, Q3 and maximum of 22 I/O times")

def skew():
    def sk(x): return (x ** 2 * math.exp(-x / 1.1)) if x > 0 else 0
    p = P(640, 240, 0, 12, 0, 0.6, pad=(16, 16, 20, 30))
    p.curve(sk, fill="var(--blue-soft)").curve(sk)
    for v, t, c in ((2.2, "mode", INK), (2.95, "median", AMB), (3.3, "mean", ACC)):
        p.line(v, 0, v, sk(v), col=c, w=2)
    p.text(2.2, sk(2.2), "mode", dy=-8).text(3.05, 0.47, "median", anchor="start", col=AMB).text(3.5, 0.40, "mean", anchor="start", col=ACC)
    p.text(8.5, 0.18, "long right tail pulls the mean", cls="fl")
    p.axes()
    return p.svg("Right skewed distribution: mode then median then mean")

def samemean():
    A = [9.6, 9.8, 9.9, 10.0, 10.0, 10.1, 10.2, 10.4]; B = [3, 4, 5, 6, 14, 15, 16, 17]
    p = P(640, 150, 0, 20, 0, 3, pad=(70, 20, 10, 30))
    p.pts([(v, 2) for v in A], col=INK).pts([(v, 1) for v in B], col=ACC)
    p.line(10, 0.6, 10, 2.5, col=MID, dash="3 4").text(10, 2.6, "both means = 10", dy=-2)
    p.add(f'<text x="60" y="{p.Y(2) + 4:.1f}" text-anchor="end" class="fl">Data A</text><text x="60" y="{p.Y(1) + 4:.1f}" text-anchor="end" class="fl">Data B</text>')
    p.axes(xt=[0, 5, 10, 15, 20])
    return p.svg("Two data sets with the same mean and very different spread")

def acc_prec():
    def target(cx, pts, title):
        s = f'<g transform="translate({cx} 0)">'
        for r, o in ((62, .5), (42, .7), (22, 1)):
            s += f'<circle cx="0" cy="92" r="{r}" fill="none" stroke="{HAIR}" stroke-width="{1.4 if r != 22 else 1.8}"/>'
        s += f'<circle cx="0" cy="92" r="3" fill="{MID}"/>'
        for x, y in pts: s += f'<circle cx="{x}" cy="{92 + y}" r="4.5" fill="{ACC}"/>'
        return s + f'<text x="0" y="182" text-anchor="middle" class="fl">{title}</text></g>'
    a = [(-4, 3), (3, -4), (2, 4), (-3, -2), (4, 1)]
    b = [(28 + x, -22 + y) for x, y in a]
    c = [(-30, 20), (25, -35), (-10, -44), (40, 18), (5, 38)]
    return (f'<svg viewBox="0 0 640 196" class="gsvg" role="img" aria-label="Accuracy and precision targets">' + target(110, a, "accurate and precise") +
            target(320, b, "precise, not accurate (bias)") + target(530, c, "accurate on average, not precise") + '</svg>')

def binom():
    out = []
    for n in (2, 6, 20):
        p = P(210, 170, -0.5, n + 0.5, 0, max(math.comb(n, k) for k in range(n + 1)) / 2 ** n * 1.15, pad=(10, 10, 24, 20))
        for k in range(n + 1):
            v = math.comb(n, k) / 2 ** n
            p.rect(k - 0.42, 0, k + 0.42, v, "var(--red-soft)", stroke=ACC, rx=1)
        p.axes()
        p.add(f'<text x="105" y="16" text-anchor="middle" class="fl">{n} error sources</text>')
        out.append(p.svg(f"{n} error sources"))
    return '<div class="figs3">' + "".join(out) + '</div>'

def width_vs_n():
    p = P(640, 250, 0, 100, 0, 1.05, pad=(48, 16, 18, 40))
    p.curve(lambda n: 1 / math.sqrt(n), 1, 100, col=ACC, w=2.4)
    for n in (1, 4, 16, 64):
        p.pts([(n, 1 / math.sqrt(n))], col=ACC).text(n, 1 / math.sqrt(n), f"n = {n} → width {1 / math.sqrt(n):.3g}".replace("0.125", "1/8").replace("0.25", "1/4").replace("0.5", "1/2"), anchor="start", dy=-8)
    p.axes(xt=[1, 25, 50, 75, 100], yt=[0, 0.5, 1], xl="number of measurements n", yl="relative CI width", grid=True)
    return p.svg("Width of a confidence interval falls with the square root of n: four times the measurements halves the width")

def ranksum_dist(nA=4, nB=6):
    N = nA + nB
    counts = {}
    for c in itertools.combinations(range(1, N + 1), nA):
        counts[sum(c)] = counts.get(sum(c), 0) + 1
    lo, hi = min(counts), max(counts); tot = math.comb(N, nA)
    p = P(680, 260, lo - 1, hi + 1, 0, max(counts.values()) * 1.2, pad=(40, 14, 22, 40))
    for w, c in counts.items():
        ext = w <= lo or w >= hi
        p.rect(w - 0.4, 0, w + 0.4, c, ACC if ext else "var(--red-soft)", stroke=ACC, rx=1)
    p.text(lo, counts[lo], "1 way", dy=-6, col=ACC).text(hi, counts[hi], "1 way", dy=-6, col=ACC)
    p.axes(xt=[lo, (lo + hi) // 2, hi], yt=[0, 5, 10, 15], xl=f"rank sum W of A (n_A = {nA}, n_B = {nB}); {tot} equally likely splits", yl="number of splits", grid=True)
    return p.svg("Distribution of the rank sum of A over all 210 splits; only one split gives W = 10")

def paired():
    d = [0.07, 0.09, -0.05, -0.06, 0.10, -0.03]
    p = P(640, 220, 0.4, 6.6, -0.1, 0.13, pad=(52, 16, 14, 36))
    p.rect(0.4, -0.041, 6.6, 0.081, "var(--blue-soft)")
    p.line(0.4, 0, 6.6, 0, col=MID, dash="4 4").line(0.4, 0.02, 6.6, 0.02, col=ACC, w=1.6)
    for i, v in enumerate(d, 1): p.line(i, 0, i, v, col=INK, w=2)
    p.pts([(i, v) for i, v in enumerate(d, 1)], col=INK)
    p.text(6.55, 0.02, "mean d̄ = 0.020", anchor="end", dy=-6, col=ACC).text(6.55, 0.081, "90% CI (−0.041, 0.081) contains 0", anchor="end", dy=14)
    p.axes(xt=[1, 2, 3, 4, 5, 6], yt=[-0.05, 0, 0.05, 0.1], xl="workload", yl="A − B", yfmt=lambda v: f"{v:g}".replace("-", "−"))
    return p.svg("Paired differences A minus B for six workloads; the CI of the mean difference contains zero")

def anova_dots():
    cols = [[0.0972, 0.0971, 0.0969, 0.1954, 0.0974], [0.1382, 0.1432, 0.1382, 0.1730, 0.1383], [0.7966, 0.5300, 0.5152, 0.6675, 0.5298]]
    p = P(640, 250, 0.4, 3.6, 0, 0.85, pad=(48, 14, 14, 36))
    g = sum(map(sum, cols)) / 15
    p.line(0.4, g, 3.6, g, col=MID, dash="5 4").text(3.58, g, f"overall mean {g:.3f}", anchor="end", dy=-6)
    for j, c in enumerate(cols, 1):
        m = sum(c) / 5
        p.line(j - 0.22, m, j + 0.22, m, col=ACC, w=3)
        p.pts([(j - 0.12 + 0.06 * i, v) for i, v in enumerate(c)], col=INK, r=3.5)
        p.line(j + 0.3, g, j + 0.3, m, col=ACC, w=1.4, dash="3 3")
    p.text(3.3, 0.45, "effect α₃", anchor="start", col=ACC)
    p.axes(xt=[1, 2, 3], yt=[0, 0.2, 0.4, 0.6, 0.8], xfmt=lambda v: f"alternative {v}", grid=True)
    return p.svg("One-factor ANOVA data: three alternatives, five measurements each, column means against the overall mean")

def interaction():
    mem = [32, 64, 128]
    Y = {1: [0.265, 0.20, 0.13], 2: [0.50, 0.47, 0.33], 3: [0.785, 0.625, 0.555], 4: [1.555, 1.385, 0.69]}
    p = P(640, 260, 0.6, 3.4, 0, 1.7, pad=(52, 70, 14, 38))
    cols = [MID, BLUE, AMB, ACC]
    for (a, ys), c in zip(Y.items(), cols):
        p.curve(lambda x, ys=ys: 0, 1, 1)  # noop for spacing
        for i in range(2): p.line(i + 1, ys[i], i + 2, ys[i + 1], col=c, w=2.2)
        p.pts([(i + 1, v) for i, v in enumerate(ys)], col=c, r=4)
        p.text(3.08, ys[2], f"A = {a}", anchor="start", col=c, dy=4)
    p.axes(xt=[1, 2, 3], yt=[0, 0.5, 1, 1.5], xfmt=lambda v: f"{mem[v - 1]} MB", xl="B = memory size", yl="response time (s)", grid=True)
    return p.svg("Interaction plot: lines for each degree of multiprogramming are not parallel, so A and B interact")

def regression():
    x = list(range(1, 11)); y = [0.092, 0.134, 0.165, 0.211, 0.242, 0.302, 0.357, 0.401, 0.405, 0.442]
    p = P(640, 260, 0, 11, 0, 0.5, pad=(48, 16, 14, 40))
    p.line(0.5, 0.0509 + 0.0408 * 0.5, 10.5, 0.0509 + 0.0408 * 10.5, col=ACC, w=2)
    for xi, yi in zip(x, y): p.line(xi, yi, xi, 0.0509 + 0.0408 * xi, col=AMB, w=1.4)
    p.pts(list(zip(x, y)), col=INK, r=4)
    p.text(0.8, 0.46, "ŷ = 0.0509 + 0.0408·x,  R² = 0.988", anchor="start", cls="fl")
    p.axes(xt=[0, 2, 4, 6, 8, 10], yt=[0, 0.1, 0.2, 0.3, 0.4, 0.5], xl="number of I/Os", yl="CPU time (s)", grid=True)
    return p.svg("Least squares line through CPU time against number of I/Os; vertical segments are residuals")

def residuals():
    import random
    random.seed(3)
    def mini(f, title, spread=lambda x: 1):
        p = P(210, 160, 0, 10, -3.2, 3.2, pad=(12, 8, 24, 12))
        p.line(0, 0, 10, 0, col=MID, dash="4 4", w=1.2)
        p.pts([(x, f(x) + random.gauss(0, 0.45) * spread(x)) for x in [0.5 + 0.7 * i for i in range(14)]], col=ACC, r=3)
        p.add(f'<text x="105" y="16" text-anchor="middle" class="fl">{title}</text>')
        return p.svg(title)
    return '<div class="figs3">' + mini(lambda x: 0, "good: no trend") + mini(lambda x: 0.11 * (x - 5) ** 2 - 1.2, "curve: not linear") + mini(lambda x: 0, "fan: spread grows", lambda x: 0.25 + 0.4 * x) + '</div>'

def correlation():
    import random
    random.seed(7)
    def mini(r, title):
        p = P(160, 150, -3, 3, -3, 3, pad=(8, 8, 22, 8))
        pts = []
        for _ in range(26):
            a, b = random.gauss(0, 1), random.gauss(0, 1)
            pts.append((a, r * a + math.sqrt(1 - r * r) * b))
        p.pts(pts, col=ACC, r=2.6)
        p.add(f'<text x="80" y="14" text-anchor="middle" class="fl">{title}</text>')
        return p.svg(title)
    return '<div class="figs5">' + mini(0.95, "r ≈ +0.95") + mini(0.5, "r ≈ +0.5") + mini(0, "r ≈ 0") + mini(-0.5, "r ≈ −0.5") + mini(-0.95, "r ≈ −0.95") + '</div>'

def clt():
    def expo(x): return math.exp(-x) if x >= 0 else 0
    a = P(320, 200, 0, 5, 0, 1.1, pad=(14, 10, 26, 24)); a.curve(expo, 0, 5, fill="var(--amber-soft)").curve(expo, 0, 5, col=AMB); a.axes()
    a.add('<text x="160" y="16" text-anchor="middle" class="fl">raw data: skewed</text>')
    b = P(320, 200, 0, 2.5, 0, 2.6, pad=(14, 10, 26, 24)); b.curve(lambda x: npdf(x, 1, 1 / math.sqrt(16)), 0, 2.5, fill="var(--red-soft)").curve(lambda x: npdf(x, 1, 0.25), 0, 2.5, col=ACC); b.axes()
    b.add('<text x="160" y="16" text-anchor="middle" class="fl">means of 16 values: bell, SE = σ/4</text>')
    return '<div class="figs2">' + a.svg("skewed population") + b.svg("sample means are normal") + '</div>'

def chisq():
    o = [100, 96, 98, 85, 105, 93, 97, 125, 107, 94]
    p = P(640, 230, 0.4, 10.6, 0, 140, pad=(44, 14, 14, 36))
    p.line(0.4, 100, 10.6, 100, col=ACC, dash="5 4", w=1.6).text(10.55, 100, "expected 100 each", anchor="end", dy=-6, col=ACC)
    for i, v in enumerate(o, 1): p.rect(i - 0.35, 0, i + 0.35, v, "var(--blue-soft)", stroke=BLUE)
    p.text(8, 125, "biggest gap: (125−100)²/100 = 6.25", dy=-6)
    p.axes(xt=list(range(1, 11)), yt=[0, 50, 100], xl="cell", yl="count", grid=True)
    return p.svg("Observed counts in ten cells against an expected count of 100")

def honda():
    p = P(640, 190, 0, 1, 0, 2.4, pad=(150, 20, 10, 20))
    rows = [("raw count of thefts", 1.0, "Honda tops the list"), ("thefts per 1,000 on the road", 0.25, "Honda drops out of the top 10")]
    for i, (t, v, n) in enumerate(rows):
        y = 1.7 - i
        p.rect(0, y - 0.28, v, y + 0.28, "var(--red-soft)", stroke=ACC, rx=4)
        p.add(f'<text x="140" y="{p.Y(y) + 4:.1f}" text-anchor="end" class="fl">{t}</text>')
        p.text(v + 0.02, y, n, anchor="start", dy=4)
    return p.svg("The same theft data measured as a count and as a rate give different answers")

def study_flow():
    steps = [("1", "Problem", "why it matters"), ("2", "Literature review", "framework, table, gaps"), ("3", "RQs + H₀/H₁", "one gap → testable claims"),
             ("4", "Experiment design", "factors, levels, metrics, runs"), ("5", "Results", "summaries, CIs, tests, α, p"), ("6", "Threats + conclusions", "validity, limits, effect size")]
    w = 680; bw = 104; gap = (w - 6 * bw) / 5
    s = f'<svg viewBox="0 0 {w} 132" class="gsvg" role="img" aria-label="The six steps of an empirical study">'
    for i, (n, t, d) in enumerate(steps):
        x = i * (bw + gap)
        s += (f'<rect x="{x:.1f}" y="10" width="{bw}" height="98" rx="14" fill="var(--card)" stroke="{ACC if i in (2, 3, 4) else HAIR}" stroke-width="1.6"/>'
              f'<text x="{x + 12:.1f}" y="32" class="ft" style="fill:{ACC}">{n}</text>'
              f'<foreignObject x="{x + 8:.1f}" y="38" width="{bw - 14}" height="68"><div xmlns="http://www.w3.org/1999/xhtml" class="fo"><b>{t}</b><span>{d}</span></div></foreignObject>')
        if i < 5: s += f'<line x1="{x + bw + 3:.1f}" y1="59" x2="{x + bw + gap - 3:.1f}" y2="59" stroke="{MID}" stroke-width="1.4" marker-end="url(#arr)"/>'
    return s + '<text x="340" y="128" text-anchor="middle" class="ft">the term paper phases follow the same order</text></svg>'


def nonzero_origin():
    def mini(y0, y1, title):
        p = P(310, 210, 0, 10, y0, y1, pad=(44, 12, 26, 30))
        p.curve(lambda x: 2600 + 0.1 * x * x, 0, 10, col=ACC, w=2.2).curve(lambda x: 2600 + 0.08 * x * x, 0, 10, col=MID, dash="6 5")
        p.axes(yt=[y0, y1], yfmt=lambda v: f"{v:g}")
        p.text(9.6, 2600 + 10, "MINE", anchor="end", dy=-6, col=ACC, cls="ft").text(9.6, 2600 + 8, "YOURS", anchor="end", dy=14, cls="ft")
        p.add(f'<text x="160" y="16" text-anchor="middle" class="fl">{title}</text>')
        return p.svg(title)
    return '<div class="figs2">' + mini(2600, 2612, "axis from 2600: looks huge") + mini(0, 2700, "axis from 0: about 0.1%") + '</div>'

def chart_ci():
    def mini(ci, title):
        p = P(310, 210, 0, 10, 0, 10, pad=(16, 12, 26, 26))
        for b, c, lab in ((5.0, ACC, "MINE"), (4.2, MID, "YOURS")):
            if ci: p.add("").curve(lambda x, b=b: b + 0.25 * x + 1.1, 0, 10, col=c, dash="3 4", w=1).curve(lambda x, b=b: b + 0.25 * x - 1.1, 0, 10, col=c, dash="3 4", w=1)
            p.curve(lambda x, b=b: b + 0.25 * x, 0, 10, col=c, w=2.2).text(9.8, b + 2.5, lab, anchor="end", dy=-6, col=c, cls="ft")
        p.axes()
        p.add(f'<text x="160" y="16" text-anchor="middle" class="fl">{title}</text>')
        return p.svg(title)
    return '<div class="figs2">' + mini(False, "without CIs: MINE wins") + mini(True, "with CIs: bands overlap") + '</div>'

def gantt():
    p = P(640, 190, 0, 100, 0, 3.6, pad=(110, 20, 10, 34))
    rows = [("CPU", [(0, 60, "60")]), ("IO channel", [(40, 60, "20"), (60, 80, "20")]), ("Network", [(10, 40, "30"), (40, 50, "10"), (75, 80, "5"), (80, 95, "15")])]
    for i, (name, segs) in enumerate(rows):
        y = 3 - i
        p.add(f'<text x="100" y="{p.Y(y) + 4:.1f}" text-anchor="end" class="fl">{name}</text>')
        for a, b, t in segs:
            p.rect(a, y - 0.22, b, y + 0.22, "var(--red-soft)", stroke=ACC, rx=3).text((a + b) / 2, y, t, dy=4)
    p.axes(xt=[0, 20, 40, 60, 80, 100], xfmt=lambda v: f"{v}%", xl="utilization (share of total time)")
    return p.svg("Gantt chart of CPU, IO channel and network utilization")

def pictogram():
    s = '<svg viewBox="0 0 640 200" class="gsvg" role="img" aria-label="Pictogram scaled by height doubles both sides, giving four times the area">'
    s += f'<rect x="90" y="30" width="100" height="140" rx="6" fill="var(--red-soft)" stroke="{ACC}" stroke-width="2"/><rect x="250" y="100" width="50" height="70" rx="4" fill="var(--red-soft)" stroke="{ACC}" stroke-width="2"/>'
    s += '<text x="140" y="190" text-anchor="middle" class="fl">Mine = 2</text><text x="275" y="190" text-anchor="middle" class="fl">Yours = 1</text>'
    s += f'<rect x="420" y="30" width="50" height="140" rx="4" fill="var(--blue-soft)" stroke="{BLUE}" stroke-width="2"/><rect x="510" y="100" width="50" height="70" rx="4" fill="var(--blue-soft)" stroke="{BLUE}" stroke-width="2"/>'
    s += '<text x="445" y="190" text-anchor="middle" class="fl">Mine = 2</text><text x="535" y="190" text-anchor="middle" class="fl">Yours = 1</text>'
    s += '<text x="195" y="18" text-anchor="middle" class="ft">height and width doubled: 4× the area</text><text x="490" y="18" text-anchor="middle" class="ft">only height doubled: 2× the area</text></svg>'
    return s

def _t(x, y, t, cls="ft", a="middle", col=None, b=False):
    st = f' style="fill:{col}{";font-weight:650" if b else ""}"' if (col or b) else ""
    if b and not col: st = ' style="font-weight:650"'
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" dominant-baseline="central" class="{cls}"{st}>{t}</text>'

def _box(x, y, w, h, fill="var(--card)", stroke=HAIR, rx=10, sw=1.4, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'

def _tint(c, pct=14): return f"color-mix(in srgb,{c} {pct}%,transparent)"

def count_tree():
    W, H = 680, 262
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Tree of choices: 2 browsers, then 2 operating systems, then 2 content types give 8 configurations">'
    cols = [(150, "Browser", "2 choices"), (300, "OS", "× 2 choices"), (450, "Content", "× 2 choices"), (585, "Configuration", "= 8")]
    for x, h, sub in cols:
        s += _t(x, 14, h, "fl") + _t(x, 31, sub, "ft")
    ys = [52 + i * 25 for i in range(8)]
    def node(x, y, lab, c):
        return _box(x - 17, y - 11, 34, 22, _tint(c, 16), c, 8, 1.3) + _t(x, y, lab, "ft", col=INK, b=True)
    s += node(40, sum(ys) / 8, "·", MID)
    b = ["A", "B"]; o = ["J", "K"]; c = ["Y", "Z"]
    for i in range(2):
        yb = sum(ys[i * 4:i * 4 + 4]) / 4
        s += f'<line x1="57" y1="{sum(ys)/8:.1f}" x2="133" y2="{yb:.1f}" stroke="{MID}" stroke-width="1.2"/>'
        s += node(150, yb, b[i], ACC)
        for j in range(2):
            yo = sum(ys[i * 4 + j * 2:i * 4 + j * 2 + 2]) / 2
            s += f'<line x1="167" y1="{yb:.1f}" x2="283" y2="{yo:.1f}" stroke="{MID}" stroke-width="1.2"/>'
            s += node(300, yo, o[j], BLUE)
            for k in range(2):
                yl = ys[i * 4 + j * 2 + k]
                s += f'<line x1="317" y1="{yo:.1f}" x2="433" y2="{yl:.1f}" stroke="{MID}" stroke-width="1.2"/>'
                s += node(450, yl, c[k], AMB)
                s += f'<line x1="470" y1="{yl:.1f}" x2="540" y2="{yl:.1f}" stroke="{HAIR}" stroke-width="1" stroke-dasharray="2 3"/>'
                s += _t(585, yl, f"{b[i]}-{o[j]}-{c[k]}", "ft", col=INK)
    s += _t(340, 255, "every path from left to right is one test configuration: 2 × 2 × 2 = 8", "ft")
    return s + "</svg>"

def comb_perm():
    W, H = 730, 236
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Picking 2 of 3 factors: 6 ordered picks, 3 different pairs">'
    f = ["Browser", "OS", "Content"]; x0, y0, cw, ch = 170, 56, 100, 44
    s += _t(x0 + 1.5 * cw, 16, "second pick", "fl")
    s += _t(40, y0 + 1.5 * ch - 9, "first", "fl") + _t(40, y0 + 1.5 * ch + 9, "pick", "fl")
    for j in range(3): s += _t(x0 + j * cw + cw / 2, 40, f[j], "ft", col=INK)
    for i in range(3):
        s += _t(x0 - 10, y0 + i * ch + ch / 2, f[i], "ft", "end", col=INK)
        for j in range(3):
            x, y = x0 + j * cw + 3, y0 + i * ch + 3
            if i == j:
                s += _box(x, y, cw - 6, ch - 6, "none", HAIR, 8, 1, "3 3") + _t(x + cw / 2 - 3, y + ch / 2 - 3, "same factor", "ft")
            elif j > i:
                s += _box(x, y, cw - 6, ch - 6, _tint(ACC, 16), ACC, 8, 1.4) + _t(x + cw / 2 - 3, y + ch / 2 - 3, f"{f[i][0]} + {f[j][0]}", "ft", col=INK, b=True)
            else:
                s += _box(x, y, cw - 6, ch - 6, "var(--card)", HAIR, 8, 1.2) + _t(x + cw / 2 - 3, y + ch / 2 - 3, f"{f[i][0]} + {f[j][0]}", "ft")
    tx = 500
    s += _t(tx, 72, "All 6 filled cells: order matters", "ft", "start", col=INK, b=True)
    s += _t(tx, 92, "P(3, 2) = 3 × 2 = 6", "ft", "start")
    s += _t(tx, 128, "Each pair appears twice", "ft", "start", col=INK, b=True)
    s += _t(tx, 148, "(B + O and O + B)", "ft", "start")
    s += _t(tx, 184, "Keep one of each: order ignored", "ft", "start", col=ACC, b=True)
    s += _t(tx, 204, "C(3, 2) = 6 ÷ 2! = 3", "ft", "start", col=ACC)
    return s + "</svg>"

def pairwise_tests():
    pairs = [("Browser–OS", ["AJ", "AK", "BJ", "BK"]), ("Browser–Content", ["AY", "AZ", "BY", "BZ"]), ("OS–Content", ["JY", "JZ", "KY", "KZ"])]
    tests = ["AJY", "AKZ", "BJZ", "BKY"]
    W, x0, cw, gap, y0, rh = 680, 104, 44, 18, 70, 34
    H = y0 + rh * 5 + 30
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Four tests cover each of the 12 pairs exactly once">'
    cols = []
    x = x0
    for g, ps in pairs:
        s += _t(x + 2 * cw, 18, g, "fl")
        s += f'<line x1="{x + 4}" y1="32" x2="{x + 4 * cw - 4}" y2="32" stroke="{HAIR}" stroke-width="1.2"/>'
        for p_ in ps:
            cols.append((x + cw / 2, p_)); s += _t(x + cw / 2, 50, p_, "ft", col=INK, b=True); x += cw
        x += gap
    for r, t in enumerate(tests):
        y = y0 + r * rh
        s += _box(10, y + 4, 78, rh - 8, _tint(ACC, 14), ACC, 8, 1.2) + _t(49, y + rh / 2, "-".join(t), "ft", col=INK, b=True)
        for cx, p_ in cols:
            hit = all(ch in t for ch in p_)
            s += f'<circle cx="{cx:.1f}" cy="{y + rh / 2:.1f}" r="{8 if hit else 2.5}" fill="{ACC if hit else HAIR}"/>'
    y = y0 + 4 * rh
    s += f'<line x1="{x0}" y1="{y + 4}" x2="{x - gap}" y2="{y + 4}" stroke="{HAIR}" stroke-width="1"/>'
    s += _t(49, y + rh / 2 + 4, "covered", "ft", col=INK)
    for cx, _ in cols: s += _t(cx, y + rh / 2 + 4, "1×", "ft", col=OK, b=True)
    s += _t(W / 2, H - 10, "each row (test) hits 3 pairs, one per group; each column (pair) is hit exactly once", "ft")
    return s + "</svg>"

def min_grid():
    W, H = 680, 250
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="The 4 by 3 grid of device and browser value pairs; each test fills one cell, so at least 12 tests">'
    dev = ["Laptop", "Tablet", "Phone", "Desktop"]; br = ["Chrome", "Safari", "Edge"]
    x0, y0, cw, ch = 150, 50, 92, 40
    s += _t(x0 + 1.5 * cw, 16, "Browser · 3 levels", "fl") + _t(x0 - 12, 36, "Device · 4 levels", "fl", "end")
    for j, b in enumerate(br): s += _t(x0 + j * cw + cw / 2, 36, b, "ft", col=INK)
    n = 1
    for i, d in enumerate(dev):
        s += _t(x0 - 12, y0 + i * ch + ch / 2, d, "ft", "end", col=INK)
        for j in range(3):
            x, y = x0 + j * cw + 3, y0 + i * ch + 3
            on = n == 1
            s += _box(x, y, cw - 6, ch - 6, _tint(ACC, 22) if on else _tint(BLUE, 9), ACC if on else HAIR, 8, 1.3)
            s += _t(x + cw / 2 - 3, y + ch / 2 - 3, f"test {n}", "ft", col=INK if on else None, b=on); n += 1
    tx = 455
    s += _t(tx, 70, "One test sets one device", "ft", "start", col=INK, b=True)
    s += _t(tx, 90, "and one browser, so it", "ft", "start")
    s += _t(tx, 110, "fills exactly one cell.", "ft", "start")
    s += _t(tx, 146, "12 cells → at least 12 tests.", "ft", "start", col=ACC, b=True)
    s += _t(tx, 176, "Smaller factor pairs have", "ft", "start")
    s += _t(tx, 196, "smaller grids, so the two", "ft", "start")
    s += _t(tx, 216, "largest set the minimum.", "ft", "start")
    return s + "</svg>"

def doe_terms():
    W, H = 680, 250
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Factors with levels go into the system; each run gives one value of the response; repeating a setting is replication">'
    def card(x, y, w, h, title, sub, c):
        return _box(x, y, w, h, _tint(c, 12), c, 12, 1.4) + _t(x + 14, y + 20, title, "fl", "start") + _t(x + 14, y + 42, sub, "ft", "start")
    s += card(10, 14, 200, 58, "Factor A: memory", "levels: 32, 64, 128 MB", BLUE)
    s += card(10, 86, 200, 58, "Factor B: cache", "levels: on, off", BLUE)
    s += card(258, 44, 190, 70, "System under test", "one run = one setting", MID)
    s += card(494, 50, 176, 58, "Response variable", "execution time (s)", OK)
    s += f'<line x1="212" y1="43" x2="254" y2="70" stroke="{MID}" stroke-width="1.4" marker-end="url(#arr)"/>'
    s += f'<line x1="212" y1="115" x2="254" y2="90" stroke="{MID}" stroke-width="1.4" marker-end="url(#arr)"/>'
    s += f'<line x1="450" y1="79" x2="490" y2="79" stroke="{MID}" stroke-width="1.4" marker-end="url(#arr)"/>'
    s += _box(10, 166, 660, 70, "none", HAIR, 12, 1.2, "4 4")
    s += _t(26, 186, "Replication: the same setting (64 MB, cache on) run 3 times", "fl", "start")
    for k, v in enumerate(["0.25 s", "0.28 s", "0.26 s"]):
        s += _box(26 + k * 92, 202, 80, 24, _tint(OK, 14), OK, 7, 1.2) + _t(66 + k * 92, 214, v, "ft", col=INK)
    s += _t(310, 214, "→  nothing changed, so the spread is pure noise:", "ft", "start")
    s += _t(310, 230, "the experimental error (SSE)", "ft", "start", col=ACC, b=True)
    s += _t(340, 152, "3 × 2 = 6 settings; with 3 replications, 18 runs", "ft")
    return s + "</svg>"

def confound_table():
    import itertools as it
    rows = [(a, b, c) for a, b, c in it.product([-1, 1], repeat=3)]
    heads = ["A", "B", "C", "AB", "AC", "BC", "ABC"]
    W, x0, cw, y0, rh = 680, 70, 70, 58, 24
    H = y0 + rh * 8 + 46
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Sign table of a 2^3 design; factor D is placed in the ABC column, so D and ABC are confounded">'
    hx = x0 + 6 * cw
    s += _box(hx + 4, 8, cw - 8, y0 + rh * 8 - 2, _tint(ACC, 14), ACC, 10, 1.4)
    for j, h in enumerate(heads):
        s += _t(x0 + j * cw + cw / 2, 22, h, "fl" if j < 6 else "fl", col=ACC if j == 6 else None)
    s += _t(hx + cw / 2, 40, "= D", "ft", col=ACC, b=True)
    s += _t(32, 22, "run", "ft")
    for i, (a, b, c) in enumerate(rows):
        y = y0 + i * rh + rh / 2
        s += _t(32, y, str(i + 1), "ft")
        vals = [a, b, c, a * b, a * c, b * c, a * b * c]
        for j, v in enumerate(vals):
            s += _t(x0 + j * cw + cw / 2, y, "+1" if v > 0 else "−1", "ft", col=INK if j < 3 or j == 6 else None, b=(j == 6))
    y = y0 + rh * 8 + 20
    s += _t(x0, y, "8 runs, 4 factors: D takes the ABC column. Any effect read from it is ABC + D together,", "ft", "start")
    s += _t(x0, y + 18, "so the design cannot tell them apart. That is confounding, written ABC = D.", "ft", "start", col=ACC, b=True)
    return s + "</svg>"

def _pair(a, b): return '<div class="figs2">' + a + b + '</div>'
def _ttl(p, t, good):
    mark = "✓" if good else "✗"; col = OK if good else ACC
    p.add(f'<text x="{p.W/2:.0f}" y="16" text-anchor="middle" class="fl"><tspan style="fill:{col}">{mark}</tspan> {t}</text>')

def chart_labels():
    def mini(good):
        p = P(310, 220, 0, 10, 0, 10, pad=(44, 14, 28, 40))
        p.curve(lambda x: 1 + 0.08 * x * x, 0, 10, col=ACC, w=2.2).curve(lambda x: 0.8 + 0.45 * x, 0, 10, col=BLUE, w=2.2, dash="" if good else "5 4")
        p.axes(xt=[0, 5, 10], yt=[0, 5, 10], xl="arrival rate (jobs/s)" if good else "λ", yl="response time (s)" if good else "R")
        if good:
            p.text(9.6, 9.1, "System A", anchor="end", col=ACC, dy=-4).text(9.6, 5.3, "System B", anchor="end", col=BLUE, dy=14)
        else:
            p.add(f'<rect x="58" y="38" width="64" height="38" rx="4" fill="var(--card)" stroke="{HAIR}"/>'
                  f'<line x1="64" y1="50" x2="80" y2="50" stroke="{ACC}" stroke-width="2"/><text x="86" y="54" class="ft">S₁</text>'
                  f'<line x1="64" y1="66" x2="80" y2="66" stroke="{BLUE}" stroke-width="2" stroke-dasharray="5 4"/><text x="86" y="70" class="ft">S₂</text>')
        _ttl(p, "names and units, labels on the lines" if good else "symbols, legend box", good)
        return p.svg("labelled chart" if good else "chart with symbols and a legend")
    return _pair(mini(False), mini(True))

def chart_ink():
    def mini(good):
        p = P(310, 220, 0, 6, 0, 10, pad=(38, 14, 28, 40))
        if not good:
            for gx in range(0, 61):
                x = p.X(gx / 10); p.add(f'<line x1="{x:.1f}" y1="{p.t}" x2="{x:.1f}" y2="{p.Y(0):.1f}" stroke="{HAIR}" stroke-width="0.6"/>')
            for gy in range(0, 21):
                y = p.Y(gy / 2); p.add(f'<line x1="{p.l}" y1="{y:.1f}" x2="{p.W - p.r}" y2="{y:.1f}" stroke="{HAIR}" stroke-width="0.6"/>')
        p.pts([(1, 2.1), (2, 3.6), (3, 5.2), (4, 6.1), (5, 7.9)], col=ACC)
        p.axes(xt=[1, 2, 3, 4, 5], yt=[0, 5, 10])
        _ttl(p, "axes and ticks are enough" if good else "dense grid hides the data", good)
        return p.svg("clean chart" if good else "chart with a dense grid")
    return _pair(mini(False), mini(True))

def chart_line_vs_column():
    cats = ["Intel", "AMD", "ARM"]; vals = [7.5, 5.2, 8.6]
    def mini(good):
        p = P(310, 220, 0, 3, 0, 10, pad=(38, 14, 28, 40))
        if good:
            for i, v in enumerate(vals): p.rect(i + 0.25, 0, i + 0.75, v, "var(--red-soft)", stroke=ACC, rx=3)
        else:
            p.curve(lambda x: vals[0] + (vals[1] - vals[0]) * (x - 0.5) if x < 1.5 else vals[1] + (vals[2] - vals[1]) * (x - 1.5), 0.5, 2.5, col=ACC, w=2.2, n=2)
            p.pts([(i + 0.5, v) for i, v in enumerate(vals)], col=ACC)
            p.text(1.0, 3.2, "halfway Intel–AMD?", col=MID)
        for i, c in enumerate(cats): p.add(f'<text x="{p.X(i + 0.5):.1f}" y="{p.Y(0) + 18:.1f}" text-anchor="middle" class="ft">{c}</text>')
        p.axes(yt=[0, 5, 10])
        _ttl(p, "columns for categories" if good else "a line implies values in between", good)
        return p.svg("column chart of three CPUs" if good else "line chart joining three CPUs")
    return _pair(mini(False), mini(True))

def chart_scale_range():
    def mini(y1, good, title):
        p = P(310, 220 if good else 150, 0, 10, 0, y1, pad=(44, 14, 28, 26))
        p.curve(lambda x: 2600 + 0.1 * x * x, 0, 10, col=ACC, w=2.2).curve(lambda x: 2600 + 0.08 * x * x, 0, 10, col=MID, dash="6 5")
        p.axes(yt=[0, y1], yfmt=lambda v: f"{v:g}")
        _ttl(p, title, good)
        return p.svg(title)
    return _pair(mini(5200, False, "axis to 5200, flat shape: hides the change"), mini(2700, True, "0 to just above the data, tall (¾ rule)"))

def chart_hist_cells():
    counts = [2, 4, 11, 6, 3, 3]
    def mini(wide):
        p = P(310, 220, 0, 12, 0, 18, pad=(38, 14, 28, 40))
        bins = [(0, 6, sum(counts[:3])), (6, 12, sum(counts[3:]))] if wide else [(2 * i, 2 * i + 2, c) for i, c in enumerate(counts)]
        for a, b, c in bins: p.rect(a + 0.08, 0, b - 0.08, c, "var(--red-soft)", stroke=ACC, rx=2)
        p.axes(xt=[0, 2, 4, 6, 8, 10, 12] if not wide else [0, 6, 12], yt=[0, 9, 18], xl="response time")
        _ttl(p, "cells of 6: the shape is gone" if wide else "cells of 2: peak and tail visible", not wide)
        return p.svg("histogram with wide cells" if wide else "histogram with narrow cells")
    return _pair(mini(True), mini(False))

def chart_broken_scale():
    sys_ = "ABCDEF"; vals = [10, 12, 9, 11, 10, 9]
    def mini(broken):
        y0 = 8.6 if broken else 0
        p = P(310, 220, 0, 6, y0, 12.5, pad=(38, 14, 28, 40))
        for i, v in enumerate(vals): p.rect(i + 0.18, y0, i + 0.82, v, "var(--red-soft)", stroke=ACC, rx=2)
        for i, c in enumerate(sys_): p.add(f'<text x="{p.X(i + 0.5):.1f}" y="{p.Y(y0) + 18:.1f}" text-anchor="middle" class="ft">{c}</text>')
        p.axes(yt=[9, 10, 11, 12] if broken else [0, 4, 8, 12])
        if broken:
            yb = p.Y(y0) - 6; p.add(f'<path d="M{p.l - 8},{yb + 4} l8,-6 l8,6" fill="none" stroke="{MID}"/>')
        _ttl(p, "broken axis: B looks 4× C" if broken else "axis from 0: all within 30%", not broken)
        return p.svg("column chart with a broken scale" if broken else "column chart from zero")
    return _pair(mini(True), mini(False))

def chart_double_whammy():
    def mini(good):
        p = P(310, 220, 0, 10, 0, 10, pad=(38, 14, 28, 40))
        p.curve(lambda x: 0.6 + 0.008 * x ** 3, 0, 10, col=ACC, w=2.2).text(9.7, 8.6, "response time", anchor="end", col=ACC, dy=-4)
        if not good:
            p.curve(lambda x: 9 - 0.75 * x, 0, 10, col=BLUE, w=2.2, dash="5 4").text(0.4, 8.6, "throughput", anchor="start", col=BLUE, dy=-6)
        p.axes(xt=[0, 5, 10], xl="number of users")
        _ttl(p, "one metric, one axis" if good else "two linked metrics: one problem shown twice", good)
        return p.svg("single metric" if good else "double-whammy chart")
    return _pair(mini(False), mini(True))

def chart_two_y():
    def mini(good):
        p = P(310, 220, 0, 10, 0, 10, pad=(38, 34, 28, 40))
        if good:
            for b, c, lab in ((2.0, ACC, "System A"), (3.2, BLUE, "System B"), (4.6, AMB, "System C")):
                p.curve(lambda x, b=b: b + 0.45 * x, 0, 10, col=c, w=2.2).text(9.7, b + 4.5, lab, anchor="end", col=c, dy=-6)
            p.axes(xt=[0, 5, 10], yt=[0, 5, 10], xl="load", yl="time (s)")
        else:
            p.curve(lambda x: 1 + 0.8 * x, 0, 10, col=ACC, w=2.2).curve(lambda x: 9 - 0.5 * x, 0, 10, col=BLUE, w=2.2, dash="5 4").curve(lambda x: 3 + 0.3 * x, 0, 10, col=AMB, w=2.2, dash="2 3")
            p.axes(xt=[0, 5, 10], yt=[0, 5, 10], yfmt=lambda v: f"{v}s", xl="load")
            for v, t in ((0, "0"), (5, "250"), (10, "500")):
                p.add(f'<text x="{p.W - p.r + 6}" y="{p.Y(v) + 4:.1f}" class="ft" style="fill:{BLUE}">{t}</text>')
            p.add(f'<line x1="{p.W - p.r}" y1="{p.t}" x2="{p.W - p.r}" y2="{p.Y(0):.1f}" stroke="{BLUE}"/>')
        _ttl(p, "one y variable, same unit" if good else "three y variables, which axis is which?", good)
        return p.svg("one variable per chart" if good else "three y variables on one chart")
    return _pair(mini(False), mini(True))

def contrast_boxes():
    W, H = 680, 250
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Contrasts as plus and minus boxes: A, B and AB from four sums">'
    sums = [("both high", 20), ("A high, B low", 12), ("A low, B high", 8), ("both low", 4)]
    signs = {"A": "++--", "B": "+-+-", "AB": "+--+"}
    x0, cw, y0, rh = 104, 108, 48, 40
    for j, (lab, v) in enumerate(sums):
        s += _t(x0 + j * cw + cw / 2, 18, lab, "ft") + _t(x0 + j * cw + cw / 2, 34, f"sum = {v}", "ft", col=INK, b=True)
    for i, (eff, sg) in enumerate(signs.items()):
        y = y0 + i * rh
        s += _t(52, y + rh / 2, eff, "fl")
        pos = sum(v for (l, v), c in zip(sums, sg) if c == "+"); neg = sum(v for (l, v), c in zip(sums, sg) if c == "-")
        for j, c in enumerate(sg):
            col = ACC if c == "+" else BLUE
            s += _box(x0 + j * cw + 6, y + 5, cw - 12, rh - 10, _tint(col, 16), col, 8, 1.2) + _t(x0 + j * cw + cw / 2, y + rh / 2, c, "fl", col=col)
        s += _t(x0 + 4 * cw + 14, y + rh / 2, f"{pos} − {neg} = {pos - neg}", "ft", "start", col=INK, b=True)
    s += _t(W / 2, H - 24, "add the + boxes, subtract the − boxes; AB is + where A and B are the same", "ft")
    s += _t(W / 2, H - 8, "AB = gain from A when B is high (20 − 8 = 12) − gain when B is low (12 − 4 = 8) = 4", "ft", col=ACC)
    return s + "</svg>"

def effect_vs_noise():
    rows = [("A = 1", [(0.25, 0.28), (0.21, 0.19), (0.15, 0.11)]), ("A = 4", [(1.50, 1.61), (1.45, 1.32), (0.70, 0.68)])]
    p = P(640, 250, 0, 3, 0, 1.8, pad=(70, 175, 26, 40))
    cols = [ACC, BLUE]
    for k, (lab, cells) in enumerate(rows):
        for j, (a, b) in enumerate(cells):
            x = j + 0.5 + (k - 0.5) * 0.16
            p.line(x, a, x, b, col=cols[k], w=6).pts([(x, a), (x, b)], col=cols[k], r=3.2)
        p.curve(lambda t, c=cells: (lambda i: ((c[min(i,2)][0]+c[min(i,2)][1])/2) + (((c[min(i+1,2)][0]+c[min(i+1,2)][1])/2) - ((c[min(i,2)][0]+c[min(i,2)][1])/2)) * (t - 0.5 - i))(int(min(max(t - 0.5, 0), 1.999))), 0.5, 2.5, col=cols[k], w=1.4, dash="4 4", n=40)
        p.add(f'<text x="{p.X(2.62):.1f}" y="{p.Y((cells[2][0]+cells[2][1])/2) + 4:.1f}" class="fl" style="fill:{cols[k]}">{lab}</text>')
    for j, m in enumerate(["32 MB", "64 MB", "128 MB"]):
        p.add(f'<text x="{p.X(j + 0.5):.1f}" y="{p.Y(0) + 18:.1f}" text-anchor="middle" class="ft">{m}</text>')
    p.axes(yt=[0, 0.5, 1, 1.5], yfmt=lambda v: f"{v:g} s", xl="memory")
    tx = 482
    p.add(f'<text x="{tx}" y="60" class="fl">thick bar</text><text x="{tx}" y="78" class="ft">= run 1 vs run 2</text><text x="{tx}" y="94" class="ft">(noise, ≈ 0.05 s)</text>')
    p.add(f'<text x="{tx}" y="132" class="fl">dashed slope</text><text x="{tx}" y="150" class="ft">= effect of memory</text><text x="{tx}" y="166" class="ft">A = 1: −0.13 s</text><text x="{tx}" y="182" class="ft" style="fill:{BLUE}">A = 4: −0.87 s</text>')
    p.add(f'<text x="{tx}" y="214" class="ft" style="fill:{ACC}">effects ≫ noise: real</text>')
    return p.svg("Run-to-run noise compared with the effect of memory at two levels of multiprogramming")

def regions_margin():
    W, H = 680, 330
    X = lambda v: 60 + (v - 9) * 80
    s = f'<svg viewBox="0 0 {W} {H}" class="gsvg" role="img" aria-label="Keep and reject regions around mu0 and the CI around x-bar, for a narrow and a wide margin">'
    rows = [(1.15, "narrow (± 1.15): x̄ in a reject region, μ₀ outside the CI → reject", ACC),
            (2.0, "wide (± 2.0): x̄ in the keep region, μ₀ inside the CI → don't reject", BLUE)]
    for r, (m, cap, col) in enumerate(rows):
        y = 40 + r * 158
        lo, hi = 12 - m, 12 + m
        s += _box(X(9), y, X(lo) - X(9), 30, _tint(ACC, 18), "none", 4, 0)
        s += _box(X(lo), y, X(hi) - X(lo), 30, _tint(OK, 20), "none", 0, 0)
        s += _box(X(hi), y, X(16) - X(hi), 30, _tint(ACC, 18), "none", 4, 0)
        s += _t((X(9) + X(lo)) / 2, y + 15, "reject", "ft") + _t(X(12), y + 15, "keep H0", "ft") + _t((X(hi) + X(16)) / 2, y + 15, "reject", "ft")
        s += _t(X(lo), y + 42, f"{lo:g}", "ft") + _t(X(hi), y + 42, f"{hi:g}", "ft")
        s += f'<line x1="{X(12):.1f}" y1="{y + 30}" x2="{X(12):.1f}" y2="{y + 80}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="4 4"/>'
        cy = y + 66; a, b = 13.5 - m, min(13.5 + m, 16)
        s += f'<line x1="{X(a):.1f}" y1="{cy}" x2="{X(b):.1f}" y2="{cy}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
        s += f'<circle cx="{X(13.5):.1f}" cy="{cy}" r="6" fill="{col}"/>'
        s += _t(X(a) - 8, cy, "CI", "ft", "end", col=col, b=True)
        s += _t(X(13.5), cy + 18, "x̄ = 13.5", "ft", col=col)
        s += _t(X(12), y - 12, "μ₀ = 12 (keep region = μ₀ ± margin)", "ft")
        s += _t(W / 2, y + 110, cap, "ft", col=INK)
    return s + "</svg>"

FIGS = {k: v for k, v in globals().items() if callable(v) and k not in ("P", "npdf", "tpdf", "ci_case_plot") and not k.startswith("_")}
