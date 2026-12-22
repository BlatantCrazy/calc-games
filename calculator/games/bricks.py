# BRICK SMASH (fx-CG100) </> 4/6: move the paddle  OK/EXE/^/8: launch the ball  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("bricks.py is for the calculator. On a PC run bricks_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sin, cos
from random import random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > 4 6", "move paddle"), ("OK EXE ^ 8", "launch ball"), ("OK EXE", "pick"),
        ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Catch capsules: W wide paddle,", "S slower ball, + one more ball.")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
TICK = 0.01  # the wait after each frame of play (times PACE): raise it to slow the game down, lower it to speed it up
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
COLS, ROWS, BW, BH, TOP, STRIP, PY = 12, 6, 30, 8, 22, 14, 176  # bricks: per row, rows, width, height, top; top bar height; paddle top
OK, BACK, LEFT, RIGHT, GO, WHITE = (95, 24), (64, 22), (23, 71), (25, 73), (95, 24, 14, 62), (255, 255, 255)  # GO: launch
PTS, TWO = (60, 50, 40, 30, 20, 10), 0  # points for a brick in each row; 2 players (taking turns, with the same keys)
THEMES = ("0a0c1a dcdce6 ffffff eb4650 ff8c3c ffd23c 6edc78 50b4ff b48cff", "ffffff 5a5046 463a30 c8505a d2783c c8a032 50965a 3c78b4 8264aa",  # this game's own colours, in COMMON's order: field, paddle, ball, then the six brick rows
    "140e0a f0dcc8 fff0dc e65a46 f09640 f0c850 8cbe5a 5ab4aa b478c8", "08120c dcf0dc ffffff f06e5a f0a046 f0d250 78d26e 50c8b4 64a0f0",
    "04121e e6f8ff ffffff ff7878 ffaa5a ffdc64 78e6a0 3cdcd2 64a0ff", "fff4f8 782850 c8326e ff82a0 ffaa6e f5cd5a 78d296 64beeb 968cf5",
    "1e0e24 ffe8dc ffffff ff6464 ff9650 ffd25a a0dc78 5ac8c8 d278dc", "000000 50ff78 b4ff3c dcffa0 b4ff3c 8cf080 64dc69 46be55 2ea043",
    "000000 e6e6e6 ffffff f0f0f0 d2d2d2 b4b4b4 969696 787878 5a5a5a")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD, PAD, BALL, ROWC, HARD, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD, PAD, BALL), ROWC = t[0], c[:9], c[9:]
    HARD = [mix(x, TEXT, 0.45) for x in ROWC]  # bricks that take two hits
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
score, br, SHOWN = [0, 0, 0, 0], [0] * (COLS * ROWS), [0, 0, 0, -1, -1]  # score: P1, best, last, P2; hits left in each brick; top bar
SHB = [(i, j) for j in range(5) for i in range(5) if (i in (0, 4)) + (j in (0, 4)) < 2]  # the ball: 5x5, corners cut
def layout(lv):  # the bricks for level lv: a different pattern each level, tougher top rows later on
    k = lv % 6
    for r in range(ROWS):
        for c in range(COLS):
            on = k == 0 or k == 1 and abs(2 * c - 11) <= 2 * r + 1 or k == 2 and (r + c // 2) % 2 == 0 or k == 3 and c % 3 != 1 or k == 4 and (c + r) % 4 != 0 or k == 5 and (r in (0, 5) or c in (0, 11) or r in (2, 3) and 4 <= c <= 7)
            br[r * COLS + c] = on and (2 if r < (lv + 1) // 3 else 1)
def scene(a, b, t, e):  # paint the field and bricks in columns a to b-1, rows t to e-1, just after clear_screen; white needs no painting
    for x, y, w, h, c in [(a, t, b - a, e - t, FIELD)] + [(i % COLS * 32 + 1, TOP + i // COLS * 10, BW, BH, (HARD if br[i] > 1 else ROWC)[i // COLS]) for i in range(COLS * ROWS) if br[i]]:
        if c != WHITE: x0, y0 = max(a, x), max(t, y); rect(x0, y0, min(b, x + w) - x0, min(e, y + h) - y0, c)  # the field, then bricks on it
def hit(x, y):  # the brick the ball overlaps with its top left at x, y, or -1
    for px, py in ((x, y), (x + 4, y), (x, y + 4), (x + 4, y + 4)):
        q, g = py - TOP, px % 32
        if 0 <= q < 10 * ROWS and q % 10 < BH and 0 < g < 31 and br[q // 10 * COLS + px // 32]: return q // 10 * COLS + px // 32
    return -1
CAPS = "WS+"  # capsules: W a wider paddle, S a slower ball, + one more ball
def smash(i, p, cap):  # the ball hits brick i: it loses a hit, then goes, scoring for player p; sometimes a capsule drops from it (cap: the falling one)
    br[i] -= 1; r = i // COLS
    rect(i % COLS * 32 + 1, TOP + r * 10, BW, BH, ROWC[r] if br[i] else FIELD)
    if not br[i]:
        score[3 * p] += PTS[r]
        if not cap and random() < 0.16: cap[:] = [i % COLS * 32 + 10, TOP + r * 10, int(random() * 3), 0]  # x, y, kind, y drawn at (0: not yet)
def capsule(cap, px, w):  # move the falling capsule down; returns its kind if the paddle catches it (then it's gone), else -1
    x, y, c, o = cap; ny = y + 1.5; f = FM["small"]
    if o: (scene if o < TOP + 10 * ROWS else lambda a, b, t, e: rect(a, t, b - a, e - t, FIELD, 1))(x, x + 12, o, o + 9)  # paint it out: bricks may be behind it
    if o + 9 > PY: paddle(-1, px, w, PY)  # (it was over the paddle's row)
    if ny + 9 >= PY and x + 12 > px and x < px + w: cap[:] = []; return c
    if ny > PY + 5: cap[:] = []; return -1
    rect(x, int(ny), 12, 9, (ACCENT, ROWC[4], BAD)[c], 1); draw_string(x + 3, int(ny) + (9 - f[2]) // 2 - f[1], CAPS[c], BG, "small"); cap[1], cap[3] = ny, int(ny); return -1
def paddle(a, b, w, y0, sp=set_pixel):  # move the paddle at row y0 from left end a to b (a < 0: just draw it); only changed columns
    for x in (range(b, b + w) if a < 0 else range(min(a, b), max(a, b) + w)):
        if b <= x < b + w:
            if a < 0 or not a <= x < a + w or x in (a, a + w - 1, b, b + w - 1):  # new, or an end (ends are rounded)
                e = x == b or x == b + w - 1
                for y in range(y0, y0 + 5): sp(x, y, FIELD if e and (y == y0 or y == y0 + 4) else PAD)
        else:
            for y in range(y0, y0 + 5): sp(x, y, FIELD)
def ball(o, n, sp=set_pixel):  # move the ball from top left o to n (0: off screen), painting only the pixels that change
    O, N = {}, {}
    if o:
        for i, j in SHB: O[(o[0] + i, o[1] + j)] = 1
    if n:
        for i, j in SHB: N[(n[0] + i, n[1] + j)] = 1
    for p in O:
        if p not in N: sp(p[0], p[1], FIELD)
    for p in N:
        if p not in O: sp(p[0], p[1], BALL)
def bar(lv, lives, cur):  # the top bar: score(s), level and balls left; only what changed (2 players: whose turn it is lit up)
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s in ((0, "P1 %d" % score[0]), (1, "LEVEL %d" % (lv + 1)), (2, "P2 %d" % score[3])) if TWO else ((0, "SCORE %d" % score[0]), (1, "LEVEL %d" % (lv + 1))):
        c = ACCENT if TWO and k == 2 * cur else TEXT
        if not SHOWN[k] or SHOWN[k][0] != s or SHOWN[k][3] != c:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w, c)
    for p in range(1 + TWO):  # balls: 1 player at the right; 2 players next to each score
        if SHOWN[3 + p] != lives[p]:
            for i in range(5):
                x = (W - 11 - 8 * i, 62 + 8 * i, W - 66 - 8 * i)[p + TWO]
                for a, b in SHB: set_pixel(x + a, 4 + b, BALL if i < lives[p] else PANEL)
            SHOWN[3 + p] = lives[p]
def redraw(px, w, lv, lives, cur):  # the whole play screen
    clear_screen(); scene(0, W, STRIP, H); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0, -1, -1]; bar(lv, lives, cur); paddle(-1, px, w, PY)
def hud(a, b, la, lb):  # the bricks in a window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT); paddle(-1, 64, 44, PY); ball(0, (98, 140))
    frame("BRICK SMASH", a, b, la, lb)  # (gameui.py: BG round the window, its corners, the title and the two stats)
def message(lines):  # three lines in a box in the middle of the screen; waits for OK
    m, f = FM["medium"], FM["small"]; h = 66 - m[2] - 2 * f[2]; g, t = h // 4, (H - 66) // 2; y = t + (h - 2 * g) // 2 - g
    rbox(W // 2 - 90, t, 180, 66, PANEL)
    for i in range(3):  # the three lines' ink evenly spaced in the box
        z = (m, f, f)[i]; y += g; ctext(W // 2, y - z[1], lines[i], (ACCENT, TEXT, DIM)[i], "small" if i else "medium"); y += z[2]
    show_screen(); press(OK + BACK)
def level(lv, lives, p, L=None):  # player p plays on at level lv (the bricks are already laid); lives: each player's balls (changed here)
    w, s0 = max(28, 48 - 4 * lv), min(3.4, 2.2 + 0.2 * lv)  # paddle width, ball speed: pixels a frame   returns 1: cleared,
    px, held, stuck, ob, spd, fx, fy, vx, vy, cap = (W - w) // 2, 0, 1, 0, s0, 0.0, 0.0, 0.0, 0.0, []  # 0: missed and the turn or game is over, -1: quit; cap: a falling capsule
    if L: px, stuck, spd, fx, fy, vx, vy, cap, w = L; cap[3:] = [0] if cap else []
    AT[0] = lambda: (px, stuck, spd, fx, fy, vx, vy, cap, w)
    again = keep(lambda: redraw(px, w, lv, lives, p), 1); again()  # (the killswitch draws it with the paddle where it is now)
    while True:
        k = rd()
        if k in BACK:
            if pause(lv): return -1
            again(); ob = 0
        held = held + 1 if k in LEFT + RIGHT else 0  # held a while: the paddle speeds up
        n = max(0, min(W - w, px + (5 if held < 6 else 9) * ((k in RIGHT) - (k in LEFT))))
        if n != px: paddle(px, n, w, PY); px = n
        c = capsule(cap, px, w) if cap else -1
        if c == 0 and w < 64: rect(px, PY, w, 5, FIELD, 1); w += 12; px = max(0, min(W - w, px - 6)); paddle(-1, px, w, PY)  # W: wider
        elif c == 1: f = max(0.6, (spd - 0.7) / spd); spd, vx, vy = spd * f, vx * f, vy * f  # S: slower
        elif c == 2: lives[p] = min(5, lives[p] + 1); bar(lv, lives, p)  # +: one more ball
        if stuck:  # the ball sits on the paddle until it's launched
            fx, fy = px + w // 2 - 2.0, PY - 5.0
            if k in GO: stuck = 0; a = random() * 0.8 - 0.4; vx, vy = spd * sin(a), -spd * cos(a)
        else:
            nx = fx + vx  # move sideways, then up/down; a brick in the way turns the ball back
            if nx < 0: nx, vx = -nx, -vx
            elif nx > W - 5: nx, vx = 2 * (W - 5) - nx, -vx
            j = hit(int(nx), int(fy))
            if j < 0: fx = nx
            else: vx = -vx; smash(j, p, cap)
            ny = fy + vy
            if ny < STRIP: ny, vy = 2 * STRIP - ny, -vy
            i = hit(int(fx), int(ny)); bx = int(fx)
            if i >= 0: vy = -vy; smash(i, p, cap); spd = min(s0 + 1.2, spd + 0.02)
            elif vy > 0 and fy + 4 < PY <= ny + 4:  # down to the paddle's top
                if bx + 4 >= px and bx < px + w:  # off at an angle set by where it hit: up to 60 degrees from straight up
                    a = max(-1.0, min(1.0, (bx + 2 - px - w / 2) / (w / 2 + 2))) * 1.05 + random() * 0.12 - 0.06  # (a little nudge: no endless straight up and down)
                    fy, vx, vy = PY - 5.0, spd * sin(a), -spd * cos(a)
                else:  # missed: with 2 players, the other one's turn if they have balls left
                    ball(ob, 0); ob, stuck = 0, 1; lives[p] -= 1; bar(lv, lives, p); show_screen(); sleep(0.6)
                    if cap: cap[3] and scene(cap[0], cap[0] + 12, cap[3], cap[3] + 9); cap[:] = []  # a falling capsule goes with the ball
                    if not lives[p] or TWO and lives[1 - p]: return 0
                    continue
            else: fy = ny
            if i >= 0 or j >= 0:
                bar(lv, lives, p)
                if not max(br):  # cleared: a bonus for each ball left, and one more ball
                    ball(ob, (int(fx), int(fy))); b = 50 * lives[p] * (lv + 1); score[3 * p] += b; lives[p] = min(5, lives[p] + 1)
                    bar(lv, lives, p); AT[0] = 0; message(("LEVEL %d CLEAR!" % (lv + 1), "+%d  (%s %d)" % (b, ("score", "P1", "P2")[p + TWO], score[3 * p]), "OK: next level"))
                    return 1
        n = (int(fx), int(fy))
        if n != ob: ball(ob, n); ob = n
        show_screen(); sleep(TICK * PACE)
def pause(lv):  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], score[3], "P1", "P2") if TWO else hud(score[0], lv + 1, "SCORE", "LEVEL"); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def game(two, R=None):  # one game (R: carry on one left with HOME); 2 players take turns, each on their own bricks, until both run out of balls; True to play again
    global TWO
    TWO, p, lvs, lives = two, 0, [0, 0], [3, 3 * two]; score[0] = score[3] = 0; layout(0); walls, L = [br[:], br[:]], None
    if R:
        p, lvs, lives, walls, br[:], score[:], L = R[1:]
        if not max(br): lvs[p] += 1; layout(lvs[p])  # (left on the LEVEL CLEAR message)
        if lives[p] < 1 < 1 + lives[1 - p]: walls[p] = br[:]; p = 1 - p; br[:], L = walls[p], None  # (left as player p lost their last ball)
    live(lambda: (TWO, p, lvs, lives, walls, br[:], score[:], AT[0] and AT[0]()))
    while max(lives) > 0:
        r = level(lvs[p], lives, p, L); L, AT[0] = None, 0
        if r < 0: return False
        if r: lvs[p] += 1; layout(lvs[p]); continue
        if not max(lives): break
        walls[p] = br[:]; p = 1 - p; br[:] = walls[p]  # swap walls: the other player carries on where they left off
        message(("PLAYER %d'S TURN" % (p + 1), "P1 %d    P2 %d" % (score[0], score[3]), "OK: play"))  # (the screen still shows the last wall)
    live()  # (over: HOME in the menu below mustn't bring it back with no balls)
    if two:
        d = score[0] - score[3]; hud(score[0], score[3], "P1", "P2")
        status("P1 WINS!" if d > 0 else "P2 WINS!" if d < 0 else "A DRAW!", ACCENT, 0); status("Levels: P1 %d, P2 %d" % (lvs[0] + 1, lvs[1] + 1), TEXT, 1)
    else:
        score[1], score[2] = max(score[1], score[0]), score[0]
        hud(score[0], score[1], "SCORE", "BEST"); status("GAME OVER", ACCENT, 0); status("Reached level %d" % (lvs[0] + 1), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
AT = [0]  # the level being played: a function giving where the ball and paddle are
SAVE = (("score", 1), "th")  # what the home screen's save code keeps (homesave.py brings it back after leaving the Python app)
def main():
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel = 0
    while True:
        layout(0); hud(score[1], score[2], "BEST", "LAST")
        R = kept()
        if R:  # left with HOME: straight back into it
            n = R[0]; again = game(n, R); live()
            while again: again = game(n); live()
            continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            keep(rect)(PX, ROW, PW, 22, BG); n = menu(("1 PLAYER", "2 PLAYERS", "BACK"), 0)  # (row 0 is left empty)
            while 0 <= n < 2 and game(n): live()
            live()
hud, ball, status, item, controls, message = keep(hud, 1), keep(ball, re=lambda o, n: ball(0, n)), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls), keep(message)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
