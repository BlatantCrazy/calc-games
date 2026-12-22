# MINE FINDER (fx-CG100) arrows: move  OK/EXE: open  |< 5 >|: flag  0 SHIFT: hint  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("mines.py is for the calculator. On a PC run mines_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import randint
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > ^ v", "move cursor"), ("OK EXE", "open cell"), ("|< 5 >|", "flag mine"),
        ("0 SHIFT", "hint (3 a game)"), ("DEL", "pause / quit"))  # controls screen: keys, what they do
TIPS = ("A number counts the mines", "in the 8 cells around it.")
PACE, REP = 0.13, (24, 5)  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel; REP: a held key's waits before it repeats
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H = 384, 192
PX, PW, BOT = 188, 188, 182  # panel left and width, bottom of the panel's rows
LV = (("EASY", 9, 10, 19), ("MEDIUM", 12, 22, 14), ("HARD", 16, 40, 11))  # name, cells per side, mines, cell size
THEMES = ("2e365a 4a5690 20263e 64b4ff 6edc78 ff6e6e c88cff ffb43c 50dcdc f0f0f0 a0a0b4", "c8bcac d8ccba faf6ee 2850c8 2a8c3c c82828 1e2878 8c2814 1e8282 302820 787068",
    "5a402c 8c6446 34261e 78b4ff 8cd26e ff7864 d2a0ff ffc850 64dcd2 fff0dc b4a08c", "284230 3c6448 1a2c20 78c8ff 8ce678 ff7864 d2a0ff ffc850 64e6d2 f5f5dc a0b4a0",
    "1e4660 2e6482 0e2638 64c8ff 78e6a0 ff7878 c8a0ff ffc864 3cdcd2 f0faff 8cb4c8", "ecbacc f0b4cc fff4f8 3c64d2 28965a d23246 6432a0 a0461e 1e8c96 501e3c 8c6478",
    "5a2d50 7a3c6a 3a1c38 78b4ff 8ce68c ff6e6e d2a0ff ffc850 64dcdc fff0e6 c8a0b4", "145a1e 1e6e28 061006 50ff78 b4ff3c ff5032 3cdcd2 ffdc3c dcffa0 ffffff 289646",
    "3c3c3c 5a5a5a 1e1e1e ffffff e6e6e6 d2d2d2 bebebe aaaaaa 969696 828282 6e6e6e")  # this game's own colours, in COMMON's order: FRAME, COVER, EMPTY, then the colours of the numbers 1-8
def set_theme(n):
    global th, TN, BG, FRAME, COVER, EMPTY, PANEL, TEXT, DIM, ACCENT, BAD, NUM, HI, LO, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FRAME, COVER, EMPTY), NUM = t[0], c[:9], c[9:]
    HI, LO = mix(COVER, (255, 255, 255), 0.3), mix(COVER, (0, 0, 0), 0.3)  # a covered cell's light and dark edges
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # text on a picked item
set_theme(0)
MOVES = {23: (0, -1), 71: (0, -1), 25: (0, 1), 73: (0, 1), 14: (-1, 0), 62: (-1, 0), 34: (1, 0), 82: (1, 0)}
FLAG = (13, 15, 72)  # |<, >| and 5
BACK, OK, HINT = (64, 22), (95, 24), (91, 31)  # DEL and back keys, EXE and OK, 0 and SHIFT
def nbrs(i, n):  # the cells around cell i on an n x n board
    r, c = divmod(i, n)
    return [a * n + b for a in (r - 1, r, r + 1) for b in (c - 1, c, c + 1) if 0 <= a < n and 0 <= b < n and (a, b) != (r, c)]
def geo(n):  # set up the board for level n and draw it
    global N, CS, BX, BY, NB, FONT, drawn
    N, CS = LV[n][1], LV[n][3]; s = N * CS + 1
    BX, BY, NB = (PX - 4 - s) // 2, (H - s) // 2, [nbrs(i, N) for i in range(N * N)]
    FONT = "medium" if FM["medium"][2] <= CS - 8 else "small"
    drawn = [-1] * (N * N); scene()
