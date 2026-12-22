# PADDLE BALL (fx-CG100) ^/v or 8/2: move your paddle  2 players: SHIFT/0 left, TOOLS/EXE right  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("paddle.py is for the calculator. On a PC run paddle_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sin, cos
from random import random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("^ v 8 2", "move paddle"), ("SHIFT 0", "2P: left paddle"), ("TOOLS EXE", "2P: right paddle"),
        ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Where the ball hits sets its angle;", "a moving paddle adds spin.")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
TICK = 0.01  # the wait after each frame of play (times PACE): raise it to slow the game down, lower it to speed it up
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
STRIP, PH, NX, WN = 14, 32, 191, [7]  # top bar height, paddle height, net's left column, points to win (a list: kept in save codes)
XS, MIDY, OK, BACK, WHITE = (6, 374), 103, (95, 24), (64, 22), (255, 255, 255)  # each paddle's left column, middle of the court
UP, DN = ((31, 14, 62), (36,)), ((91, 34, 82), (95,))  # up, down: P1 SHIFT 0 (or ^ v 8 2), P2 TOOLS EXE; with the CPU, any
LV = (("EASY", 1.5, 16, 0), ("MEDIUM", 2.2, 12, 1), ("HARD", 3.0, 21, 2))  # CPU: name, paddle speed, aim error, how it aims
THEMES = ("0a0c1a 50b4ff eb4650 ffffff 3a4066", "ffffff 3c78b4 c8505a 463a30 c8beb0", "140e0a 78b4ff ff7864 fff0dc 4a3628",  # this game's own colours, in COMMON's order: field, left paddle, right paddle, ball, net
    "08120c 78c8ff f0c850 ffffff 284230", "04121e 3cdcd2 ffaa5a ffffff 1e4660", "fff4f8 3c64d2 c8326e 782850 f0b4cc",
    "1e0e24 ffd25a ff4664 ffffff 5a2d50", "000000 50ff78 50ff78 b4ff3c 145a1e", "000000 e6e6e6 e6e6e6 ffffff 505050")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD, PADC, BALL, NET, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, FIELD), PADC, BALL, NET = t[0], c[:7], c[7:9], c[9], c[10]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
score, stats, RL, SHOWN = [0, 0], [0, 0], [0], [0, 0, 0]  # score: left, right; stats: wins, losses against the CPU; RL: longest rally; top bar
SHB = [(i, j) for j in range(5) for i in range(5) if (i in (0, 4)) + (j in (0, 4)) < 2]  # the ball: 5x5, corners cut
def scene(a, b, t, e, nx):  # paint the field in columns a to b-1, rows t to e-1, with the dashed net in columns nx, nx+1, just after clear_screen
    if FIELD != WHITE: rect(a, t, b - a, e - t, FIELD)  # (white needs no painting)
    for y in range(t - t % 12 + 6, e, 12): rect(max(a, nx), max(t, y), min(b, nx + 2) - max(a, nx), min(e, y + 6) - max(t, y), NET)  # a dash: rows 6-11 of every 12
def bg(x, y): return NET if NX <= x < NX + 2 and y // 6 % 2 else FIELD  # what lies under the ball
def paddle(x, a, b, c, sp=set_pixel):  # move the paddle in columns x to x+3 from top a to b (a < 0: just draw it); only changed rows
    for y in (range(b, b + PH) if a < 0 else range(min(a, b), max(a, b) + PH)):
        if b <= y < b + PH:
            if a < 0 or not a <= y < a + PH or y in (a, a + PH - 1, b, b + PH - 1):  # new, or an end (ends are rounded)
                e = FIELD if y == b or y == b + PH - 1 else c
                sp(x, y, e); sp(x + 1, y, c); sp(x + 2, y, c); sp(x + 3, y, e)
        else:
            for i in range(x, x + 4): sp(i, y, FIELD)
def ball(o, n, sp=set_pixel):  # move the ball from top left o to n (0: off screen), painting only the pixels that change
    O, N = {}, {}
    if o:
        for i, j in SHB: O[(o[0] + i, o[1] + j)] = 1
    if n:
        for i, j in SHB: N[(n[0] + i, n[1] + j)] = 1
    for p in O:
        if p not in N: sp(p[0], p[1], bg(p[0], p[1]))
    for p in N:
        if p not in O: sp(p[0], p[1], BALL)
