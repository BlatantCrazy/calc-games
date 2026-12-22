# BLOCK PACK (fx-CG100) arrows: move  |< >|: other piece  OK/EXE: place  0 SHIFT: hint  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("pack.py is for the calculator. On a PC run pack_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import randint
try: all  # the calculator's Python leaves out some builtins; fill them in if missing
except NameError: all = lambda it: not [x for x in it if not x]
try: sorted
except NameError:
    def sorted(it, key=None): l = list(it); l.sort(key=key); return l
try: set
except NameError: set = lambda it: {x: 1 for x in it}  # a dict works for the in, len and loop uses here
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > ^ v", "move piece"), ("|< >|", "other piece"), ("OK EXE", "place it"),
        ("0 SHIFT", "hint"), ("DEL", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("Fill a row or column to clear it.", "Every 10 lines: one more hint.")
PACE, REP = 0.13, (24, 5)  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel; REP: a held key's waits before it repeats
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H, CS, N, BX, BY = 384, 192, 19, 9, 8, 10  # screen; cell size, cells per side, board corner
PX, PW, BOT = 188, 188, BY + N * CS + 1  # panel left and width, bottom of the board
THEMES = ("2e365a 202640 f05a5a faa03c f5d23c 6ed264 46c8d2 5a82f5 b464e6", "c8bcac e2dacc d65a50 e69646 dcbe46 6eaa5a 4696aa 5a6eb4 965aa0",  # this game's own colours, in COMMON's order: board lines, empty cell, the seven block colours
    "5a402c 34261e e65a46 f09640 f0c850 8cbe5a 5ab4aa 6e8cdc b478c8", "2c4a34 1a2c20 f06e5a f0a046 f0d250 78d26e 50c8b4 64a0f0 be8ce6",
    "1e4660 0e2638 ff7878 ffaa5a ffdc64 78e6a0 3cdcd2 64a0ff b48cff", "ecbace f6d6e2 ff82a0 ffaa6e f5cd5a 78d296 64beeb 968cf5 d782eb",
    "5a2d50 3a1c38 ff6464 ff9650 ffd25a a0dc78 5ac8c8 7896f0 d278dc", "145a1e 061006 1e8232 2ea043 46be55 64dc69 8cf080 b4ff3c dcffa0",
    "303030 1e1e1e 787878 8c8c8c a0a0a0 b4b4b4 c8c8c8 dcdcdc f0f0f0")
def set_theme(n):
    global th, TN, BG, FRAME, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, BLK, PAL, SEL; th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FRAME, EMPTY), BLK = t[0], c[:8], c[8:]
    PAL = [(c, mix(c, (255, 255, 255), 0.4), mix(c, (0, 0, 0), 0.35)) for c in BLK]; SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # SEL: text on a picked item
set_theme(0); drawn = [-1] * (N * N)
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
SWAP, BACK, OK, HINT = {13: -1, 15: 1}, (64, 22), (95, 24), (91, 31)  # |< and >|, DEL and back keys, EXE and OK, 0 and SHIFT
# piece shapes: each base shape with all its turns and mirror images
BASE = (((0, 0),), ((0, 0), (0, 1)), ((0, 0), (0, 1), (0, 2)), ((0, 0), (0, 1), (0, 2), (0, 3)),
        ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4)), ((0, 0), (0, 1), (1, 0), (1, 1)),
        tuple((r, c) for r in range(3) for c in range(3)),
        tuple((r, c) for r in range(2) for c in range(3)), ((0, 0), (1, 0), (1, 1)),
        ((0, 0), (1, 0), (2, 0), (2, 1)), ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2)),
        ((0, 0), (0, 1), (0, 2), (1, 1)), ((0, 0), (0, 1), (1, 1), (1, 2)), ((0, 0), (1, 1)))
def norm(p): r0, c0 = min(a for a, b in p), min(b for a, b in p); return tuple(sorted((a - r0, b - c0) for a, b in p))
SHAPES = []
for p in BASE:
    turns = []
    for f in (p, [(a, -b) for a, b in p]):
        for k in range(4):
            f = norm([(b, -a) for a, b in f])
            if f not in turns: turns.append(f)
    SHAPES.append(turns)
