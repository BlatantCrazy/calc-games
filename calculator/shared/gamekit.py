# GAMEKIT (fx-CG100): the code every game and the home screen share, so it's loaded (and compiled) once: sleep, the font
# measures (FM, AW, TL, taken once at the start: casioplot can't tell how wide text is), tw and rect. Copy it next to the games.
# A game loads it with from gamekit import *. Opened from the home screen, it's loaded already, so the game starts quicker.
from casioplot import *
try: import homekey as hub  # homekey.py: the home screen keeps the font measures there, so they're taken once
except ImportError: hub = None
def sleep(s):  # the calculator has no time module, so count instead: it loops ~115000 times a second (measured)
    for i in range(int(s * 115000)): pass
def _ink(x, y): return sum(get_pixel(x, y)) < 600
FM, AW, TL = hub.FONTS if hub and getattr(hub, "FONTS", 0) else ({}, {}, [])  # font -> (digit width, ink top, ink height, digit ink width); each character's width; solid characters for rect
def _measure(C=(40, 170, 60)):  # (in a function, so its working names don't spill into the games)
    for z in ("small", "medium", "large"):
        clear_screen(); draw_string(0, 0, "8", (0, 0, 0), z); x = 40
        while x and not [y for y in range(32) if _ink(x, y)]: x -= 1  # the 8's last inked column
        t = [y for y in range(32) if [i for i in range(x + 1) if _ink(i, y)]]; r, A = [y for y in t if _ink(x, y)][0], {}
        l = [i for i in range(x + 1) if [y for y in t if _ink(i, y)]][0]  # the 8's first inked column
        for c in [chr(i) for i in range(32, 127)]:  # c's width: how far it pushes an 8 drawn after it (row r has ink at its end)
            draw_string(0, 0, c + "8", (0, 0, 0), z); i = 3 * x + 6
            while i > x and not _ink(i, r): i -= 1
            A[c] = i - x; draw_string(0, 0, c + "8", (255, 255, 255), z)  # (drawn again in white to wipe it)
        AW[z], FM[z] = A, (A["8"], t[0], t[-1] - t[0] + 1, l + x + 1)
        for ch in "-_|":  # TL: a character whose ink is one solid block, so a string of them paints a strip in one go
            n = AW[z][ch]; clear_screen(); w = sum(get_pixel(383, 0)); set_pixel(383, 191, C); q = tuple(get_pixel(383, 191)); draw_string(0, 0, ch, C, z)
            P = [(x, y) for y in range(32) for x in range(n + 8) if sum(get_pixel(x, y)) != w]; X, Y = [p[0] for p in P], [p[1] for p in P]
            if P and len(P) == (max(X) - min(X) + 1) * (max(Y) - min(Y) + 1) and max(X) - min(X) < n and not [p for p in P if tuple(get_pixel(p[0], p[1])) != q]:
                L, t = max(X) - min(X) + 1, max(Y) - min(Y) + 1; O = list(range(0, n - L, L)) + [n - L]; k = (len(O) + 1) * 768 // t + 384 * min(Y)  # O: passes to cover gaps; k: cost
                TL.insert(0 if not TL or k < TL[0][8] else 9, (ch, z, min(X), n, min(Y), t, O, L, k))  # TL: each such character (char, font, ink left, width, ink top, rows, passes, ink width, cost), cheapest first
if not AW:
    _measure()
    if hub: hub.FONTS = (FM, AW, TL)  # the next game, and home.py, use them
def tw(s, z): A = AW[z]; return sum([A.get(c, A["M"]) for c in s])
def rect(x, y, w, h, c, px=0):  # fill: strips of whichever TL character needs the fewest draws, if that's well under the pixel count; pixels otherwise (or px: all)
    x, y, e, f = max(0, x), max(0, y), min(384, x + w), min(192, y + h); A, B = (e - x) * (f - y), 0
    for T in () if px or A < 21 else TL:  # T: (char, font, ink left, width, ink top, rows, passes, ink width, cost); d: draws it takes
        u, v = e - max(x, T[2]), f - max(y, T[4]); d = (v + T[5] - 1) // T[5] * (len(T[6]) * (u >= T[3]) + (u % T[3] + T[7] - 1) // T[7])
        if u >= T[7] and v >= T[5]:
            d *= 8  # (a draw costs about as much as 8 pixels)
            if T[4] > y: d += (T[4] - y) * (e - x)  # rows above its ink and columns left of it: pixels
            if T[2] > x: d += (T[2] - x) * (f - y)
            if not B or d < B[0]: B = (d, T)
    if B and B[0] < A:
        s, z, a, n, o, t, O, L, k = B[1]
        if a > x: rect(x, y, a - x, f - y, c); x = a  # a string can't start left of the screen
        if o > y: rect(x, y, e - x, o - y, c); y = o  # or above it
        m = (e - x) // n; D = [(x - a + d, s * m) for d in O if m] + [(max(i, x) - a, s) for i in range(e - L, x + m * n - L, -L)]  # whole strings, then the end (never left of x)
        for j in list(range(y, f - t, t)) + [f - t]: [draw_string(d, j - o, S, c, z) for d, S in D]
        return
    sp, r = set_pixel, range(x, e)  # a local name is faster to call
    for j in range(y, f):
        for i in r: sp(i, j, c)
