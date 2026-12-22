# BOOM VALLEY (fx-CG100) 1 player or 2 (take turns). arrows: aim/power  4/6 8/2: x5  x: black screen
# |< >|: drive  1: weapon (normal, heavy, triple)  OK/EXE: fire  DEL: pause (in menu: quit)
try: from casioplot import *
except ImportError: print("boom.py is for the calculator. On a PC run boom_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sin, cos, sqrt, pi; from random import randint, random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > ^ v", "aim, power"), ("4 6 8 2", "steps of 5"), ("|< >|", "drive"), ("1", "weapon"), ("OK EXE", "fire"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Wind pushes shells. TRIPLE: 3 shots.",);  PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H, TOP, G, K, WK, DT = 384, 192, 28, 0.15, 0.085, 0.003, 0.25  # screen, top bar, physics
PX, PW, BOT, ROW = 188, 188, 182, 82  # menus: panel x and width, window bottom, top button row
OK, BACK, BLACK, GREY, SKY = (95, 24), (64, 22), (0, 0, 0), (120, 120, 120), (255, 255, 255)
YELLOW, ORANGE, RED = (255, 220, 0), (255, 140, 0), (235, 50, 50); COL = ((50, 130, 255), RED)  # COL: tanks
THEMES = ("28aa3c 8c5a28 5a3719", "78a550 af8255 785537", "64aa3c a0703c 5a3c1e", "1e8c3c 6e5a32 3c3219", "3cb48c c8b482 8c7850",  # this game's own colours, in COMMON's order: grass, dirt, dark dirt (the sky stays white)
    "78d296 eb96b9 be6491", "c8a03c c86446 8c3c32", "50ff78 1e6e28 0c3c14", "505050 969696 646464")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, SOIL, DIRT2, SEL
    th, t = n, (COMMON[n] + " " + THEMES[n]).split(); c = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
    TN, (BG, PANEL, TEXT, DIM, ACCENT, BAD, grass, dirt, DIRT2) = t[0], c; SOIL = (grass,) * 3 + (dirt,) * 6; SEL = (20, 20, 20) if sum(ACCENT) > 450 else (255, 255, 255)  # SOIL: ground colour by depth; SEL: text on a picked item
set_theme(0)
ground, tx, ty, sun, score = [0] * W, [0, 0], [0, 0], [352, 0], [0] * 4  # score: won, lost, P1, P2; sun: x, hidden
hp, aim, pw, am, wind, two, trail = [100, 100], [45, 135], [60, 60], [[3, 2], [3, 2]], [0], [0], []  # am: each tank's heavy and triple shots left; trail: shell path
WPN = ("SHELL", "HEAVY", "TRIPLE")  # the weapons: blast radius, damage radius, damage in BLAST
BLAST = ((15, 25, 45), (24, 34, 55), (11, 19, 24))
STEP = {23: (1, 0), 25: (-1, 0), 14: (0, 1), 34: (0, -1), 13: (0, 0), 15: (0, 0),
        71: (5, 0), 73: (-5, 0), 62: (0, 5), 82: (0, -5)}  # aim/power keys, all auto-repeat
def disc(cx, cy, r, c):  # (pixels: the explosion has no pause between rings, so it keeps its speed)
    for y in range(max(TOP, cy - r), min(H, cy + r + 1)): w = int(sqrt(r * r - (y - cy) ** 2)); rect(cx - w, y, 2 * w + 1, 1, c, 1)
def gcol(x, y):
    d = y - ground[x]; sun[1] |= d < 0 and y < 56 and abs(x - sun[0]) < 10  # painted over the sun?
    return SKY if d < 0 else SOIL[d] if d < 9 else SKY if (x + y) % 6 else DIRT2
def col(x, a, b, sp=set_pixel):  # paint rows a to b-1 of column x like draw(1) does, as runs of one colour
    g = ground[x]; sun[1] |= a < 56 and abs(x - sun[0]) < 10
    for lo, hi, c in ((a, g, SKY), (g, g + 3, SOIL[0]), (g + 3, g + 9, SOIL[3])):
        for y in range(max(a, lo), min(b, hi)): sp(x, y, c)
    for y in range(max(a, g + 9), b): sp(x, y, SKY if (x + y) % 6 else DIRT2)  # below the soil: a dot of dark dirt on every sixth row
def sunny():  # draw the sun if something was painted over it
    for r, c in ((9, ORANGE), (7, YELLOW)) if sun[1] else (): disc(sun[0], 46, r, c)
    sun[1] = 0
def foot(x): return min(ground[max(0, x - 5):x + 6])
def make_terrain(game):  # game 0: for the menus, tanks and sun in the window
    p1, p2, p3, f1 = random() * 6.28, random() * 6.28, random() * 6.28, 0.008 + random() * 0.01
    f2, base, hill = 0.02 + random() * 0.02, 125 + randint(-8, 8), 28 * (p3 > 3)
    for x in range(W):
        y = base + 22 * sin(x * f1 + p1) + 10 * sin(x * f2 + p2) + 3 * sin(x * 0.09 + p3)
        ground[x] = int(min(H - 12, max(TOP + 45, y - hill * max(0, 1 - abs(x - 192) / 70.0))))
    tx[0], tx[1], sun[0] = (randint(25, 110), randint(W - 110, W - 25), 352) if game else (40, 132, 160)
    for t in (0, 1): ty[t], hp[t], aim[t] = foot(tx[t]), 100, 45 + 90 * t
def draw(level, a=0, b=W, e=H):  # 0: the tanks, 1: also sky and ground (columns a to b-1, above e), 2: all
    if level:
        clear_screen(); sun[1] = sun[0] < b; sunny(); sp, s, d, k = set_pixel, SOIL[0], SOIL[3], DIRT2
        for x in range(a, b):
            g = ground[x]
            for y in range(g, min(e, g + 3)): sp(x, y, s)
            for y in range(g + 3, min(e, g + 9)): sp(x, y, d)
            for y in range(g + 9 + (-x - g) % 6, e, 6): sp(x, y, k)
    for t in (0, 1):
        c, x, y = COL[t] if hp[t] > 0 else GREY, tx[t], ty[t]
        for a, b, k in (6, 3, BLACK), (7, 5, c), (3, 8, c): rect(x - a, y - b, 2 * a + 1, 3, k)
        for i in (-4, 0, 4): set_pixel(x + i, y - 1, GREY)
        aim_line(t, 0, BLACK)
    if level > 1: rect(0, TOP - 2, W, 2, ACCENT); top(7)  # the message rows are left to bar()
def top(m):  # repaint part of the top bar: 1 left tank's health, 2 right tank's, 4 the wind
    for t in (0, 1):
        if m >> t & 1:  # BG all around the health bar, then the bar in two parts
            x, h = 262 * t, max(0, hp[t]) // 2
            rect(x, 0, 116 + 6 * t, 13, BG)  # (one block: fewer draws; the bar goes over it)
            draw_string(4 + x, 0, ("YOU %d", "CPU %d", "P1 %d", "P2 %d")[t + 2 * two[0]] % max(0, hp[t]), TEXT, "small")
            rect(66 + x, 4, h, 6, COL[t]); rect(66 + x + h, 4, 50 - h, 6, PANEL)
    if m & 4: rect(116, 0, 146, 13, BG); ctext(W // 2, 0, "WIND %s %d" % ("<>"[wind[0] > 0] * ((abs(wind[0]) + 3) // 4), abs(wind[0])), TEXT, "small")
def aim_line(t, line, c):  # barrel (line 0) or dotted aim guide (1), c None: erase
    ca, sa, x0, y0 = cos(aim[t] * pi / 180), sin(aim[t] * pi / 180), tx[t], ty[t] - 6
    for i in range(12, int(15 + pw[t] * 0.45), 3) if line else range(10):
        x, y = int(x0 + ca * i), int(y0 - sa * i)
        if 0 <= x < W and TOP <= y < H: set_pixel(x, y, c or gcol(x, y))
def wipe(t):  # paint tank t and its barrel out
    aim_line(t, 0, None); x, y = tx[t], ty[t]
    for i in range(x - 7, x + 8): col(i, y - (8 if -4 < i - x < 4 else 5), y)
def move(t, d):
    nx = tx[t] + d
    if nx < 8 or nx > W - 9 or abs(nx - tx[1 - t]) < 18 or foot(nx) < ty[t] - 3: return False
    wipe(t); tx[t], ty[t] = nx, foot(nx); return True
def bar(s, c, wait=0):  # message line in the top bar
    rect(0, 13, W, TOP - 15, BG); ctext(W // 2, 13, s.strip(), c, "small"); show_screen()
    for i in range(int(wait * 20)): sleep(0.05); getkey()  # (reading the keys while it waits lets the killswitch work)
def shoot(t, ang, p, show):  # fly a shell: where it stops, and what it hit (g, t, o: off screen)
    ca, sa, acc = cos(ang * pi / 180), sin(ang * pi / 180), wind[0] * WK
    x, y, vx, vy = tx[t] + ca * 10, ty[t] - 6 - sa * 10, ca * p * K, -sa * p * K
    ax, ay, gr, c, add, (x0, x1), (y0, y1) = acc * DT, G * DT, ground, COL[t], trail.append, tx, ty
    for n in range(1, 4001):  # (gravity takes it below the screen long before 4000 steps)
        vx, vy = vx + ax, vy + ay; x, y = x + vx * DT, y + vy * DT
        if x < 0 or x >= W or y >= H: return x, y, 'o'
        if n > 12 and (abs(x - x0) <= 7 and y0 - 9 <= y <= y0 or abs(x - x1) <= 7 and y1 - 9 <= y <= y1): return x, y, 't'
        if y >= gr[int(x)]: return x, y, 'g'
        if show and y >= TOP: set_pixel(int(x), int(y), c); add((int(x), int(y))); n % 8 or show_screen()
    return x, y, 'o'
def boom(x, y, B, dealt):  # a shell bursts at x, y: the blast, the crater, and the damage to each tank (added to dealt)
    (r, R, k), cx, cy = B, int(x), int(y)
    for rr, c in ((r // 3, YELLOW), (2 * r // 3, ORANGE), (r, RED), (r, YELLOW)):
        disc(cx, cy, rr, c); show_screen()
    for i in range(max(0, cx - r), min(W, cx + r + 1)):  # dig, and paint the blast and crater out
        e, g = sqrt(r * r - (i - cx) ** 2), ground[i]
        ground[i] = n = int(min(H - 1, g + max(0, cy + e - max(g, cy - e)))); a, b = max(TOP, cy - int(e)), cy + int(e) + 1
        col(i, min(a, g) if n > g else a, min(H, max(b, n + 9) if n > g else b))
    for t in (0, 1):  # blast damage, and fall damage as the tank settles
        o, e = ty[t], sqrt((tx[t] - x) ** 2 + (ty[t] - 4 - y) ** 2)
        if foot(tx[t]) != o: wipe(t)  # it falls
        ty[t] = foot(tx[t]); v = max(0, ty[t] - o - 8) // 2 + (e < R and int(k * (1 - e / R)) + 5); dealt[t] += v; hp[t] -= v
    draw(0)
def hud(a, b, la, lb):  # valley window, title and two numbers in boxes; callers fill menu rows 0-3
    draw(1, 8, 180, BOT)
    frame("BOOM VALLEY", a, b, la, lb)  # (gameui.py: BG round the window, its corners, the title and the two stats)
def pause():  # returns True to leave the game
    sel = 0
    while True:
        hud(max(0, hp[0]), max(0, hp[1]), ("YOU", "P1")[two[0]], ("CPU", "P2")[two[0]]); status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: break
        set_theme((th + 1) % len(THEMES))
    if sel != 2: full()
    return sel == 2
def wins():  # menu screen with the win counts of the last mode played
    m = 2 * two[0]; hud(score[m], score[m + 1], ("WON", "P1 WINS")[two[0]], ("LOST", "P2 WINS")[two[0]])
def play(skill, turn, R=None):  # skill: CPU spread; turn: who goes first; returns True to play again (R: carry on one left with HOME)
    make_terrain(1)
    for t in (0, 1): am[t][:], pw[t] = [3, 2], 60
    wind[0], shots, px, wp, fuel, mine = randint(-10, 10), 0, None, 0, 20, None
    if R: skill, turn, shots, mine, ground[:], tx[:], ty[:], hp[:], aim[:], pw[:], am[:], wind[:], sun[:] = R
    live(lambda: (skill, turn, shots, px is not None and (px, wp, fuel), ground[:], tx[:], ty[:], hp[:], aim[:], pw[:], [a[:] for a in am], wind[:], sun[:]))
    full()
    while hp[0] > 0 and hp[1] > 0:
        if two[0]: bar("PLAYER %d - YOUR TURN" % (turn + 1), COL[turn], 1)
        if two[0] or turn == 0:
            t, px, wp, held, fuel, k = turn, tx[0], 0, 0, 20, 0
            if mine: (px, wp, fuel), mine = mine, None  # (the turn as it was left)
            last = getkey()
            while k not in OK:  # k = 0 at first: nothing to change, just draw
                if k in BACK:
                    if pause(): return False
                    last = getkey()  # the key that picked RESUME: wait for a new press
                for i in (0, 1): aim_line(t, i, None)
                a, p = STEP.get(k, (0, 0)); aim[t], pw[t] = max(0, min(180, aim[t] + a)), max(1, min(100, pw[t] + p))
                for j in (1, 2, 3) if k == 81 else ():  # the next weapon with shots left
                    if not (wp + j) % 3 or am[t][(wp + j) % 3 - 1]: wp = (wp + j) % 3; break
                if k in (13, 15) and fuel > 0 and move(t, k - 14): fuel -= 1
                draw(0); aim_line(t, 1, COL[t])
                s, k = "P%d  " % (t + 1) * two[0] + "ANG %d  POW %d  MOVE %d  " % (aim[t], pw[t], fuel), 0
                bar(s + (WPN[wp] + "!" if wp else "1: %dH %dT" % tuple(am[t])), COL[t])
                while not (k and (held == 0 or held > 10 and k in STEP)):  # new press, or held
                    sleep(0.03 * PACE); k = rd()
                    held, last = held + 1 if k == last else 0, k
            shots = max(0, shots - (tx[0] != px))
        else:
            px = None
            if random() < 0.5:
                bar("CPU moving...", RED)
                for d in [1 if random() < 0.5 else -1] * randint(6, 20):
                    if not move(1, d): break
                    draw(0); show_screen(); sleep(0.02 * PACE)
                shots = max(0, shots - 1)
            bar("CPU aiming...", RED)
            ang, lo, hi = 180 - randint(40, 68), 5, 100
            for i in range(9):  # try shots without drawing them until one lands on you
                best = (lo + hi) / 2
                x, y, h = shoot(1, ang, best, False)
                if h == 't' and abs(x - tx[0]) < 8: break
                lo, hi = (lo, best) if x < tx[0] else (best, hi)
            p = best + (random() * 2 - 1) * (skill * 0.7 ** shots) + (random() - 0.5) * 2; aim_line(1, 0, None)
            wp = 1 if am[1][0] and random() < 0.3 else 2 if am[1][1] and random() < 0.3 else 0
            aim[1], pw[1] = ang, max(1, min(100, p))
            draw(0); aim_line(1, 1, RED)
            bar("CPU fires" + (" a " + WPN[wp] if wp else "") + "!", RED, 0.7)
        aim_line(turn, 1, None); draw(0); rect(0, 13, W, TOP - 15, BG); sunny()  # guide and message out
        trail.clear(); dealt, Q = [0, 0], (-6, 0, 6) if wp == 2 else (0,)
        if wp: am[turn][wp - 1] -= 1
        for q in Q:  # (TRIPLE: three shells, a little weaker and stronger than set)
            x, y, h = shoot(turn, aim[turn], max(1, min(100, pw[turn] + q)), True)
            if h != 'o': boom(x, y, BLAST[wp], dealt)
            if q == 0: X, Y, Hh = x, y, h
        x, h = X, Hh; d = int(x - tx[1 - turn]) * (1 - 2 * turn)  # how far past (+) or short of (-) the other tank
        sleep(0.4); w = wind[0]
        if randint(0, 2) == 0: wind[0] = randint(-10, 10)
        for i, j in trail: set_pixel(i, j, gcol(i, j))
        sunny(); draw(0); top((dealt[0] > 0) + 2 * (dealt[1] > 0) + 4 * (wind[0] != w))
        s, c = ("".join(("You -%d  ", "CPU -%d  ", "P1 -%d  ", "P2 -%d  ")[o + 2 * two[0]] % dealt[o] for o in (0, 1) if dealt[o])
            + ("" if dealt[1 - turn] else "CPU missed!" if turn > two[0] else "Off screen!" if h == 'o'
               else ("Short by %d" if d < 0 else "Long by %d") % abs(d))), COL[turn]
        shots, turn, px = shots + turn * (1 + (dealt[0] > 0)), 1 - turn, None
        bar(s, c, 1.5)  # (the turn has passed already: HOME during this message keeps that)
    w = (hp[0] > 0) + 2 * (hp[1] > 0)  # 1: left tank won, 2: right tank won, 0: draw
    live()  # (over: HOME in the menu below mustn't bring it back and count it again)
    if w: score[2 * two[0] + w - 1] += 1
    wins(); status((("DRAW!", "YOU WIN!", "YOU LOSE"), ("DRAW!", "P1 WINS!", "P2 WINS!"))[two[0]][w], ACCENT, 0)
    status("Health: %s %d, %s %d" % (("you", "P1")[two[0]], max(0, hp[0]), ("CPU", "P2")[two[0]], max(0, hp[1])), TEXT, 1)
    return menu(("PLAY AGAIN", "MAIN MENU"), 0) == 0
LAST = [1, 0]  # the CPU level and who went first, in the game being played
SAVE = ("score", "th")  # what the home screen's save code keeps (homesave.py brings it back after leaving the Python app)
def main():
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel, lvl, first = 0, 1, 0; make_terrain(0)
    while True:
        wins()
        R = kept()
        if R:  # left with HOME: straight back into it
            lvl, first = LAST
            n = 0 if play(0, 0, R) else -1; live(); first ^= two[0]
            while n >= 0: LAST[:] = [lvl, first]; n, first = 0 if play((40, 20, 8)[lvl], first * two[0]) else -1, first ^ two[0]; live()
            make_terrain(0); continue
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            keep(rect)(PX - 4, ROW, W - PX + 4, 26, BG)  # rows below: covered by the next boxes
            status("How many players?", ACCENT, 1)
            n = menu(("1 PLAYER", "2 PLAYERS"), two[0])
            if n == 0:
                status("How good is the CPU?", ACCENT, 0)
                k = menu(("EASY", "NORMAL", "HARD"), lvl)
                n, lvl = (0, k) if k >= 0 else (-1, lvl)
            if n >= 0: two[0] = n
            while n >= 0:  # in 2 player games, the players take turns going first
                LAST[:] = [lvl, first]; n, first = 0 if play((40, 20, 8)[lvl], first * two[0]) else -1, first ^ two[0]; live()
            make_terrain(0)
hud, status, item = keep(hud, 1), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0])  # the draws the killswitch logs
controls, bar, aim_line = keep(controls), keep(bar, re=lambda s, c, w=0: bar(s, c)), keep(aim_line, 0, lambda a: a[:2], lambda t, i, c: c and aim_line(t, i, c)); full = keep(lambda: draw(2), 1)
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