def bar(rl=0):  # the top bar: both scores and the game (or a long rally) in the middle; only what changed
    f = FM["small"]; y = (STRIP - f[2]) // 2 - f[1]
    for k, s, c in ((0, "%s %d" % (NAMES[0], score[0]), PADC[0]), (1, "RALLY %d" % rl if rl > 3 else MID, TEXT), (2, "%s %d" % (NAMES[1], score[1]), PADC[1])):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w)
def redraw(P):  # the whole play screen
    clear_screen(); scene(0, W, STRIP, H, NX); rect(0, 0, W, STRIP, PANEL); SHOWN[:] = [0, 0, 0]; bar()
    for p in (0, 1): paddle(XS[p], -1, int(P[p][0]), PADC[p])
def hud(a, b, la, lb):  # a little court in a window, title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); scene(8, 180, 10, BOT, 93); paddle(16, -1, 50, PADC[0]); paddle(168, -1, 112, PADC[1]); ball(0, (128, 76))
    frame("PADDLE BALL", a, b, la, lb)  # (gameui.py: BG round the window, its corners, the title and the two stats)
def aim(cpu, fx, fy, vx, vy):  # where the CPU wants its paddle's middle
    L = LV[cpu]
    if vx <= 0 or not L[3] and fx < NX: return MIDY  # the ball is going away (easy: or is still in your half)
    if L[3] < 2: return fy + 2.5  # medium: follow the ball
    y, h = fy + vy * (XS[1] - 5 - fx) / vx - STRIP, H - 5 - STRIP  # hard: work out where it will arrive, bounces and all
    y %= 2 * h
    return STRIP + (2 * h - y if y > h else y) + 2.5
def play(cpu, R=None):  # one game (R: carry on one left with HOME), first to WIN points; cpu: CPU level for the right paddle, -1 for 2 players; returns the winner, -1: quit
    P = [[MIDY - PH / 2, 0, 0], [MIDY - PH / 2, 0, 0]]  # each paddle: top, frames its keys have been held, how far it moved this frame (spin)
    score[0] = score[1] = 0; srv, ob, err, rl = int(random() * 2), 0, 0.0, 0  # srv: the side the next serve goes to; rl: hits in this rally
    fx, fy, vx, vy, t, spd = NX - 1.5, 60 + random() * 80, 0.0, 0.0, 0, 0
    if R: P, score[:], srv, err, rl, fx, fy, vx, vy, t, spd = R
    live(lambda: (cpu, (P, score[:], srv, err, rl, fx, fy, vx, vy, t, spd)))
    if max(score) >= WN[0]: return int(score[1] > score[0])  # (AC stopped it on the last point)
    redraw(P)
    while True:
        k = rd(); t += 1
        if k in BACK:
            if pause(): return -1
            redraw(P); ob = 0
        side = srv if not spd else int(fx + 2.5 >= W / 2)  # the half the ball is in (waiting: the half it will go to)
        for p in (0, 1):
            q = P[p]; n = q[0]
            if p and cpu >= 0:  # the CPU heads for the ball at its own speed, a little off target
                d = aim(cpu, fx, fy, vx, vy) + err - n - PH / 2
                if abs(d) > 2: n += max(-LV[cpu][1], min(LV[cpu][1], d))
            else:  # held a while: a paddle speeds up; 2 players: only one key reads at a time, so only the side the ball is on moves
                u, v = (UP[0] + UP[1], DN[0] + DN[1]) if cpu >= 0 else (UP[p], DN[p]) if p == side else ((), ())
                q[1] = q[1] + 1 if k in u + v else 0
                n += (4 if q[1] < 6 else 7) * ((k in v) - (k in u))
            n = max(STRIP, min(H - PH, n))
            if int(n) != int(q[0]): paddle(XS[p], int(q[0]), int(n), PADC[p])
            q[2] = n - q[0]; q[0] = n
        if not spd:  # the ball waits by the net a moment, then goes to srv's side
            if t > 45: spd = 2.6; a = random() - 0.5; vx, vy = spd * cos(a) * (2 * srv - 1), spd * sin(a); err = (random() * 2 - 1) * LV[cpu][2]
        else:
            if spd < 5.5: a = min(5.5, spd + 0.002) / spd; spd, vx, vy = spd * a, vx * a, vy * a  # the ball speeds up as it goes
            nx, ny = fx + vx, fy + vy
            if ny < STRIP: ny, vy = 2 * STRIP - ny, -vy
            elif ny > H - 5: ny, vy = 2 * (H - 5) - ny, -vy
            m = 0 if vx < 0 and nx < XS[0] + 4 <= fx else 1 if vx > 0 and fx + 5 <= XS[1] < nx + 5 else -1  # a paddle's face reached
            if m >= 0 and ny + 5 > P[m][0] and ny < P[m][0] + PH:  # off at an angle set by where it hit: up to 57 degrees
                a = max(-1.0, min(1.0, (ny + 2.5 - P[m][0] - PH / 2) / (PH / 2 + 2))); spd = min(5.5, spd + 0.1)
                a = max(-1.1, min(1.1, a + P[m][2] * 0.06))  # spin: a paddle moving as it hits pushes the ball its way
                vx, vy, nx = spd * cos(a) * (1 - 2 * m), spd * sin(a), (XS[0] + 4.0, XS[1] - 5.0)[m]
                err = (random() * 2 - 1) * LV[cpu][2]; rl += 1; RL[0] = max(RL[0], rl); rl > 3 and bar(rl)
            fx, fy = nx, ny
            if fx < -5 or fx > W:  # out: a point to the other side, who then gets served at
                w = int(fx < 0); ball(ob, 0); ob = 0; score[w] += 1; rl = 0; bar(); srv, fx, fy, vx, vy, t, spd = 1 - w, NX - 1.5, 60 + random() * 80, 0.0, 0.0, 0, 0
                for p in (0, 1): paddle(XS[p], -1, int(P[p][0]), PADC[p])  # (the ball may have run over one)
                show_screen(); sleep(0.5)
                if score[w] >= WN[0]: return w
        n = (int(fx), int(fy))
        if n != ob: ball(ob, n); ob = n
        show_screen(); sleep(TICK * PACE)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(score[0], score[1], NAMES[0], NAMES[1]); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES))