def flag(x, y, e, c):  # a flag on a pole, in the cell at x, y with side e
    t, b, p, u = y + e // 5, y + e * 7 // 10, x + e * 3 // 5, max(1, e // 10)
    h = (b - t) * 2 // 3
    for j in range(h): w = 1 + (e * 2 // 5) * (h // 2 - abs(j - h // 2)) // max(1, h // 2); rect(p - w, t + j, w, 1, c)
    rect(p, t, u, b - t, TEXT); rect(p - e // 5, b, e * 2 // 5 + u, u, TEXT)
def bomb(x, y, e):  # a round mine with spikes
    cx, cy, r = x + e // 2, y + e // 2, e * 3 // 10
    for j in range(-r, r + 1): w = int((r * r - j * j) ** 0.5); rect(cx - w, cy + j, 2 * w + 1, 1, TEXT)
    rect(cx - r - 1, cy, 2 * r + 3, 1, TEXT); rect(cx, cy - r - 1, 1, 2 * r + 3, TEXT)
# cell looks: 0-8 open with that many mines around, 9 covered, 10 flag, 11 mine, 12 hit mine, 13 wrong flag; +20 cursor
def cell(i, s):
    x, y, e = BX + 1 + i % N * CS, BY + 1 + i // N * CS, CS - 1
    k, b = s % 20, 1 if e < 12 else 2  # b: width of the edges
    if k in (9, 10, 13):  # covered: light top and left edges, dark bottom and right
        c = mix(COVER, BAD, 0.5) if k == 13 else COVER
        for u, v, w, h, f in ((0, 0, e - b, b, HI), (0, b, b, e - 2 * b, HI), (b, b, e - 2 * b, e - 2 * b, c), (e - b, 0, b, e - b, LO), (0, e - b, e, b, LO)): rect(x + u, y + v, w, h, f)
        if k > 9: flag(x, y, e, BAD if k == 10 else TEXT)
    else:
        rect(x, y, e, e, BAD if k == 12 else EMPTY)
        if 0 < k < 9: d = str(k); draw_string(x + (e - FM[FONT][3]) // 2, y + (e - FM[FONT][2]) // 2 - FM[FONT][1], d, NUM[k - 1], FONT)
        elif k > 10: bomb(x, y, e)
    if s >= 20: rect(x, y, e, b, ACCENT); rect(x, y + e - b, e, b, ACCENT); rect(x, y, b, e, ACCENT); rect(x + e - b, y, b, e, ACCENT)
def cover():  # every cell covered, in long strokes (much quicker than cell by cell): the light edges, the dark ones on top, then the board's lines
    s, e = N * CS + 1, CS - 1; b = 1 if e < 12 else 2; rect(BX, BY, s, s, COVER)
    for k, w, c in ((1, b, HI), (CS - b, b, LO), (0, 1, FRAME)):
        if c == LO: [rect(BX + i * CS + k, BY, w, s, c) for i in range(N)]; [rect(BX, BY + i * CS + k, s, w, c) for i in range(N)]
        else: [rect(BX, BY + i * CS + k, s, w, c) for i in range(N)]; [rect(BX + i * CS + k, BY, w, s, c) for i in range(N)]
    rect(BX, BY + s - 1, s, 1, FRAME); rect(BX + s - 1, BY, 1, s, FRAME); drawn[:] = [9] * (N * N)
def show_board(v):
    if drawn[0] < 0 and v.count(9) * 2 > N * N: cover()  # (nothing drawn yet, and most are covered)
    for i in range(N * N):
        if drawn[i] != v[i]: cell(i, v[i]); drawn[i] = v[i]
def scene():  # background and board lines; the cells and panel go on top
    s = N * CS + 1; rect(0, 0, PX - 4, H, BG); rect(BX, BY, s, s, FRAME)  # board lines: all of the board, the cells go on top (big blocks are quicker)
    for i in range(N * N): drawn[i] = -1
SHOWN = {}  # what each stat (3-4) and status row (5-8) shows; forgotten when the panel is cleared
def clear_panel(y0, boxes=()):  # BG from row y0 down, boxes (x, y, w, h) too: they all get drawn next, on top, leaving BG in their round corners (one big block is quicker)
    rect(PX - 4, y0, W - PX + 4, H - y0, BG); SHOWN.clear()
def stat(k, label, val):
    w, s, o = (PW - 6) // 2, str(val), SHOWN.get(3 + k)
    if o == (label, s): return
    x, j, SHOWN[3 + k] = PX + k * (w + 6), 0 if o is None or o[0] != label else 21 + min(FM["small"][1], FM["medium"][1]), (label, s)
    rbox(x, 34, w, ROW - 38, PANEL, j)  # ends 4 pixels above row 0; same label: from just above the value down
    if not j: ctext(x + w // 2, 38, label, DIM, "small")
    ctext(x + w // 2, 56, s, TEXT, "medium" if tw(s, "medium") < w - 6 else "small")
ROW = BOT - 4 * 26 + 4  # top of the 4 rows of buttons/boxes
ROWS = [(PX, ROW + 26 * r, PW, 22) for r in range(4)]  # boxes for clear_panel
def status(s, c, r=3):  # one line of info in a hollow box on row r: the shape of a button, can't be picked
    y, o = ROW + r * 26, (s, c)
    if SHOWN.get(5 + r) == o: return  # already shows it
    if 5 + r not in SHOWN:  # a new box, the panel cleared around it: its outline and the inside's top and bottom
        e = mix(DIM, BG, 0.5); rect(PX + 2, y, PW - 4, 1, e); rect(PX + 2, y + 21, PW - 4, 1, e)  # the outline: top, bottom, then each side
        for i, a, f in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, f - a, e); rect(PX + PW - 1 - i, y + a, 1, f - a, e)
        rect(PX + 2, y + 1, PW - 4, 1, BG); rect(PX + 2, y + 20, PW - 4, 1, BG)
    rect(PX + 1, y + 2, PW - 2, 18, BG); SHOWN[5 + r] = o  # the inside, taking any old text away
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
held = [0, 0]  # last key pressed, how many times it has repeated
def hud(a, b, la="MINES", lb="SAFE LEFT"):  # title and stats, the 4 rows cleared below them
    clear_panel(0, [(PX + k * 97, 34, 91, ROW - 38) for k in (0, 1)] + ROWS)
    ctext(PX + PW // 2, 6, "MINE FINDER", TEXT, fit("MINE FINDER", PW))
    stat(0, la, a); stat(1, lb, b)
def view(cur, over):  # the look of each cell (cur: cursor cell or -1; over: the game has ended, show the mines)
    v = []
    for i in range(N * N):
        s, m = ST[i], MN[i]
        v.append((12 if m else CNT[i]) if s == 1 else ((13 if over and not m else 10) if s == 2 else (11 if over and m else 9)))
    if cur >= 0: v[cur] += 20
    return v
def reveal(i):  # open cell i and, if no mines are around it, the cells around it too; True if it's a mine
    if MN[i]: ST[i] = 1; return True
    s = [i]
    while s:
        j = s.pop()
        if ST[j]: continue
        ST[j] = 1
        if not CNT[j]: s += [k for k in NB[j] if not ST[k]]
    return False
def lay(n, safe):  # n mines, none on or next to the first cell opened
    global MN, CNT
    no = [safe] + NB[safe]; free = [i for i in range(N * N) if i not in no]
    for k in range(n): j = randint(k, len(free) - 1); free[k], free[j] = free[j], free[k]
    MN = [0] * (N * N)
    for i in free[:n]: MN[i] = 1
    CNT = [sum([MN[j] for j in NB[i]]) for i in range(N * N)]
def sure():  # a covered cell the open numbers prove is safe (flags aren't trusted), or -1
    mine = {}
    for p in (0, 1, 2):  # a number with as many covered cells around it as it says: all mines (twice more: that shows more)
        for i in range(N * N):
            if ST[i] == 1 and CNT[i]:
                cv = [j for j in NB[i] if ST[j] != 1]
                if len(cv) == CNT[i]:
                    for j in cv: mine[j] = 1
    for i in range(N * N):  # a number with all its mines known: the rest around it are safe
        if ST[i] == 1 and CNT[i]:
            cv = [j for j in NB[i] if ST[j] != 1]; km = [j for j in cv if j in mine]
            if len(km) == CNT[i] and len(cv) > len(km): return [j for j in cv if j not in mine][0]
    return -1
def info(n, rec, msg):  # the 4 rows under the stats during a game
    nm, s, m = LV[n][:3]
    status("%s  %dx%d  %d mines" % (nm, s, s, m), DIM, 0)
    status("Wins: %d of %d" % tuple(rec[n][:2]), DIM, 1)
    status("Win streak: %d   Best: %d" % tuple(rec[n][2:]), DIM, 2); status(msg, ACCENT, 3)
def pause(v, a, b):
    clear_panel(ROW, ROWS)
    status("PAUSED", ACCENT, 0); sel = 0
    while True:
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); scene()
        hud(a, b); status("PAUSED", ACCENT, 0); show_board(v)
def play(n, rec, R=None):  # one game of level n (R: carry on one left with HOME); True to play again
    global ST, MN, CNT
    geo(n); T, M = N * N, LV[n][2]
    ST, MN, CNT, cur, first, hints = [0] * T, [0] * T, [0] * T, N // 2 * N + N // 2, True, 3
    hud(M, T - M); msg = "Open any cell to start"
    if R: ST, MN, CNT, cur, first, hints, msg = R
    live(lambda: (n, (ST, MN, CNT, cur, first, hints, msg)))
    while True:
        flags, opened = ST.count(2), ST.count(1)
        stat(0, "MINES", M - flags); stat(1, "SAFE LEFT", T - M - opened); info(n, rec, msg)
        show_board(view(cur, 0)); show_screen()
        k, boom = press(tuple(MOVES) + FLAG + OK + BACK + HINT, MOVES), False
        if k in BACK:
            if pause(view(cur, 0), M - flags, T - M - opened): return False
            clear_panel(ROW, ROWS)
        elif k in MOVES:
            r, c = divmod(cur, N); cur = (r + MOVES[k][0]) % N * N + (c + MOVES[k][1]) % N  # off one edge: on at the other
        elif k in HINT and first: continue  # (nothing is laid yet: any cell is safe)
        elif k in HINT:  # a hint: the cursor jumps to a cell that's safe to open (one the numbers prove, if there is one)
            if not hints: msg = "No hints left"
            else:
                j = sure(); hints -= 1
                if j < 0: L = [i for i in range(T) if not ST[i] and not MN[i]]; j = L[randint(0, len(L) - 1)] if L else cur
                cur, msg = j, ("Safe: the numbers show it" if sure() == j else "Lucky hint: it's safe") + " (%d)" % hints
            stat(0, "MINES", M - flags); info(n, rec, msg); continue
        elif k in FLAG:
            if ST[cur] != 1: ST[cur] = 2 - ST[cur]
        elif ST[cur] == 0:
            if first: lay(M, cur); first = False
            boom = reveal(cur)
        elif ST[cur] == 1 and CNT[cur] and len([j for j in NB[cur] if ST[j] == 2]) == CNT[cur]:
            for j in NB[cur]:  # a number with all its mines flagged: open the rest around it
                if ST[j] == 0: boom = reveal(j) or boom
        opened = ST.count(1)
        if not first: msg = "Cleared: %d%%" % (100 * opened // (T - M))
        if boom or opened == T - M:
            rec[n][1] += 1; rec[n][2] = 0 if boom else rec[n][2] + 1; rec[n][3] = max(rec[n][2:])
            if not boom:
                rec[n][0] += 1
                for i in range(T): ST[i] = 2 if MN[i] else 1  # flag every mine
            stat(0, "MINES", 0 if not boom else M - ST.count(2)); stat(1, "SAFE LEFT", T - M - opened)
            show_board(view(-1, 1)); clear_panel(ROW, ROWS)
            live(); status("BOOM! You hit a mine" if boom else "CLEARED! Well done", BAD if boom else ACCENT, 0)
            status("Wins: %d of %d" % tuple(rec[n][:2]), TEXT, 1)
            return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def controls(): clear_panel(34, [(PX, 34, PW, BOT - 34)]); keycaps()  # the panel cleared, then the shared controls screen
DM = (3, 11, 13, 30, 31, 42, 56, 61, 66, 79)  # the main menu's board: mines, flagged; bottom right still covered
DEMO = [(9 if i // 9 > 5 and i % 9 > 4 else (10 if i in DM else sum([1 for j in nbrs(i, 9) if j in DM]))) for i in range(81)]
DEMO[40] += 20
REC = [[0, 0, 0, 0] for i in range(3)]; SAVE = ("REC", "th")  # what the home screen's save code keeps (homesave.py brings it back after leaving the Python app)
def main(rec=REC):  # rec, each level: wins, games played, win streak, best streak (kept for the next time main() runs)
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    lv, sel = 0, 0
    geo(0)
    while True:
        show_board(DEMO)
        hud(sum([r[0] for r in rec]), sum([r[1] for r in rec]), "WINS", "PLAYED")
        R = kept()
        if R:  # left with HOME: straight back into it
            lv = R[0]; again = play(lv, rec, R[1]); live()
            while again: again = play(lv, rec); live()
            geo(0); continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES)); scene()
        elif sel == 2: controls()
        else:
            clear_panel(ROW, ROWS); status("PICK A LEVEL", ACCENT, 0)
            k = menu([LV[i][0] for i in range(3)], lv)
            if k < 0: continue
            lv = k
            while play(lv, rec): pass
            live()
            geo(0)
hud, stat, status = keep(hud, 1, re=lambda *a: show_board([drawn[:], scene()][0]) or hud(*a)), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: (a + (3,))[2])  # the draws the killswitch logs (hud: the board first, as it shows now)
item, clear_panel, controls = keep(item, 0, lambda a: a[0]), keep(clear_panel, 0, lambda a: a[0]), keep(controls)
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
