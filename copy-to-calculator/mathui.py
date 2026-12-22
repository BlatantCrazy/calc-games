# MATHUI (fx-CG100 and PC): draws Calc Chat's maths like a textbook: a square-root sign over its number, raised powers,
# a times cross, the plus-minus sign, pi, short fractions stacked, nroot(n,x) and logb(b,x). chatui.py (calculator) and chat_pc.py (PC) load it;
# chatui.py also builds token lists itself for the line being typed, with empty boxes (box) and the cursor (cur).
# lay(s, z, W, M) lays out a line in font z (W(text, font): its width; M[font]: (rows above the ink, ink height));
# draw(B, x, y, ...) draws it with y the row under the ink. Without this file, the chat shows maths as plain text.
def _dig(c): return "0" <= c <= "9"
def _let(c): return "a" <= c <= "z" or "A" <= c <= "Z" or c > "~"  # (accented letters too: pi\xf1a is not pi)
def _tok(s, i, top):  # s from i as a list of [kind, ...]: n number, w word, g (group), c character, pm, pi
    L, n = [], len(s)
    while i < n:
        c = s[i]
        if c == ")" and not top: return L, i + 1
        if c == "(":
            G, j = _tok(s, i + 1, 0)
            if j: L.append(["g", G]); i = j; continue
        if s[i:i + 3] == "+/-": L.append(["pm"]); i += 3; continue
        if _dig(c) or c == "." and i + 1 < n and _dig(s[i + 1]):
            j = i + 1
            while j < n and (_dig(s[j]) or s[j] == "." and j + 1 < n and _dig(s[j + 1])): j += 1
            L.append(["n", s[i:j]]); i = j; continue
        if _let(c):
            j = i + 1
            while j < n and _let(s[j]): j += 1
            w = s[i:j]
            if w[:4] in ("sqrt", "cbrt"): j = i + 4; w = w[:4]  # sqrt13, sqrtx: the rest is what's under it
            L.append(["pi"] if w == "pi" else ["w", w]); i = j; continue
        L.append(["c", c]); i += 1
    return L, (i if top else 0)
def _k(L, i, *K):  # L[i]'s kind if it's one of K
    return i >= 0 and i < len(L) and L[i][0] in K and L[i][0]
def _one(N): return N[0] != "w" or len(N[1]) == 1  # a number, group, root ... or a single letter
def _num(N): return N[0] in ("n", "r") or N[0] == "g" and [1 for M in N[1] if M[0] == "n"]
def _in(N): return N[1] if N[0] == "g" else [N]  # what's in a group (without its brackets), or N itself
STOP = ("is", "and", "or", "to", "in", "of", "the", "as", "at", "for", "be", "was", "if", "so", "then", "it", "where", "when", "let", "find", "solve", "plot", "against", "with",
        "what", "an", "by", "on", "from", "than", "into", "equals", "are", "has", "have", "not", "no", "we", "you", "about", "like", "eg", "axis", "coordinate", "value",
        "values", "direction", "squared", "cubed", "times", "means", "gives", "makes", "x", "y")  # words either side of an x that make it a letter, not times
