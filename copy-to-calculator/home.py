# HOME (fx-CG100) arrows: pick a game  OK/EXE: open it  DEL: quit  x: black screen. Copy it next to the games' calculator files.
try: from casioplot import *
except ImportError: print("home.py is for the calculator. On a PC run home_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the games call hub.go when HOME is pressed; it also keeps the font measures for the next run
except ImportError: hub = None
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL, taken here once and shared with the games), tw and rect
PACE = 0.13  # key-loop waits, as in the games
class Away(BaseException): pass  # HOME in a game: leaves it (it keeps its round, see SNAP in gameui.py)
AT = []  # where AC stopped Home ([game], or [None]: the home screen)
MODS = {}  # the games opened since Home started: module name -> module
def key():  # read the keys, noting a SHIFT press: AC soon after it is SHIFT+AC (OFF), so Home goes dark as it stops
    k = getkey()
    if hub: hub.SH = 250 if k == 31 else 0 if k else max(0, getattr(hub, "SH", 0) - 1)
    return k
def v5(v):  # a number in a save code: base 5 digits, where 0-4 mean more digits follow and the last one is 5-9 (0-4 take 1 digit, 5-29 two, 30-154 three...)
    v, n, b = max(0, int(v)), 1, 5
    while v >= b: v -= b; n += 1; b *= 5
    s = str(v % 5 + 5)
    for i in range(n - 1): v //= 5; s = str(v % 5) + s
    return s
def flat(v): return [x for e in v for x in flat(e)] if type(v) in (list, tuple) else [v]
def vals(m):  # game m's numbers to keep: the names in its SAVE, in order; an item like ("K", 0, 2) keeps only K[0] and K[2]
    V = []
    for n in m.SAVE: V += [getattr(m, n[0])[i] for i in n[1:]] if type(n) is tuple else flat(getattr(m, n))
    return V
DEF = {}  # each game's numbers as it starts (before the save file's): only numbers changed from these go in the code
def code():  # every game's scores and settings as one code of digits: version 2, per game a count and numbers (up to its last changed one), then a check
    G = []
    for e in APPS:
        m = MODS.get(e[1]); V = vals(m) if m and hasattr(m, "SAVE") else PEND.get(e[1], [])  # (a game not opened yet: what the save file said)
        d = DEF.get(e[1]) if m else None
        while d is not None and V and V[-1] == (d[len(V) - 1] if len(V) <= len(d) else 0): V = V[:-1]  # the same as it starts: left out
        G.append(v5(len(V)) + "".join([v5(v) for v in V]))
    while G and G[-1] == "5": G.pop()
    s = "2" + "".join(G); return s + "%02d" % (sum([(i % 7 + 1) * int(s[i]) for i in range(len(s))]) % 100)
OLD = {"pack": (0, 2), "bricks": (1, 4), "lander": (1, 3), "slide": (0, 2, 3), "snake": (0, 1, 2, 3, 5), "fall": (0, 2, 3, 4, 5, 6), "hop": (0, 2)}  # version 1 codes: the numbers still kept
def decode(s):  # a save code (spaces and anything else not a digit are left out) -> {module name: numbers}, or None if it's wrong
    s = "".join([c for c in str(s) if c in "0123456789"]); D, p = {}, [1]
    if len(s) < 3 or s[0] not in "12" or int(s[-2:]) != sum([(i % 7 + 1) * int(s[i]) for i in range(len(s) - 2)]) % 100: return None
    s, one = s[:-2], s[0] == "1"
    def rn():
        if one: d = int(s[p[0]]); v = int(s[p[0] + 1:p[0] + 1 + d] or "0"); p[0] += 1 + d; return v  # version 1: a length, then digits
        v, o, b = 0, 0, 1
        while True:
            d = int(s[p[0]]); p[0] += 1; v = v * 5 + d % 5
            if d > 4: return v + o
            b *= 5; o += b
    try:
        for e in APPS:
            if p[0] >= len(s): break
            D[e[1]] = V = [rn() for i in range(rn())]
            if one and e[1] in OLD: D[e[1]] = [V[i] for i in OLD[e[1]] if i < len(V)]  # (numbers version 2 doesn't keep: left out)
    except Exception: return None
    return D if p[0] == len(s) else None