def size(p): return max(a for a, b in p) + 1, max(b for a, b in p) + 1
def corner(j, h): return 2 if j == 0 or j == h - 1 else (1 if j == 1 or j == h - 2 else 0)
# board cell looks: 0 empty, 1-7 block, 20+b ghost, 40 won't fit, 60+b lit (to be cleared), 80 flash
def cell(i, s):
    x, y, e = BX + 1 + i % N * CS, BY + 1 + i // N * CS, CS - 1
    if s and s < 20: c, hi, lo = PAL[s - 1]
    elif 60 <= s < 80: c, hi, lo = PAL[s - 60][1], PAL[s - 60][1], PAL[s - 60][2]
    else: return rect(x, y, e, e, EMPTY if s == 0 else (mix(BLK[s - 20], EMPTY, 0.5) if s < 40 else
                                                       (mix(BAD, EMPTY, 0.3) if s < 60 else TEXT)))
    for u, w, f in ((0, e, lo), (0, e - 2, hi), (2, e - 4, c)):
        rect(x + u, y + u, w, w, f)  # a block: light top and left edges, dark bottom and right (each square drawn over the last: big squares draw fast)
def show_board(v):
    if drawn[0] < 0 and v.count(0) * 2 > N * N:  # nothing drawn yet, and most are empty: all of them at once, then the lines
        s = N * CS + 1; rect(BX, BY, s, s, EMPTY); drawn[:] = [0] * (N * N)
        for i in range(N + 1): rect(BX, BY + i * CS, s, 1, FRAME); rect(BX + i * CS, BY, 1, s, FRAME)
    for i in range(N * N):
        if drawn[i] != v[i]: cell(i, v[i]); drawn[i] = v[i]
def scene():  # background and board lines; the cells and panel go on top
    s = N * CS + 1; rect(0, 0, PX - 4, H, BG)  # (one big block is quicker than strips round the board)
    rect(BX, BY, s, s, FRAME)  # board lines: the whole board, as every cell gets drawn over it next
    for i in range(N * N): drawn[i] = -1
SHOWN = {}  # what each slot (0-2), stat (3-4) and status row (5-8) shows; forgotten when the panel is cleared
def clear_panel(y0, boxes=()):  # BG from row y0 down; boxes (x, y, w, h) get drawn over it next, every pixel (one big block draws fastest)
    rect(PX - 4, y0, W - PX + 4, H - y0, BG); SHOWN.clear()
def stat(k, label, val):
    w, s, o = (PW - 6) // 2, str(val), SHOWN.get(3 + k)
    if o == (label, s): return
    x, j, SHOWN[3 + k] = PX + k * (w + 6), 0 if o is None or o[0] != label else 21 + min(FM["small"][1], FM["medium"][1]), (label, s); rbox(x, 34, w, ROW - 38, PANEL, j)  # ends 4 pixels above row 0; same label: from just above the value down
    if not j: ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
SY, SW, SH = ROW, 58, 48  # the 3 piece slots fill rows 0 and 1
ROWS = [(PX, ROW + 26 * r, PW, 22) for r in range(4)]  # boxes for clear_panel: 4 rows, or the slots and 2 rows
SLOTS = [(PX + k * (SW + 7), SY, SW, SH) for k in range(3)] + ROWS[2:]
def status(s, c, r=3):  # one line of info in a hollow box on row r: the shape of a button, can't be picked
    y, o = ROW + r * 26, (s, c)
    if SHOWN.get(5 + r) == o: return  # already shows it
    if 5 + r not in SHOWN:  # a new box, the panel cleared around it: its outline and the inside's top and bottom
        e = mix(DIM, BG, 0.5); rect(PX + 2, y, PW - 4, 1, e); rect(PX + 2, y + 21, PW - 4, 1, e)  # the outline: top, bottom, then each side
        for i, a, f in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, f - a, e); rect(PX + PW - 1 - i, y + a, 1, f - a, e)
    rect(PX + 1, y + 2, PW - 2, 18, BG); SHOWN[5 + r] = o  # the inside, taking any old text away
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
held = [0, 0]  # last key pressed, how many times it has repeated
def fits(g, p, r, c): return all(r + a < N and c + b < N and not g[(r + a) * N + c + b] for a, b in p)
def room(g, p):  # does shape p fit anywhere on board g
    h, w = size(p); q = [a * N + b for a, b in p]
    for i in [r * N + c for r in range(N - h + 1) for c in range(N - w + 1)]:
        if not [d for d in q if g[i + d]]: return True
    return False
def full(g):  # cells in full rows and columns, and how many lines
    rs = [r for r in range(N) if all(g[r * N:r * N + N])]
    cs = [c for c in range(N) if all(g[c::N])]
    cells = [r * N + i for r in rs for i in range(N)] + [i * N + c for c in cs for i in range(N)]
    return set(cells), len(rs) + len(cs)