def _wd(T): return T and T[0] == "w" and len(T[1]) > 1 and T[1].lower() not in STOP  # a word that can be multiplied (mass x acceleration)
def _fix(L, F):  # the maths in a token list: roots, powers, times signs, then fractions; F[0]: set when there's any
    for N in L:
        if N[0] == "g": _fix(N[1], F)
        if N[0] in ("pm", "pi"): F[0] = 1
    i = 0
    while i < len(L):  # sqrt2, sqrt 16, sqrt(2), cbrt 27
        N = L[i]
        if N[0] == "w" and N[1] in ("sqrt", "cbrt"):
            j = i + 2 if _k(L, i + 1, "c") and L[i + 1][1] == " " else i + 1
            if _k(L, j, "n", "g", "w", "pi") and _one(L[j]):
                L[i:j + 1] = [["r", _in(L[j]), N[1] == "cbrt"]]; F[0] = 1
        if N[0] == "w" and N[1] in ("nroot", "logb") and _k(L, i + 1, "g"):  # nroot(4,5): a root with a 4 on it; logb(2,8): log with a small 2 under
            G = L[i + 1][1]; j = [k for k in range(len(G)) if G[k] == ["c", ","]]
            if j: A, B = G[:j[0]], G[j[0] + 1:]; L[i:i + 2] = [["r", B, A] if N[1] == "nroot" else ["lb", A, B]]; F[0] = 1
        i += 1
    i = 0
    while i < len(L):  # x^2, 10^-3, x^(n+1)
        if L[i] == ["c", "^"]:
            if _k(L, i + 1, "n", "g", "w", "pi", "r"): L[i:i + 2] = [["^", _in(L[i + 1])]]; F[0] = 1
            elif L[i + 1:i + 2] == [["c", "-"]] and _k(L, i + 2, "n", "w"): L[i:i + 3] = [["^", L[i + 1:i + 3]]]; F[0] = 1
        i += 1
    for i in range(len(L)):  # 3 x 4, 1/2 x m, f x lambda, mass x acceleration, 4.5x10^4, and at a wrapped line's end or start (not: where x is, x = 3, 2x+1)
        if L[i] == ["w", "x"]:
            P = L[i - 2] if i > 1 and L[i - 1] == ["c", " "] else None  # the terms either side, with a space between
            N = L[i + 2] if i + 2 < len(L) and L[i + 1] == ["c", " "] else None
            p = P and (P[0] in ("n", "g", "^", "r", "pi", "f") or P[0] == "w" and len(P[1]) == 1 or P == ["c", ")"])  # maths
            n = N and (N[0] in ("n", "g", "r", "pi", "f") or N[0] == "w" and (len(N[1]) == 1 or N[1] == "lambda"))
            ok = (p or _wd(P)) and (n or _wd(N)) or p and i == len(L) - 1 or n and i == 0 or i and _k(L, i - 1, "n") and _k(L, i + 1, "n")
            if ok: L[i] = ["x"]; F[0] = 1
    i = 1
    while i < len(L) - 1:  # 11/12, 1/x, (5 +/- sqrt13)/2 (not: m/s, km/h, 1/2/3)
        P, N = L[i - 1], L[i + 1]
        if L[i] == ["c", "/"] and _k(L, i - 1, "n", "g", "r", "w", "pi") and _k(L, i + 1, "n", "g", "r", "w", "pi") and _one(P) and _one(N) and (_num(P) or _num(N)) \
                and L[i - 2:i - 1] != [["c", "/"]] and not _k(L, i + 2, "^") and L[i + 2:i + 3] != [["c", "/"]] and not _k(L, i - 2, "w", "n"):
            L[i - 1:i + 2] = [["f", _in(P), _in(N), P, N]]; F[0] = 1
        i += 1
    return L
def _sz(M, z, k=4):  # the next smaller font: the biggest one at most 4/5 as tall (or the smallest)
    h, b = M[z][1], None
    for y in M:
        if M[y][1] * 5 <= h * k and (not b or M[y][1] > M[b][1]): b = y
    return b or min(M, key=lambda y: M[y][1])
class _B:  # a box: width w, ascent a and descent d (rows above and below its baseline), items: ("s", x, y, text, font) or ("l", x0, y0, x1, y1)
    def __init__(s): s.w = s.a = s.d = 0; s.I = []
    def put(s, b, x, y):  # box b with its baseline y rows below this one's and x from its left
        s.I += [(t[0], t[1] + x, t[2] + y, t[3], t[4]) if t[0] == "s" else ("l", t[1] + x, t[2] + y, t[3] + x, t[4] + y) for t in b.I]
        s.w, s.a, s.d = max(s.w, x + b.w), max(s.a, b.a - y), max(s.d, b.d + y)
    def ln(s, x0, y0, x1, y1, th=1):  # a line (th 2: two side by side, for bold strokes)
        s.I.append(("l", x0, y0, x1, y1))
        if th > 1: s.I.append(("l", x0 + 1, y0, x1 + 1, y1) if abs(y1 - y0) > abs(x1 - x0) else ("l", x0, y0 - 1, x1, y1 - 1))
