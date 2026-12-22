# SNAKE (fx-CG100) ^ v < > or 8 2 4 6: steer  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("snake.py is for the calculator. On a PC run snake_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("^ v < >", "steer"), ("8 2 4 6", "steer"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Eat apples to grow. Gold ones:", "+3, but they don't stay long!")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
SIZES = (8, 12, 16, 24)  # cell sizes: boards of 48x22, 32x15, 24x11 and 16x7 cells, each filling the screen below the top bar
OK, BACK, WHITE = (95, 24), (64, 22), (255, 255, 255)
DIRS = {14: (0, -1), 62: (0, -1), 34: (0, 1), 82: (0, 1), 23: (-1, 0), 71: (-1, 0), 25: (1, 0), 73: (1, 0)}  # ^ 8 v 2 < 4 > 6
SPEEDS = (("SLOW", 18, 10), ("NORMAL", 12, 7), ("FAST", 8, 4))  # name, key reads per step at the start, and at the fastest
DEMO = [(2, 16), (3, 16), (4, 16), (5, 16), (6, 16), (7, 16), (8, 16), (9, 16), (9, 15), (9, 14), (9, 13), (9, 12), (9, 11),
        (8, 11), (7, 11), (6, 11), (5, 11), (5, 10), (5, 9), (5, 8), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7), (11, 7)]
THEMES = ("0e1222 141a30 46be6e 8cf0a0 eb4650 0a0c1a", "ffffff f2ece2 5a963c 2d6e23 c8505a 141414", "1e160f 261c14 8cbe5a c8e68c e65a46 140e0a",  # this game's own colours, in COMMON's order: board, board 2, body, head, food, eyes
    "0c1810 12221a 8cc83c d2f064 eb4646 08120c", "06182a 0c2236 f0c850 fff08c ff6e6e 04121e", "fff4f8 fce4ec 6ec8a0 3c9670 c8326e ffffff",
    "1e0e24 281430 ffb43c ffe08c ff4664 1e0e24", "000000 061006 32b446 b4ff3c ff5032 000000", "000000 141414 b4b4b4 ffffff 787878 000000")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, FLD, BODY, HEAD, FOOD, EYE, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD), FLD, (BODY, HEAD, FOOD, EYE) = t[0], c[:6], c[6:8], c[8:]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
