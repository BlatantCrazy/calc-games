# BLOCK FALL (fx-CG100) < > or 4 6: move  ^ 8 OK: turn  v 2: drop faster  EXE: drop  SHIFT 0: hold  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("fall.py is for the calculator. On a PC run fall_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import randint
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > 4 6", "move"), ("^ 8 OK", "turn"), ("v 2 EXE", "faster / drop"), ("SHIFT 0", "hold"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Full rows clear. Clear again", "with the next piece: combo!")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits, killswitch, frame and rd every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
C, NW, NH, BX, BY = 9, 10, 20, 49, 6  # cell size, the well's width and height in cells, its top left corner
OK, BACK, WHITE = (95, 24), (64, 22), (255, 255, 255)
LEFT, RIGHT, TURN, SOFT, DROP, HOLD = (23, 71), (25, 73), (14, 62, 24), (34, 82), (95,), (31, 91)  # < 4, > 6, ^ 8 OK, v 2, EXE, SHIFT 0
MODES = ("CLASSIC", "DIG", "40 ROWS")  # DIG: clear 10 rows of rubble; 40 ROWS: clear 40 rows in as few pieces as you can
SHAPES = ((4, ((0, 1), (1, 1), (2, 1), (3, 1))), (2, ((0, 0), (1, 0), (0, 1), (1, 1))), (3, ((1, 0), (0, 1), (1, 1), (2, 1))), (3, ((1, 0), (2, 0), (0, 1), (1, 1))),  # each piece: the box it turns in, its cells
          (3, ((0, 0), (1, 0), (1, 1), (2, 1))), (3, ((0, 0), (0, 1), (1, 1), (2, 1))), (3, ((2, 0), (0, 1), (1, 1), (2, 1))))  # (the long one, square, T, S, Z, J, L)
PTS, DAS, ARR = (0, 100, 300, 500, 800), 16, 3  # points for 1-4 rows (x level); a held move repeats after DAS key reads, then every ARR
THEMES = ("0a0e1c 3cdcd2 f5c832 b45ae6 50c850 eb4650 3c78dc f0962d", "faf6ee 2aa198 d4a017 8e5aa8 4e9a3c c83c3c 3c64b4 e07828", "1e160f 78c8b4 f0c850 c8828c 9cbe5a e65a46 6e96c8 f0a040",  # own colours: well, then the 7 pieces
          "0c1810 64c8a0 f0dc50 b48cdc 8cc83c eb5a46 5a96c8 f0a03c", "06182a 3cdcd2 f0d250 a08cf0 64d28c ff6e6e 5aa0f0 ffaa50", "fff4f8 50c8c8 f0c83c c878d2 78c878 e65a78 6e8cdc f09650",
          "1e0e24 50c8c8 ffd250 c864c8 8cd264 ff4664 6e78e6 ff8c50", "000000 50ff78 b4ff3c 32b446 78ff96 ff5032 289646 c8ff64", "000000 f0f0f0 d2d2d2 b4b4b4 969696 787878 dcdcdc aaaaaa")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, WELL, PC, LITE, GHOST, SEL
    th = n; TN, c = colours(n); BG, PANEL, TEXT, DIM, ACCENT, BAD, WELL = c[:7]; PC = [WELL] + c[7:]  # PC: the well's colour for 0, then each piece's
    LITE, GHOST = [mix(x, WHITE, 0.4) for x in PC], [mix(WELL, x, 0.45) for x in PC]  # each piece's lit top edge, and its faint landing spot
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
K, BF = [0, 0, 1], [0, 0, 0]  # best score, last score, the level picked to start on; BF: the mode, DIG best, 40 ROWS best (fewest pieces) (kept between games; save codes keep all but the last score)
SAVE = (("K", 0, 2), "th", "BF")  # what the home screen's save code keeps
def cell(x, y, v, ghost=0):  # cell x, y of the well: empty (0), piece v, or the faint spot where piece v will land
    a, b = BX + x * C, BY + y * C
    if y < 0: return
    if ghost: rect(a, b, C - 1, C - 1, WELL); rect(a + 2, b + 2, C - 5, C - 5, GHOST[v]); return
    rect(a, b, C - 1, C - 1, PC[v])
    if v: rect(a, b, C - 1, 1, LITE[v]); rect(a, b + 1, 1, C - 2, LITE[v])