def _row(L, z, W, M, th, fr):  # the box of a token list in font z (fr: stack fractions)
    B, t, x0 = _B(), [""], [0]
    t0, ih = M[z]
    def flush():
        if t[0]:
            s, w = t[0], W(t[0], z); B.I.append(("s", x0[0], -ih - t0, s, z)); B.w, B.a = x0[0] + w, max(B.a, ih)
            if [1 for c in s if c in "gjpqy(),;[]|"]: B.d = max(B.d, ih // 4 + 1)
            x0[0] += w; t[0] = ""
    for N in L:
        k = N[0]
        if k in ("n", "w", "c"): t[0] += N[1]; continue
        if k == "g": t[0] += "("; L2 = N[1] + [["c", ")"]]
        elif k == "f" and not fr: L2 = [N[3], ["c", "/"], N[4]]
        else: L2 = None
        if L2:  # a group or (not stacked) a fraction: its parts in line
            flush(); b = _row(L2, z, W, M, th, fr); B.put(b, x0[0], 0); x0[0] += b.w; continue
        flush(); b, w0 = _B(), W(" ", z)
        if k == "x":  # times: a cross as wide as an x
            r = max(2, ih * 3 // 10); w = max(W("x", z), 2 * r + 3); c, m = w // 2, -(ih + 1) // 2
            b.ln(c - r, m - r, c + r, m + r); b.ln(c - r, m + r, c + r, m - r); b.w, b.a = w, ih
            if th > 1: b.ln(c - r + 1, m - r, c + r + 1, m + r); b.ln(c - r + 1, m + r, c + r + 1, m - r)
        elif k == "pm":  # plus-minus
            r = max(2, ih * 3 // 10); w = max(W("+", z), 2 * r + 3); c, m = w // 2, -(ih + 1) // 2 - 1
            b.ln(c - r, m, c + r, m, th); b.ln(c, m - r, c, m + r, th); b.ln(c - r, m + r + 2, c + r, m + r + 2, th); b.w, b.a = w, ih
        elif k == "pi":  # pi: a bar on two legs, as tall as a small letter
            w = max(W("n", z), ih * 3 // 4 + 1); h = ih * 7 // 10
            b.ln(0, -h, w - 2, -h, th); b.ln(w // 4, -h, w // 4, -1, th); b.ln(w * 2 // 3, -h, w * 2 // 3, -2, th); b.ln(w * 2 // 3 + 1, -1, w * 2 // 3 + 2, -1)
            b.w, b.a = w + 1, ih
        elif k == "^":  # a power: smaller, raised
            s = _row(N[1], _sz(M, z), W, M, th, fr); b.put(s, 0, -(ih + 1) // 2); b.w += 1
        elif k == "r":  # a root: tick, stroke up, and a bar over what's under it
            c = _row(N[1], z, W, M, th, fr); a = max(c.a, ih) + 2 + th - 1; m = ih // 2; u = ih // 4 + 2; v = u + max(2, a // 3)
            q, z3 = 0, _sz(M, _sz(M, z))
            if N[2]: i3 = _B(); i3.put(_row(N[2] if isinstance(N[2], list) else [["n", "3"]], z3, W, M, 1, 0), 0, 0); q = max(0, i3.w - u + 1); b.put(i3, 0, -m - 2)
            b.ln(q, -m + 1, q + 1, -m); b.ln(q + 1, -m, q + u, -1, th); b.ln(q + u + th - 1, -1, q + v, -a, 1); b.ln(q + v, -a, q + v + c.w + 2, -a)
            if th > 1: b.ln(q + v, -a + 1, q + v + c.w + 2, -a + 1)
            b.put(c, q + v + 2, 0); b.w += 2; b.a = max(b.a, a)
        elif k == "f":  # a fraction: smaller, stacked on a bar across the line's middle
            zs = _sz(M, z); n, d = _row(N[1], zs, W, M, th, fr), _row(N[2], zs, W, M, th, fr); wb = max(n.w, d.w) + 2; m = -(ih + 1) // 2
            b.put(n, 1 + (wb - n.w) // 2, m - 1 - n.d); b.put(d, 1 + (wb - d.w) // 2, m + 2 + d.a); b.ln(1, m, wb, m); b.w = wb + 2
        elif k == "lb":  # log to a base: log, the base smaller and lowered, then (what it's of)
            g = _row([["c", "log"]], z, W, M, th, fr); b.put(g, 0, 0); s = _row(N[1], _sz(M, z), W, M, th, fr); b.put(s, g.w, max(2, s.a // 2))
            b.put(_row([["g", N[2]]], z, W, M, th, fr), g.w + s.w + 1, 0)
        elif k == "cur": b.ln(0, -ih - 1, 0, 1); b.w, b.a = 1, ih + 1  # the cursor
        elif k == "box":  # an empty box to fill in (N[1]: with the cursor in it)
            w = max(4, ih * 2 // 3); b.ln(0, -ih, w, -ih); b.ln(0, 0, w, 0); b.ln(0, -ih, 0, 0); b.ln(w, -ih, w, 0); b.w, b.a, b.d = w + 2, ih + 1, 1
            if len(N) > 1: b.ln(2, -ih + 2, 2, -2)
        B.put(b, x0[0], 0); x0[0] += b.w
    flush(); B.w = x0[0]
    return B
def lay(s, z, W, M, th=1, mw=378, mh=99):  # the box of line s in font z, or None if it has no maths (or it won't fit mw wide)
    F = [0]; L = _fix(_tok(s, 0, 1)[0], F)
    if not F[0]: return None
    B = _row(L, z, W, M, th, 1)
    if B.a + B.d > mh or B.w > mw: B = _row(L, z, W, M, th, 0)  # too tall: fractions in line
    return B if B.w <= mw else None
def draw(B, x, y, c, ds, sp):  # draw box B with its left at x and baseline y, in colour c: ds(x, y, text, colour, font) draws text, sp(x, y, colour) a pixel
    for t in B.I:
        if t[0] == "s": ds(x + t[1], y + t[2], t[3], c, t[4]); continue
        a, b, e, f = t[1], t[2], t[3] - t[1], t[4] - t[2]; n = max(abs(e), abs(f))
        for k in range(n + 1): sp(x + a + _r(e, k, n), y + b + _r(f, k, n), c)
def _r(e, k, n): return 0 if not n else (e * k * 2 + n) // (2 * n) if e >= 0 else -((-e * k * 2 + n) // (2 * n))  # e * k / n, rounded
def fonts(zs):  # the calculator's fonts measured (when the home screen hasn't): W(text, font) and M[font], like lay() needs
    from casioplot import clear_screen, draw_string, get_pixel
    def ink(x, y): return sum(get_pixel(x, y)) < 600
    M, A, R = {}, {}, {}
    for z in zs:
        clear_screen(); draw_string(0, 0, "8", (0, 0, 0), z); x = 40
        while x and not [y for y in range(32) if ink(x, y)]: x -= 1  # the 8's last inked column
        t = [y for y in range(32) if [i for i in range(x + 1) if ink(i, y)]]; M[z], R[z], A[z] = (t[0], t[-1] - t[0] + 1), ([y for y in t if ink(x, y)][0], x), {}
    def W(s, z):  # a character's width: how far it pushes an 8 after it (measured the first time it's needed)
        a, (r, x), C = A[z], R[z], [1]
        for c in s:
            if c not in a:
                if C: clear_screen(); C = 0  # (a clear corner to measure in: the chat draws the screen again before it shows)
                draw_string(0, 0, c + "8", (0, 0, 0), z); i = 3 * x + 6
                while i > x and not ink(i, r): i -= 1
                a[c] = i - x; draw_string(0, 0, c + "8", (255, 255, 255), z)
        return sum([a[c] for c in s])
    return W, M