def deal(): return [[SHAPES[k][randint(0, len(SHAPES[k]) - 1)], randint(0, 6)]
                    for k in [randint(0, len(SHAPES) - 1) for j in range(3)]]
def blocks(x, p, c):  # piece p drawn small in the slot at x
    h, w = size(p[0]); m = min(10, (SH - 8) // max(h, w))
    ox, oy = x + (SW - w * m) // 2, SY + (SH - h * m) // 2
    for a, b in p[0]: rect(ox + b * m, oy + a * m, m - 1, m - 1, c)
def ring(x, c):  # border of a picked slot: the slot box less the box inside it
    sp = set_pixel
    for j in range(SH):
        k, i = corner(j, SH), 2 + corner(j - 2, SH - 4)
        r = range(x + k, x + SW - k) if j < 2 or j >= SH - 2 else list(range(x + k, x + i)) + list(range(x + SW - i, x + SW - k))
        for i in r: sp(i, SY + j, c)
def slots(hand, sel, fit):  # the 3 piece slots, redrawing only what changed (fit: which pieces have room)
    for k in range(3):
        x, p, o, on = PX + k * (SW + 7), hand[k], SHOWN.get(k), k == sel
        c = p and (BLK[p[1]] if fit[k] else mix(BLK[p[1]], PANEL, 0.7))
        if o is None: rbox(x, SY, SW, SH, PANEL); o = (None, None, False)  # an empty slot
        if o[2] != on: ring(x, ACCENT if on else PANEL)
        if o[0] and o[0] is not p: blocks(x, o[0], PANEL)  # take the placed piece away
        if p and (o[0] is not p or o[1] != c): blocks(x, p, c)
        SHOWN[k] = (p, c, on)
def info(combo, lines, lit=False, gain=0, hints=0):  # combo (and the last move's points) on row 2, lines cleared and hints left on row 3 (lit: just cleared)
    status(("Combo x%d" % combo if combo else "No combo") + ("   +%d" % gain if gain else ""), ACCENT if combo else DIM, 2)
    status("Lines %d   Hints %d" % (lines, hints), ACCENT if lit else DIM)
def best_spot(g, sh):  # where piece sh does most good: most lines cleared, then most sides touching blocks or edges; None if no room
    h, w = size(sh); B, at = None, 0
    for r in range(N - h + 1):
        for c in range(N - w + 1):
            if not fits(g, sh, r, c): continue
            q = [(r + a) * N + c + d for a, d in sh]
            for i in q: g[i] = 1  # placed for a moment (put back below): only its own rows and columns can fill
            t = 100 * (len([y for y in {r + a: 0 for a, d in sh} if all(g[y * N:y * N + N])]) + len([x for x in {c + d: 0 for a, d in sh} if all(g[x::N])]))
            for a, d in sh:
                for y, x in ((r + a - 1, c + d), (r + a + 1, c + d), (r + a, c + d - 1), (r + a, c + d + 1)): t += not (0 <= y < N and 0 <= x < N) or g[y * N + x] > 0
            for i in q: g[i] = 0
            if B is None or t > B: B, at = t, (r, c)
    return at if B is not None else None
def view(g, p, r, c):  # board with the piece on it at row r, column c
    sh, b = p
    at, v, ok = [(r + a) * N + c + d for a, d in sh], g[:], fits(g, sh, r, c)
    for i in at: v[i] = 1  # as if placed, to find the lines it would clear
    lit = full(v)[0] if ok else ()
    for i in at: v[i] = 20 + b if ok else 40
    for i in lit: v[i] = 60 + b
    return v
def hud(a, b, rows=ROWS, la="SCORE", lb="BEST"):  # title and stats; rows: the boxes drawn next below them
    clear_panel(0, [(PX + k * 97, 34, 91, ROW - 38) for k in (0, 1)] + rows)
    ctext(PX + PW // 2, 6, "BLOCK PACK", TEXT, fit("BLOCK PACK", PW)); stat(0, la, a); stat(1, lb, b)
def pause(g, score, best):
    clear_panel(ROW, ROWS); status("PAUSED", ACCENT, 0); sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); scene()
        hud(score, best); status("PAUSED", ACCENT, 0); show_board(g)
def play(best, R=None):  # R: carry on a game left with HOME
    g, hand, sel, r, c, score, combo, miss, lines, hints, gain = [0] * (N * N), deal(), 0, 4, 4, 0, 0, 0, 0, 3, 0
    fit = [1, 1, 1]  # which pieces in hand have room: all do on an empty board
    if R: best, g, hand, sel, r, c, score, combo, miss, lines, hints, gain, fit = R
    live(lambda: (best, g, hand, sel, r, c, score, combo, miss, lines, hints, gain, fit))
    hud(score, best, SLOTS); slots(hand, sel, fit); info(combo, lines, 0, gain, hints)
    while True:
        sh, b = hand[sel]; h, w = size(sh)
        r, c = min(r, N - h), min(c, N - w)
        show_board(view(g, hand[sel], r, c)); show_screen()
        k = press(tuple(MOVES) + tuple(SWAP) + OK + BACK + HINT, MOVES)
        if k in BACK:
            if pause(g, score, best): return score, None
            clear_panel(ROW, SLOTS); slots(hand, sel, fit); info(combo, lines, 0, gain, hints)
        elif k in HINT:  # a hint: the piece jumps to its best spot (if it has room anywhere, else the next piece's)
            if hints:
                for j in range(3):
                    if hand[sel] and fit[sel]: break
                    sel = (sel + 1) % 3
                q = best_spot(g, hand[sel][0]) if hand[sel] else None
                if q: r, c, hints = q[0], q[1], hints - 1; slots(hand, sel, fit); info(combo, lines, 0, gain, hints)
        elif k in SWAP:
            sel = (sel + SWAP[k]) % 3
            while not hand[sel]: sel = (sel + SWAP[k]) % 3
            slots(hand, sel, fit)
        elif k in MOVES:
            r, c = max(0, min(N - h, r + MOVES[k][0])), max(0, min(N - w, c + MOVES[k][1]))
        elif fits(g, sh, r, c):
            for a, d in sh: g[(r + a) * N + c + d] = b + 1
            (gone, n), gain = full(g), len(sh)
            if n:
                combo, miss, lines = combo + 1, 0, lines + n
                gain += 10 * n * (n + 1) // 2 * combo
                show_board([80 if i in gone else g[i] for i in range(N * N)])
                show_screen(); sleep(0.15)
                for i in gone: g[i] = 0
                if not any(g): gain += 300
            else: miss, combo = miss + 1, (0 if miss >= 2 else combo)  # 3 misses in a row end the combo
            if n and lines // 10 > (lines - n) // 10: hints += 1  # every 10 lines: another hint
            score, best = score + gain, max(best, score + gain)
            stat(0, "SCORE", score); stat(1, "BEST", best)
            info(combo, lines, n > 0, gain, hints)
            hand[sel] = None; hand = hand if any(hand) else deal()
            while not hand[sel]: sel = (sel + 1) % 3
            fit = [p and room(g, p[0]) for p in hand]
            slots(hand, sel, fit)
            if not any(fit):
                show_board(g); clear_panel(ROW, ROWS)
                live(); status("NEW BEST!" if score >= best and score > K[0] else "No room left!", ACCENT, 0); status("%d line%s cleared" % (lines, "" if lines == 1 else "s"), TEXT, 1)
                K[:] = [best, score]  # (kept now: HOME may be pressed in this menu)
                return score, menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
DEMO = [int(x) for x in "110000022100033022004033000044450000000555066700000066770110000722220030000000333"]
def controls(): clear_panel(34, [(PX, 34, PW, BOT - 34)]); keycaps()  # the panel cleared, then the shared controls screen
K = [0, 0]; SAVE = (("K", 0), "th")  # what the home screen's save code keeps (homesave.py brings it back after leaving the Python app)
def main():  # K: best and last score, kept for the next time main() runs (from the home screen)
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    scene(); (best, last), sel = K, 0
    while True:
        show_board(DEMO)
        hud(best, last, ROWS, "BEST", "LAST")
        R = kept()
        if R:  # left with HOME: straight back into it
            last, again = play(R[0], R); live(); best = max(R[0], last); K[:] = [best, last]
            while again: last, again = play(best); best = max(best, last); K[:] = [best, last]
            continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): K[:] = [best, last]; break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            again = True
            while again: last, again = play(best); live(); best = max(best, last); K[:] = [best, last]
hud, stat, status, item = keep(hud, 1, re=lambda *a: show_board([drawn[:], scene()][0]) or hud(*a)), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: (a + (3,))[2]), keep(item, 0, lambda a: a[0])
slots, clear_panel, controls = keep(slots), keep(clear_panel, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs (hud: the board first, as it shows now)
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