def fill(m, V):  # put the saved numbers V back into game m's SAVE names (lists are filled in place); any left: as the game starts
    i = [0]
    def put(L, J=None):
        for j in range(len(L)) if J is None else J:
            if i[0] < len(V) and type(L[j]) is list: put(L[j])
            elif i[0] < len(V): L[j] = V[i[0]]; i[0] += 1
    for n in m.SAVE:
        v = getattr(m, n[0] if type(n) is tuple else n)
        if type(v) is list: put(v, n[1:] if type(n) is tuple else None)
        elif i[0] < len(V): setattr(m, n, V[i[0]]); i[0] += 1
    if "th" in m.SAVE and hasattr(m, "set_theme"): m.set_theme(m.th % len(m.THEMES))
PEND = None  # the save file's numbers for each game not opened yet (read when Home first starts)
def loadsave():  # homesave.py, typed in by the user: S="the code"; 1 if it's there but the code is wrong
    global PEND
    try: from homesave import S
    except Exception: PEND = {}; return 0  # (no file: a fresh start)
    PEND = decode(S); bad = PEND is None; PEND = PEND or {}; return bad
def keepcode():  # the save code screen (the SETTINGS key on the home screen): how to keep everything when you leave the Python app
    c = code(); g = [c[i:i + 5] for i in range(0, len(c), 5)]
    for z, n, h in (("medium", 6, 18), ("small", 8, 13)):  # big digits if the code fits
        L = [" ".join(g[i:i + n]) for i in range(0, len(g), n)]
        if len(L) * h <= 100: break
    clear_screen(); f = FM["small"]; ctext(W // 2, 4, "SAVE CODE", INK, "medium")
    T = ("Leaving the Python app (or opening the Editor) clears", "the scores. To keep them, in the Editor make a file", "homesave.py with this one line (spaces are fine):")
    for i in range(3): ctext(W // 2, 24 + 12 * i, T[i], INK, "small")
    y = 66; rbox(8, y - 6, W - 16, h * len(L) + 8, (230, 230, 236)); x = (W - tw('S="' + L[0] + '"', z)) // 2
    for i in range(len(L)): draw_string(x, y + h * i, ('S="' if i == 0 else '   ') + L[i] + ('"' if i == len(L) - 1 else ""), (30, 60, 160), z)
    ctext(W // 2, 172 - f[1], "Run home.py: it loads them. New bests: a new code.", INK, "small"); show_screen(); press(tuple(range(12, 96)))
def launch(e, paused=None):  # open game e (its first import only defines it: hub.go tells it not to run itself); 1: it's the paused game, so go back to it
    if e[1] == paused: return 1
    n = 0
    while n < 4: n = 0 if getkey() else n + 1  # wait till the key is let go, so a round carried on doesn't see it
    try:  # (imported once: after that it's at hand at once, with its scores and settings)
        if e[1] not in MODS:
            m = MODS[e[1]] = __import__(e[1])
            if hasattr(m, "SAVE"): DEF[e[1]] = vals(m)
            if e[1] in PEND and hasattr(m, "SAVE"): fill(m, PEND.pop(e[1]))  # its scores and settings from the save file
        MODS[e[1]].main()
    except MemoryError: note("Out of memory: leave Home and run it again"); sleep(3)  # games opened stay in memory
    except KeyboardInterrupt:  # AC: keep the round (as HOME does), then back to the Shell; resume() opens this game again
        m = MODS.get(e[1]); S = getattr(m, "SNAP", 0)
        if S and S[0]: m.KEPT[0], S[0] = S[0](), 0
        if S: m.AGAIN[:] = [0, 0]  # (it may have been drawing the screen again)
        AT[:] = AT or [e[1]]; raise
    if hub and hub.AC: hub.AC = 0; AT[:] = AT or [e[1]]; raise KeyboardInterrupt  # (Calc Chat catches AC itself, and says so here)
def suspend(m): raise Away(m)  # HOME pressed in game m (it has kept its round): out of it, to the home screen
def resume():  # Home, as AC left it: run home.py once, then after AC (or OFF) type R() in the Shell
    w = AT[:]; AT[:] = []
    first = PEND is None  # (the first start, not R() after AC)
    if first and loadsave(): clear_screen(); note("homesave.py: its code is wrong"); sleep(3)
    if hub: hub.go, hub.AC = suspend, 0  # HOME in a game calls suspend while Home runs
    try:
        if first: welcome()
        p, g = None, w[0] if w else None  # p: the game just left with HOME (DEL goes back to it); g: a game to open at once
        while True:
            try:
                main(p, g)
                if not p: break
                p, g = None, p
            except Away as a: p, g = a.args[0], None
    except KeyboardInterrupt:  # (every game keeps its scores and settings)
        if hub and getattr(hub, "SH", 0): rect(0, 0, W, H, (0, 0, 0)); show_screen()  # SHIFT+AC (OFF): dark at once, like off (Python can't turn the calculator off itself)
        print("Home stopped. To go back: type R() and press EXE"); print('Save code (homesave.py): S="' + code() + '"')
    finally:
        if hub: hub.go = None  # once Home has gone, HOME in a game does nothing
R = r = resume  # short to type in the Shell: R() (the VARIABLE menu can be empty after AC)
# ===================== home (same as PC) =====================
W, H, COLS, CW, RH = 384, 192, 4, 96, 64  # screen, grid columns, cell width and row height (3 rows fill the screen)
OK, BACK, KILL, WHITE, INK, SAVEK = (95, 24), (64, 22), 74, (255, 255, 255), (0, 0, 0), 21  # SAVEK: the SETTINGS key shows the save code
MOVE = {14: (0, -1), 34: (0, 1), 23: (-1, 0), 25: (1, 0)}  # arrows
NUM = (81, 82, 83, 71, 72, 73, 61, 62, 63, 91)  # the keys 1-9 and 0: open app 1-10 straight away
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # "rrggbb" -> (r, g, b)
def rbox(x, y, w, h, c):  # a box with rounded corners
    rect(x + 2, y, w - 4, h, c)
    for i, k in ((1, 1), (0, 2)): rect(x + i, y + k, 1, h - 2 * k, c); rect(x + w - 1 - i, y + k, 1, h - 2 * k, c)
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
# ---- icons: each draws its 36x28 picture with its top left at x, y, on the white screen (or the black box of the picked app) ----
def ic_pack(x, y):  # coloured blocks fitted into a 5x4 grid
    rect(x + 2, y + 1, 31, 25, hx("e6e6ee")); G = hx("8c8ca0")
    for c, r, w, h, k in ((0, 0, 1, 3, "3c78dc"), (1, 1, 1, 1, "3c78dc"), (0, 3, 3, 1, "f08c1e"), (1, 2, 1, 1, "f08c1e"), (3, 1, 2, 2, "e63c3c"), (4, 3, 1, 1, "28a08c")): rect(x + 2 + 6 * c, y + 1 + 6 * r, 6 * w, 6 * h, hx(k))
    for k in range(6): rect(x + 2 + 6 * k, y + 1, 1, 25, G); rect(x + 2, y + 1 + 6 * k, 31, 1, G) if k < 5 else 0  # grid lines
def ic_boom(x, y):  # a cannon on the left hill, the shell's dotted arc, a burst on the right hill
    G = hx("3caa50"); rect(x, y + 22, 14, 6, G); rect(x + 2, y + 19, 9, 3, G); rect(x + 23, y + 23, 13, 5, G); rect(x + 26, y + 21, 8, 2, G)  # hills
    C = hx("6e7d96"); rect(x + 4, y + 15, 6, 4, C); rect(x + 7, y + 13, 4, 3, C); rect(x + 9, y + 11, 4, 3, C)  # cannon
    for a, b in ((14, 7), (17, 4), (21, 3), (25, 4), (28, 7), (30, 11)): rect(x + a, y + b, 2, 2, hx("f08c1e"))  # shell arc
    R = hx("e63c3c"); rect(x + 26, y + 17, 10, 2, R); rect(x + 30, y + 13, 2, 8, R); rect(x + 28, y + 15, 6, 6, R); rect(x + 29, y + 16, 4, 4, hx("ffd23c"))  # burst
def ic_bricks(x, y):  # three rows of bricks (one knocked out), the ball and the paddle
    for i in range(12): rect(x + 2 + i % 4 * 8, y + 1 + i // 4 * 5, 7, 4, hx(("e63c3c", "f08c1e", "3c78dc")[i // 4])) if i != 9 else 0
    B = hx("8c8c9a"); rect(x + 22, y + 16, 2, 4, B); rect(x + 21, y + 17, 4, 2, B); rect(x + 10, y + 24, 16, 3, hx("28a0b4"))  # ball, paddle
def ic_chat(x, y):  # two speech bubbles, the front one with three dots
    O = hx("f08c1e"); rbox(x + 14, y + 10, 22, 14, O); rect(x + 28, y + 24, 4, 2, O); rect(x + 30, y + 26, 2, 2, O)
    B = hx("3c78dc"); rbox(x, y + 1, 26, 17, B); rect(x + 4, y + 18, 6, 2, B); rect(x + 4, y + 20, 4, 2, B); rect(x + 4, y + 22, 2, 2, B)
    for a in (5, 11, 17): rect(x + a, y + 8, 4, 4, WHITE)  # dots
def ic_chess(x, y):  # a knight
    K = hx("b4783c")
    for r, a, b in ((0, 11, 15), (1, 9, 17), (2, 7, 19), (3, 5, 21), (4, 3, 21), (5, 3, 21), (6, 5, 7), (6, 13, 21), (7, 11, 21), (8, 9, 21), (10, 9, 23)): rect(x + 6 + a - 3, y + 2 * r, b - a, 2 if r != 8 else 4, K)
    rect(x + 13, y + 6, 2, 2, WHITE); rect(x + 6, y + 24, 22, 4, hx("8c6e50"))  # eye, base
def ic_mines(x, y):  # Mine Finder: a 3x2 field (grey: hidden, pale: open) with a flag, a blue 1 and a mine gone off on red
    rect(x + 1, y + 1, 32, 25, hx("5a6478")); R, B, h, o = hx("e63c32"), hx("1e50dc"), hx("aab4c3"), hx("f0f3f8"); C = (h, o, h, o, R, h)
    for i in range(6): rect(x + 2 + i % 3 * 10, y + 2 + i // 3 * 12, 9, 11, C[i])  # the cells
    rect(x + 5, y + 3, 1, 8, INK); rect(x + 6, y + 3, 3, 4, R); rect(x + 9, y + 4, 1, 2, R); rect(x + 3, y + 10, 6, 2, INK); rect(x + 15, y + 4, 2, 7, B); rect(x + 14, y + 5, 1, 1, B); rect(x + 13, y + 10, 6, 1, B)  # flag, 1
    rect(x + 13, y + 17, 7, 5, INK); rect(x + 14, y + 16, 5, 7, INK); rect(x + 12, y + 19, 9, 1, INK); rect(x + 16, y + 15, 1, 9, INK); rect(x + 14, y + 17, 2, 2, WHITE)  # mine
def ic_lander(x, y):  # Moon Drop: a blue cabin on a gold descent stage, grey legs, a flame, and the landing pad below
    rbox(x + 12, y + 1, 12, 8, hx("3c78dc")); rect(x + 16, y + 3, 4, 3, hx("aadcff")); rect(x + 10, y + 9, 16, 5, hx("e6a01e"))  # cabin, window, stage
    G = hx("96a0af"); rect(x + 8, y + 12, 2, 4, G); rect(x + 6, y + 15, 2, 4, G); rect(x + 3, y + 19, 5, 1, G); rect(x + 26, y + 12, 2, 4, G); rect(x + 28, y + 15, 2, 4, G); rect(x + 28, y + 19, 5, 1, G)  # legs
    rect(x + 14, y + 14, 8, 3, hx("f05a28")); rect(x + 15, y + 17, 6, 2, hx("f0962d")); rect(x + 16, y + 19, 4, 2, hx("f5c832")); rect(x + 17, y + 21, 2, 1, hx("f5c832"))  # flame
    rect(x + 1, y + 24, 34, 3, G); rect(x + 1, y + 24, 4, 1, hx("e63c32")); rect(x + 31, y + 24, 4, 1, hx("e63c32"))  # pad and its lights
def ic_slide(x, y):  # Number Slide: 2, 4, 8, 16 tiles getting warmer, with pixel digits
    T = (hx("f5c832"), hx("f0962d"), hx("eb5a32"), hx("c8283c")); D = hx("50320f")
    for i in range(4): rbox(x + 1 + i % 2 * 17, y + 1 + i // 2 * 14, 15, 12, T[i])  # the tiles
    a, b = x + 6, y + 3; rect(a, b, 5, 1, D); rect(a + 3, b + 1, 2, 2, D); rect(a, b + 3, 5, 1, D); rect(a, b + 4, 2, 2, D); rect(a, b + 6, 5, 1, D)  # 2
    a = x + 23; rect(a, b, 2, 4, D); rect(a, b + 3, 5, 1, D); rect(a + 3, b, 2, 7, D); a, b = x + 6, y + 17; rect(a, b, 5, 7, WHITE); rect(a + 2, b + 1, 1, 2, T[2]); rect(a + 2, b + 4, 1, 2, T[2])  # 4, 8
    a = x + 21; rect(a, b, 2, 7, WHITE); rect(a + 3, b, 5, 7, WHITE); rect(a + 5, b + 1, 3, 2, T[3]); rect(a + 5, b + 4, 1, 2, T[3])  # 16
def ic_paddle(x, y):  # Paddle Ball: a blue and an orange paddle, a dashed centre line, a red ball with its trail
    G = hx("96a0af"); rect(x + 1, y + 1, 34, 1, G); rect(x + 1, y + 26, 34, 1, G)  # court edges
    for k in range(4): rect(x + 17, y + 4 + k * 6, 2, 3, G)  # centre line
    rbox(x + 2, y + 4, 4, 12, hx("3c78dc")); rbox(x + 30, y + 12, 4, 12, hx("f0962d"))  # paddles
    rect(x + 11, y + 6, 2, 2, hx("f5aaaa")); rect(x + 15, y + 9, 3, 3, hx("f07878")); rbox(x + 20, y + 12, 6, 6, hx("e63c32"))  # trail, ball
def ic_snake(x, y):  # Snake: a bent green snake with an eye and tongue, and a red apple
    S, K = hx("32aa3c"), hx("1e7828"); rbox(x + 1, y + 19, 17, 6, S); rect(x + 12, y + 8, 6, 17, S); rbox(x + 12, y + 6, 13, 6, S); rbox(x + 21, y + 4, 9, 10, S)  # body, head
    rect(x + 4, y + 21, 2, 2, K); rect(x + 9, y + 21, 2, 2, K); rect(x + 14, y + 15, 2, 2, K); rect(x + 17, y + 8, 2, 2, K)  # spots
    rect(x + 25, y + 6, 3, 3, WHITE); rect(x + 26, y + 7, 2, 2, INK); rect(x + 30, y + 10, 2, 1, hx("e63c32")); rect(x + 32, y + 9, 1, 1, hx("e63c32")); rect(x + 32, y + 11, 1, 1, hx("e63c32"))  # eye, tongue
    rbox(x + 23, y + 17, 10, 9, hx("e63c32")); rect(x + 27, y + 14, 2, 3, hx("78501e")); rect(x + 29, y + 14, 3, 2, hx("32aa3c")); rect(x + 25, y + 19, 1, 2, hx("ffc8c8"))  # apple
def ic_fall(x, y):  # Block Fall: a T piece falling into a stack with a gap
    for c, r, k in ((1, 0, "b45ae6"), (0, 1, "b45ae6"), (1, 1, "b45ae6"), (2, 1, "b45ae6"), (0, 2, "3c78dc"), (0, 3, "3c78dc"), (1, 3, "3c78dc"), (3, 3, "f5c832"), (4, 3, "f5c832"), (4, 2, "f5c832"), (3, 2, "50c850"), (2, 3, "eb4650")):
        if r > 1 or c < 3: rect(x + 4 + 6 * c, y + 2 + 6 * r + 2 * (r > 1), 5, 5, hx(k))
    rect(x + 2, y + 27, 32, 1, hx("8c8ca0")); rect(x + 2, y + 2, 1, 26, hx("8c8ca0")); rect(x + 33, y + 8, 1, 20, hx("8c8ca0"))  # the well's sides and floor
def ic_hop(x, y):  # Road Hop: grass, a road with a dashed line and a red car, the yellow hopper on the grass
    G = hx("50aa50"); rect(x, y + 1, 26, 7, G); rect(x, y + 22, 36, 6, G); rect(x, y + 8, 36, 14, hx("4a4e5a"))
    for a in (2, 14, 26): rect(x + a, y + 14, 6, 1, hx("dcdce6"))
    rect(x + 3, y + 16, 12, 5, hx("e63c3c")); rect(x + 22, y + 9, 10, 4, hx("3c78dc")); rect(x + 16, y + 20, 7, 7, hx("f5c832")); rect(x + 17, y + 19, 5, 9, hx("f5c832")); rect(x + 18, y + 21, 1, 1, INK); rect(x + 20, y + 21, 1, 1, INK)
def ic_guard(x, y):  # Tower Guard: a stone tower with a red flag shooting at two enemies on the road
    G = hx("8a8a9a"); rect(x, y + 21, 36, 6, hx("c2a878")); rect(x + 4, y + 8, 13, 13, G); rect(x + 3, y + 5, 3, 3, G); rect(x + 9, y + 5, 3, 3, G); rect(x + 15, y + 5, 3, 3, G)  # road, tower
    rect(x + 8, y + 11, 5, 6, INK); rect(x + 10, y, 1, 5, INK); rect(x + 11, y, 5, 3, hx("e63c3c"))  # door, flag
    for a, b in ((19, 12), (22, 15), (25, 18)): rect(x + a, y + b, 2, 2, hx("f0b428"))  # the shot
    rect(x + 26, y + 21, 5, 5, hx("e63c3c")); rect(x + 32, y + 22, 4, 4, hx("ff9a1e"))  # enemies
def ic_nine(x, y):  # Nine Grid: a 3x3 grid of cells, one picked in orange, with a few pixel digits
    rect(x + 4, y, 28, 28, hx("46508c")); K, D = hx("e6eaf8"), hx("283050")
    for i in range(9): rect(x + 5 + i % 3 * 9, y + 1 + i // 3 * 9, 8, 8, hx("ffaa3c") if i == 4 else hx("a8d8ff") if i == 6 else K)  # the cells
    rect(x + 9, y + 2, 1, 6, D); rect(x + 8, y + 3, 1, 1, D); rect(x + 8, y + 7, 3, 1, D)  # 1
    rect(x + 25, y + 11, 4, 1, D); rect(x + 28, y + 12, 1, 2, D); rect(x + 27, y + 14, 1, 2, D); rect(x + 26, y + 16, 1, 1, D)  # 7
    rect(x + 16, y + 11, 4, 1, D); rect(x + 16, y + 11, 1, 3, D); rect(x + 16, y + 13, 4, 1, D); rect(x + 19, y + 13, 1, 3, D); rect(x + 16, y + 16, 4, 1, D)  # 5
    rect(x + 7, y + 20, 4, 1, D); rect(x + 7, y + 20, 1, 6, D); rect(x + 10, y + 20, 1, 6, D); rect(x + 7, y + 25, 4, 1, D)  # 0
# ---- the apps: name, calculator module, PC folder and file, icon; app n opens with the key n (the 10th with 0) ----
APPS = (("Block Pack", "pack", "block-pack", "pack_pc.py", ic_pack), ("Boom Valley", "boom", "boom-valley", "boom_pc.py", ic_boom),
        ("Brick Smash", "bricks", "brick-smash", "bricks_pc.py", ic_bricks), ("Calc Chat", "chat", "calc-chat", "chat_pc.py", ic_chat),
        ("Chess", "chess", "chess", "chess_pc.py", ic_chess), ("Mine Finder", "mines", "mine-finder", "mines_pc.py", ic_mines),
        ("Moon Drop", "lander", "moon-drop", "lander_pc.py", ic_lander), ("Number Slide", "slide", "number-slide", "slide_pc.py", ic_slide),
        ("Paddle Ball", "paddle", "paddle-ball", "paddle_pc.py", ic_paddle), ("Snake", "snake", "snake", "snake_pc.py", ic_snake),
        ("Block Fall", "fall", "block-fall", "fall_pc.py", ic_fall), ("Road Hop", "hop", "road-hop", "hop_pc.py", ic_hop),
        ("Tower Guard", "guard", "tower-guard", "guard_pc.py", ic_guard), ("Nine Grid", "nine", "nine-grid", "nine_pc.py", ic_nine))  # (new games go on the end, so the others keep their numbers)
SEL = [0]  # the app picked last
VIEW = [0]  # the top row of apps on the screen (3 rows fit; with more apps, the grid scrolls)
def cell(i): return i % COLS * CW, (i // COLS - VIEW[0]) * RH  # top left of app i's cell
def tile(i, on, clean=0):  # app i: its icon (on a black box when picked), its number badge and its name; clean: its place is blank already
    x, y = cell(i); a = APPS[i]; f = FM["medium"]
    if not clean: rect(x + 10, y + 1, 76, 42, WHITE)  # (the name below stays as it is)
    if on: rbox(x + 12, y + 3, 72, 38, INK)  # the picked app's box, like the calculator's
    a[4](x + 30, y + 8)
    if i < len(NUM): rbox(x + 76, y, 16, 16, WHITE); rbox(x + 77, y + 1, 14, 14, INK); ctext(x + 84, y + 8 - f[1] - f[2] // 2, "1234567890"[i], WHITE, "medium")  # badge (apps 1-10)
    if clean: label(x + CW // 2, y + 52 - f[1] - f[2] // 2, a[0])  # its name
def label(cx, y, s):  # an app's name, all in the medium font: if it's too wide for its cell, its letters (and most of all its spaces) go closer, like the calculator's own HOME
    A = AW["medium"]
    for q in (0, 1, 2, 3):
        w = [max(2, A[" "] - 3 * q) if ch == " " else A.get(ch, A["M"]) - q for ch in s]
        if sum(w) <= CW - 2: break
    x = cx - sum(w) // 2
    for ch, n in zip(s, w): draw_string(x, y, ch, INK, "medium"); x += n
def note(t):  # a message in a box in the middle of the screen
    f, w = FM["medium"], tw(t, "medium") + 16; rbox((W - w) // 2 - 1, 81, w + 2, 30, INK); rbox((W - w) // 2, 82, w, 28, WHITE)
    ctext(W // 2, 96 - f[1] - f[2] // 2, t, INK, "medium"); show_screen()
def seen(i): return VIEW[0] <= i // COLS < VIEW[0] + 3  # is app i's row on the screen?
def home(sel):  # the whole screen: the 3 rows of apps round the picked one, and an arrow at the right if there are more above or below
    clear_screen(); r = sel // COLS; VIEW[0] = min(max(VIEW[0], r - 2), r); n = (len(APPS) + COLS - 1) // COLS  # (white, and quicker than painting it)
    for i in range(VIEW[0] * COLS, min(len(APPS), (VIEW[0] + 3) * COLS)): tile(i, i == sel, 1)
    for j in range(4): (VIEW[0] > 0) and rect(W - 4 - j, 19 + j, 2 * j + 1, 1, INK); (VIEW[0] + 3 < n) and rect(W - 4 - j, H - 3 - j, 2 * j + 1, 1, INK)  # (the top one below the badge)
    show_screen()
def welcome():  # the message in homemsg.py (MSG="..."), in a box over the home screen until a key is pressed; no file or an empty one: nothing
    try: from homemsg import MSG
    except Exception: return
    L = []
    for part in str(MSG).strip().split("\n"):
        s = ""
        for word in part.split():
            while tw(word, "medium") > W - 40:  # a word wider than the box: cut it
                n = len(word) - 1
                while tw(word[:n], "medium") > W - 40: n -= 1
                if s: L.append(s); s = ""
                L.append(word[:n]); word = word[n:]
            if s and tw(s + " " + word, "medium") > W - 40: L.append(s); s = word
            else: s = s + " " + word if s else word
        L.append(s)
    if L == [""]: return
    home(SEL[0]); L = L[:10]; f = FM["medium"]; w = max([tw(s, "medium") for s in L]) + 24; h = 15 * len(L) + 14; x, y = (W - w) // 2, (H - h) // 2
    rbox(x - 1, y - 1, w + 2, h + 2, INK); rbox(x, y, w, h, WHITE)
    for i in range(len(L)): ctext(W // 2, y + 14 + 15 * i - f[1] - f[2] // 2, L[i], INK, "medium")
    show_screen(); press(tuple(range(12, 96)))
def press(ok, k=0, n=0):  # wait for a new press of one of the ok keys, handling the killswitch
    while n < 4: n = 0 if key() else n + 1; sleep(0.02 * PACE)  # up 4 reads in a row: keys bounce
    while k not in ok:
        k = key()
        if k == KILL and ok != (KILL,):  # (not while waiting for x to come back)
            rect(0, 0, W, H, INK); show_screen(); press((KILL,)); return 0  # black until x is pressed again; 0: draw it all again
    return k
def main(paused=None, go=None):  # paused: (calculator) the game left with HOME; picking it again, or DEL, goes back to it. go: open that game at once
    names = [a[1] for a in APPS]; sel = names.index(go or paused) if (go or paused) in names else SEL[0]; home(sel) if go not in names else 0
    while True:
        k = OK[0] if go in names else press(tuple(MOVE) + OK + BACK + NUM[:len(APPS)] + (KILL, SAVEK)); go = None
        if not k: home(sel)
        elif k == SAVEK: keepcode(); home(sel)
        elif k in BACK and paused: return
        elif k in BACK: break
        elif k in OK or k in NUM:
            if k in NUM: o, sel = sel, NUM.index(k); (tile(o, 0), tile(sel, 1)) if seen(sel) else home(sel)
            SEL[0] = sel; show_screen()
            if launch(APPS[sel], paused): return
            home(sel)
        else:
            d = MOVE[k]; a = (len(APPS) + COLS - 1) // COLS * COLS; n = (sel + d[0] + d[1] * COLS) % a  # the grid wraps round
            while n >= len(APPS): n = (n + d[0] + d[1] * COLS) % a  # skip the empty cells
            if n != sel and seen(n): tile(sel, 0); tile(n, 1); sel = n; show_screen()
            elif n != sel: sel = n; home(sel)  # off the screen: scroll to its row
resume()