def well(B):  # the whole well: its frame, the empty well, then every settled cell
    rect(BX - 2, BY - 2, NW * C + 3, NH * C + 3, DIM); rect(BX - 1, BY - 1, NW * C + 1, NH * C + 1, WELL)
    for y in range(NH):
        for x in range(NW):
            if B[y][x]: cell(x, y, B[y][x])
def turned(t, r):  # piece t's cells after r quarter turns right
    n, P = SHAPES[t]
    for i in range(r % 4): P = [(n - 1 - y, x) for x, y in P]
    return P
def cells(p): return [(p[2] + x, p[3] + y) for x, y in turned(p[0], p[1])]  # p: (piece, turns, x, y) -> the well cells it covers
def fits(B, p): return all([0 <= x < NW and y < NH and (y < 0 or not B[y][x]) for x, y in cells(p)])
def drop_to(B, p):  # where p lands, dropped straight down
    while fits(B, (p[0], p[1], p[2], p[3] + 1)): p = (p[0], p[1], p[2], p[3] + 1)
    return p
def show(B, p, D):  # draw piece p and its landing spot, changing only cells that differ from what's drawn (D: cell -> look)
    N = {}
    if p:
        for c in cells(drop_to(B, p)): N[c] = (p[0] + 1, 1)
        for c in cells(p): N[c] = (p[0] + 1, 0)
    for c in D:
        if c not in N: cell(c[0], c[1], B[c[1]][c[0]] if c[1] >= 0 else 0)  # what's under it: the well, or a settled cell
    for c in N:
        if D.get(c) != N[c]: cell(c[0], c[1], N[c][0], N[c][1])
    D.clear(); D.update(N)
def mini(t, cx, cy, dim=0):  # piece t, small, centred on cx, cy (dim: greyed, as a held piece that can't be swapped yet)
    n, P = SHAPES[t]; w = max([x for x, y in P]) + 1; m = min([y for x, y in P]); h = max([y for x, y in P]) - m + 1; c, l = (DIM, DIM) if dim else (PC[t + 1], LITE[t + 1])
    for x, y in P: a, b = cx - w * 4 + x * 8, cy - h * 4 + (y - m) * 8; rect(a, b, 7, 7, c); rect(a, b, 7, 1, l)