def mode(cpu):  # who plays the right paddle: the CPU at level cpu, or (-1) player 2
    global NAMES, MID
    NAMES, MID = (("YOU", "CPU"), "%s - FIRST TO %d" % (LV[cpu][0], WN[0])) if cpu >= 0 else (("P1", "P2"), "FIRST TO %d" % WN[0])
def game(cpu, R=None):  # one game; True to play again
    w = play(cpu, R); live()
    if w < 0: return False
    if cpu >= 0: stats[w] += 1
    hud(score[0], score[1], NAMES[0], NAMES[1])
    status(("YOU WIN!", "CPU WINS!")[w] if cpu >= 0 else "P%d WINS!" % (w + 1), ACCENT, 0); status("%s  Best rally %d" % (MID.split(" - ")[-1], RL[0]), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
SAVE = ("stats", "th", "WN", "RL")  # what the home screen's save code keeps (homesave.py brings it back after leaving the Python app)
def main():
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel, cs = 0, 1; WN[0] = WN[0] if WN[0] in (3, 5, 7, 11) else 7  # (a save code from before the choice)
    while True:
        hud(stats[0], stats[1], "WINS", "LOSSES")  # against the CPU, this session
        R = kept()
        if R:  # left with HOME: straight back into it
            c = R[0]; mode(c); again = game(*R)
            while again: again = game(c)
            continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            n = menu(("CPU: EASY", "CPU: MEDIUM", "CPU: HARD", "2 PLAYERS"), cs); j = 0
            while n >= 0:  # START, or change the points to win
                j = menu(("START", "FIRST TO: %d" % WN[0]), j)
                if j != 1: break
                WN[0] = (3, 5, 7, 11)[((3, 5, 7, 11).index(WN[0]) + 1) % 4]
            if n >= 0 and j == 0:
                cs, c = n, (n if n < 3 else -1); mode(c)
                while game(c): pass
redraw, hud, ball, status, item, controls = keep(redraw, 1), keep(hud, 1), keep(ball, re=lambda o, n: ball(0, n)), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