best, SHOWN, BS = [0] * len(SIZES), [0, 0, 0], 0  # best score on each board this session; top bar; the board picked
def set_size(n):  # cell size, board, top bar height, gap round each part, eye size and spots, apple's rows
    global C, GW, GH, STRIP, GAP, ES, EA, EB, APPLE
    C = SIZES[n]; GW, GH = W // C, (H - 12) // C; STRIP, GAP, ES, EA = H - GH * C, C // 8, max(1, C // 8), C // 4
    EB, b = C - EA - ES, C - 2 * (C // 8); r = b / 2.0; APPLE = []
    for j in range(b): w = int((r * r - (j + 0.5 - r) ** 2) ** 0.5 + 0.5); APPLE.append((int(r - w + 0.5), j, 2 * w))
set_size(0)
def field(x0, y0, x1, y1):  # the checked board from x0, y0 to x1-1, y1-1, just after clear_screen; white needs no painting
    k = FLD[0] == WHITE  # fill it with a colour that isn't white, then every other square with the other one
    if FLD[k] != WHITE:
        rect(x0, y0, x1 - x0, y1 - y0, FLD[k])
        for y in range(y0, y1, C):
            for x in range(x0 + (1 - k + (y - y0) // C) % 2 * C, x1, 2 * C): rect(x, y, min(C, x1 - x), min(C, y1 - y), FLD[1 - k])
def under(p): return FLD[(p[0] + p[1]) & 1]  # the board colour of cell p
def seg(x, y, c): rect(x + GAP, y + GAP, C - 2 * GAP, C - 2 * GAP, c)  # a body part fills a cell but a thin edge (drawing is quick at any cell size: SPEEDS alone sets the pace)
def link(x, y, d, c):  # the edge of the cell at x, y on side d, which joins it to the next part
    if d[0]: rect(x + (C - GAP if d[0] > 0 else 0), y + GAP, GAP, C - 2 * GAP, c)
    else: rect(x + GAP, y + (C - GAP if d[1] > 0 else 0), C - 2 * GAP, GAP, c)
def head(x, y, d, c):  # the head, with two eyes looking along d
    seg(x, y, c); f = EB if d[0] + d[1] > 0 else EA
    for a, b in ((f, EA), (f, EB)) if d[0] else ((EA, f), (EB, f)): rect(x + a, y + b, ES, ES, EYE)
def food(x, y, c=None):  # a round apple in the part's square (so a head covers it), with a shine (c: a gold one's colour)
    for a, j, w in APPLE: rect(x + GAP + a, y + GAP + j, w, 1, c or FOOD)
    rect(x + GAP + len(APPLE) // 4, y + GAP + len(APPLE) // 4, ES, ES, mix(c or FOOD, WHITE, 0.6))
def rock(x, y): rect(x + 1, y + 1, C - 2, C - 2, mix(DIM, BG, 0.3)); rect(x + 1, y + 1, C - 2, max(1, C // 6), DIM)  # a rock: a grey block, lit on top
def dirto(a, b):  # the step from cell a to the next cell b (across an edge when wrapping)
    d = [b[0] - a[0], b[1] - a[1]]
    for i in (0, 1):
        if d[i] > 1: d[i] = -1
        elif d[i] < -1: d[i] = 1
    return d
def snake(S, d, ox, oy):  # draw the whole snake, head last, with the board's top left at ox, oy
    for i in range(len(S)):
        x, y = ox + S[i][0] * C, oy + S[i][1] * C; seg(x, y, BODY)
        if i:
            e = dirto(S[i - 1], S[i]); link(x, y, (-e[0], -e[1]), BODY)
            link(ox + S[i - 1][0] * C, oy + S[i - 1][1] * C, e, BODY)
    head(ox + S[-1][0] * C, oy + S[-1][1] * C, d, HEAD)
def bar():  # the top bar: score, the game in the middle and best; only what changed
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s, c in ((0, "SCORE %d" % score, HEAD), (1, MID, TEXT), (2, "BEST %d" % max(best[BS], score), ACCENT)):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w)
def redraw(S, d, f, occ, gold):  # the whole play screen
    clear_screen(); field(0, STRIP, W, H); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0]; bar()
    for p in occ:
        if occ[p] == 2: rock(p[0] * C, STRIP + p[1] * C)
    snake(S, d, 0, STRIP)
    if f: food(f[0] * C, STRIP + f[1] * C)
    if gold: food(gold[0] * C, STRIP + gold[1] * C, ACCENT)
def hud(a, b, la, lb):  # a little board in a window, title and two numbers in boxes; callers fill menu rows 0-3
    set_size(0); clear_screen(); field(8, 10, 180, BOT); snake(DEMO, (1, 0), 8, 10); food(128, 66); set_size(BS)  # drawn at 8 pixels
    frame("SNAKE", a, b, la, lb)  # (gameui.py: BG round the window, its corners, the title and the two stats)
def place(occ):  # a random empty cell for the food; None when the snake fills the board
    if len(occ) >= GW * GH: return None
    for i in range(40):
        p = (int(random() * GW), int(random() * GH))
        if p not in occ: return p
    e = [(x, y) for y in range(GH) for x in range(GW) if (x, y) not in occ]
    return e[int(random() * len(e))]
def rd(g=rawkey): k = g(); k and sleep(HELD); return k  # read the keys (g: without the killswitch, unless given); on the calculator a key down reads faster than none, so wait the difference (HELD)
def steer(k, Q, d, L):  # a newly pressed key queues a turn (not straight back on yourself); DEL is left for the main loop
    if k != L[0] and k not in BACK:
        L[0] = k
        if k in DIRS and len(Q) < 2:
            e, p = DIRS[k], Q[-1] if Q else d
            if e != p and (e[0] + p[0] or e[1] + p[1]): Q.append(e)
def play(spd, ed, R=None):  # one game (R: carry on a round left with HOME; ed: edges 0 walls, 1 wrap, 2 walls and rocks); returns 1: crashed, 2: filled the board, 0: quit to the menu
    global score
    S, d, Q, score, wrap, gold, gt = [(GW // 2 - 3 + i, GH // 2) for i in range(3)], (1, 0), [], 0, ed == 1, None, 0  # S: tail first; Q: turns waiting; gold: a gold apple, gt: steps it has left
    occ = {}
    for p in S: occ[p] = 1
    for i in range(GW * GH // 30 if ed == 2 else 0):  # rocks, never in the snake's starting row
        p = place(occ)
        if p and p[1] != GH // 2: occ[p] = 2
    f = place(occ)
    if R:
        S, d, Q, score, gold, gt, occ, f = R
        if f in occ: f = place(occ)  # (stopped just as it was eaten)
        if gold in occ: gold = None
    live(lambda: (spd, ed, (S, d, Q, score, gold, gt, occ, f)))  # (HOME is only read between steps)
    again = keep(lambda: redraw(S, d, f, occ, gold), 1); again(); show_screen(); sleep(0.5); L = [getkey()]  # L: the last key read
    while True:
        for i in range(max(2, max(SPEEDS[spd][2], SPEEDS[spd][1] - score // 5))):  # it speeds up as you eat
            k = rd(getkey)  # (the killswitch works here, between steps)
            if k in BACK and k != L[0]:
                if pause(): return 0
                again(); show_screen(); L[0] = getkey()
            steer(k, Q, d, L); sleep(0.008 * PACE)
        if Q: d = Q.pop(0)
        o = S[-1]; h = (o[0] + d[0], o[1] + d[1])
        if wrap: h = (h[0] % GW, h[1] % GH)
        grow, t = h == f or h == gold, S[0]
        if not (0 <= h[0] < GW and 0 <= h[1] < GH) or h in occ and (grow or h != t):  # crashed (the tail moves on first, so the head may follow it into its cell): the head flashes
            for i in range(6): head(o[0] * C, STRIP + o[1] * C, d, (FOOD, HEAD)[i & 1]); show_screen(); sleep(0.12)
            return 1
        if not grow: del occ[S.pop(0)]
        S.append(h); occ[h] = 1  # (all moved before any drawing: AC can stop it anywhere, and R() carries on from here)
        if not grow:  # wipe the tail and the stub of the edge that joined it on
            n = S[0]; e = dirto(n, t); b = under(t); seg(t[0] * C, STRIP + t[1] * C, b)
            link(t[0] * C, STRIP + t[1] * C, (-e[0], -e[1]), b); link(n[0] * C, STRIP + n[1] * C, e, under(n))
            steer(rd(), Q, d, L)  # read keys between the drawing too, so big cells don't miss quick taps
        x, y = o[0] * C, STRIP + o[1] * C; seg(x, y, BODY); link(x, y, d, BODY); steer(rd(), Q, d, L)  # old head: body
        x, y = h[0] * C, STRIP + h[1] * C; link(x, y, (-d[0], -d[1]), BODY); head(x, y, d, HEAD); steer(rd(), Q, d, L)
        if gold and h != gold:
            gt -= 1
            if not gt: seg(gold[0] * C, STRIP + gold[1] * C, under(gold)); gold = None  # too slow: it's gone
        if grow and h == gold: score += 3; gold = None; bar()
        elif grow:
            score += 1; bar(); f = place(occ)
            if not f: show_screen(); sleep(1); return 2
            food(f[0] * C, STRIP + f[1] * C)
            if score % 5 == 0 and not gold:  # every 5th apple: a gold one too, for a while
                o = dict(occ); o[f] = 1; gold = place(o); gt = GW + GH
                if gold: food(gold[0] * C, STRIP + gold[1] * C, ACCENT)
        show_screen()
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score, max(best[BS], score), "SCORE", "BEST"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def game(spd, wrap, R=None):  # one game; True to play again
    r = play(spd, wrap, R); live()
    if not r: return False
    new = score > best[BS]; LAST[0] = score
    if new: best[BS] = score
    hud(score, best[BS], "SCORE", "BEST")
    status("BOARD FULL - YOU WIN!" if r == 2 else "NEW BEST!" if new else "GAME OVER", ACCENT, 0); status(MID, TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
LAST, EDGES = [0], ("WALLS", "WRAP", "ROCKS")  # the last game's score; the edge choices
def name(): return "%dx%d" % (W // SIZES[BS], (H - 12) // SIZES[BS])  # the board picked, in cells
SAVE = ("best", "th")  # what the home screen's save code keeps (homesave.py brings it back after leaving the Python app)
def main():
    global MID, BS
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel, spd, wrap = 0, 1, 0
    while True:
        hud(best[BS], LAST[0], "BEST", "LAST")  # this session (best on the board picked)
        R = kept()
        if R:  # left with HOME: straight back into it
            spd, wrap = R[0], R[1]; again = game(*R)
            while again: again = game(spd, wrap)
            continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = 0
            while True:  # pick an item to change it; START to play
                n = menu(("START", "SPEED: " + SPEEDS[spd][0], "BOARD: " + name(), "EDGES: " + EDGES[wrap]), n)
                if n < 1: break
                if n == 1: spd = (spd + 1) % 3
                if n == 2: BS = (BS + 1) % len(SIZES); set_size(BS); stat(0, "BEST", best[BS])
                if n == 3: wrap = (wrap + 1) % 3
            if n == 0:
                MID = "%s - %s - %s" % (SPEEDS[spd][0], name(), EDGES[wrap])
                while game(spd, wrap): pass
hud, stat, status, item, controls = keep(hud, 1), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