def side(t, nx, sc, ln, lv, hd=-1, ch=1, cb=0, gl="", np=0):  # the panel in play: title, score and rows, the next and held pieces, the level (or goal) and best
    rect(PX - 4, 0, W - PX + 4, H, BG); ctext(PX + PW // 2, 6, t, TEXT, fit(t, PW)); stat(0, "SCORE", sc); stat(1, "ROWS", ln)
    rbox(PX, ROW, PW, 48, PANEL); draw_string(PX + 6, ROW + 4, "NEXT", DIM, "small"); draw_string(PX + PW // 2 + 6, ROW + 4, "HOLD", DIM, "small"); rect(PX + PW // 2, ROW + 6, 1, 36, mix(PANEL, DIM, 0.5))
    mini(nx, PX + PW // 4, ROW + 28)
    if hd >= 0: mini(hd, PX + 3 * PW // 4, ROW + 28, not ch)
    status(gl or ("LEVEL %d" % lv + ("  COMBO x%d" % cb if cb > 1 else "")), ACCENT, 2); status("BEST %d" % max(K[0], sc) if not gl else "PIECES %d" % np, TEXT, 3)
def hud(a, b, la, lb):  # a little well with a few pieces in a window, the title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); rect(8, 10, 172, BOT - 10, WELL)
    for i in range(len(DEMO)):
        for j in range(len(DEMO[i])):
            v = int(DEMO[i][j], 16)
            if v: rect(31 + j * 13, 48 + i * 13, 12, 12, PC[v]); rect(31 + j * 13, 48 + i * 13, 12, 2, LITE[v])
    frame("BLOCK FALL", a, b, la, lb)
DEMO = ("0000033000", "0000330000", "0000000000", "0000000000", "7000000040", "7700001444", "7552661224", "0552266224", "3333066222", "1111015555")  # the menu's picture: rows of cells (0: empty)
def bag(Q):  # the next piece: each of the 7 comes once in every 7, in a shuffled order
    if not Q:
        Q[:] = list(range(7))
        for i in range(6, 0, -1): j = randint(0, i); Q[i], Q[j] = Q[j], Q[i]
    return Q.pop()
def rubble(B, n):  # the bottom n rows: rubble, each row with one gap (DIG mode)
    for y in range(NH - n, NH): g = randint(0, NW - 1); B[y] = [0 if x == g else randint(1, 7) for x in range(NW)]
def play(lv, md=0, R=None):  # one game in mode md (R: carry on one left with HOME); returns the score (DIG: the rubble left as a minus when lost; 40 ROWS: pieces), or -1 if left from the pause menu
    B, Q, D, sc, ln, hd, ch, cb, np, dg = [[0] * NW for i in range(NH)], [], {}, 0, 0, -1, 1, 0, 1, 10 if md == 1 else 0  # hd: the held piece; ch: can hold; cb: combo; np: pieces; dg: rubble rows left
    if dg: rubble(B, dg)
    def new(t): n = SHAPES[t][0]; return (t, 0, (NW - n) // 2, -1 if t == 0 else 0)  # a piece at the top, in the middle
    def goal(): return ("RUBBLE LEFT %d" % dg) if md == 1 else ("ROWS LEFT %d" % max(0, 40 - ln)) if md == 2 else ""
    def pane(): side(MODES[md] if md else "BLOCK FALL", nx, sc, ln, lv, hd, ch, cb, goal(), np)
    nx = bag(Q); p = new(bag(Q))
    if R: B, Q, sc, ln, lv, hd, ch, cb, np, dg, nx, p = R
    live(lambda: (md, (B, Q, sc, ln, lv, hd, ch, cb, np, dg, nx, p)))
    def draw(): clear_screen(); rect(0, 0, PX - 4, H, BG); well(B); D.clear(); show(B, p, D); pane()
    again = keep(draw, 1); again(); show_screen(); L, n, t = [getkey()], 0, 0  # L: the last key read; n: reads it's been held; t: reads since the piece last fell
    while True:
        k = rd(); g = max(3, 48 - 5 * (lv - 1) if lv < 10 else 6 - (lv - 10) // 3)  # g: reads between steps down (it gets quicker every level)
        new_key = k != L[0]; n = 0 if new_key else n + 1; L[0] = k; q = p
        if k in BACK and new_key:
            if pause(again): return -1
            again(); show_screen(); L[0] = getkey(); continue
        if k in LEFT + RIGHT and (new_key or n >= DAS and (n - DAS) % ARR == 0): q = (p[0], p[1], p[2] + (1 if k in RIGHT else -1), p[3])
        elif k in TURN and new_key:  # turn right, nudged sideways (or up) if it hits something
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (-2, 0), (2, 0), (0, -1)):
                if fits(B, (p[0], p[1] + 1, p[2] + dx, p[3] + dy)): q = (p[0], p[1] + 1, p[2] + dx, p[3] + dy); break
        elif k in DROP and new_key: q = drop_to(B, p); sc += 2 * (q[3] - p[3]); t = g
        elif k in HOLD and new_key and ch:  # hold: put this piece aside (once per piece), and take the one held before
            hd, t2 = p[0], hd; ch = 0
            if t2 < 0: t2, nx = nx, bag(Q)
            p = new(t2); show(B, p, D); pane(); show_screen(); continue
        if q != p and fits(B, q): p = q; show(B, p, D); show_screen()
        t += 1 + (k in SOFT) * g // 3  # drop faster: three times the speed, a point a row
        if t < g: sleep(0.008 * PACE); continue
        t, q = 0, (p[0], p[1], p[2], p[3] + 1)
        if fits(B, q): sc += k in SOFT; p = q; show(B, p, D); show_screen(); continue
        for x, y in cells(p):  # it can't go down: it settles
            if y < 0: show_screen(); return over(B, sc, md, dg)  # settled above the top: game over
            B[y][x] = p[0] + 1
        D.clear(); full = [y for y in range(NH) if all(B[y])]; ch, np = 1, np + 1
        if full:
            for i in range(4):  # the full rows flash, then go
                for y in full: rect(BX, BY + y * C, NW * C - 1, C - 1, (WHITE, ACCENT)[i % 2])
                show_screen(); sleep(0.06)
            for y in full: B.pop(y); B.insert(0, [0] * NW)
            dg -= len([y for y in full if y >= NH - dg]); ln += len(full); cb += 1; sc += (PTS[len(full)] + 50 * (cb - 1)) * lv; lv = max(lv, K[2] + ln // 10); well(B)  # a combo: 50 more per clear in a row
            if md == 1 and dg <= 0 or md == 2 and ln >= 40: show_screen(); return win(sc + (5000 * lv if md == 1 else 0) if md == 1 else np - 1)
        else: cb = 0
        p, nx = new(nx), bag(Q); pane()
        if not fits(B, p): show(B, p, D); show_screen(); return over(B, sc, md, dg)  # no room for the next piece: game over
        show(B, p, D); show_screen(); n = 0
def over(B, sc, md, dg):  # game over: the well fills with grey from the bottom up; DIG and 40 ROWS lose (-1 - what's left)
    for y in range(NH - 1, -1, -1): rect(BX, BY + y * C, NW * C - 1, C - 1, mix(DIM, WELL, 0.4)); y % 2 or show_screen(); sleep(0.012)
    show_screen(); sleep(0.3); return sc if not md else -2
def win(v):  # DIG or 40 ROWS done: the well flashes
    for i in range(6): rect(BX, BY, NW * C - 1, NH * C - 1, (WHITE, ACCENT)[i % 2]); show_screen(); sleep(0.05)
    return v
def pause(again):  # returns True to leave the game; again: draws the game as it is (in a new theme)
    sel = 0
    while True:
        keep(rect)(PX - 4, ROW, W - PX + 4, H - ROW, BG); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); again()
def game(R=None):  # one game; True to play again
    md = BF[0] = R[0] if R else BF[0] % len(MODES); sc = play(K[2], md, R and R[1]); live()
    if sc == -1: return False
    if md == 0:
        new = sc > K[0]; K[1] = sc
        if new: K[0] = sc
        hud(sc, K[0], "SCORE", "BEST"); status("NEW BEST!" if new else "GAME OVER", ACCENT, 0); status("Start level %d" % K[2], TEXT, 1)
    else:  # DIG: best score when cleared; 40 ROWS: fewest pieces
        b, done = md, sc >= 0; new = done and (not BF[b] or (sc > BF[b] if md == 1 else sc < BF[b]))
        if new: BF[b] = sc
        hud(sc if done else "-", BF[b] or "-", "SCORE" if md == 1 else "PIECES", "BEST"); status("NEW BEST!" if new else "CLEARED!" if done else "TOPPED OUT", ACCENT, 0); status(MODES[md] + ", level %d" % K[2], TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
def main():
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel = 0
    while True:
        hud(K[0], K[1], "BEST", "LAST")
        R = kept()
        if R:  # left with HOME: straight back into it
            again = game(R)
            while again: again = game()
            continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = 0
            while True:  # pick LEVEL or MODE to change it; START to play
                n = menu(("START", "LEVEL: %d" % K[2], "MODE: " + MODES[BF[0] % len(MODES)]), n)
                if n < 1: break
                if n == 1: K[2] = K[2] % 9 + 1
                else: BF[0] = (BF[0] + 1) % len(MODES)
            if n == 0:
                while game(): pass
hud, stat, status, item, controls, side = keep(hud, 1), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls), keep(side)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
