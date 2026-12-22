# ROAD HOP (fx-CG100) ^ v < > or 8 2 4 6: hop  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("hop.py is for the calculator. On a PC run hop_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import randint, random
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("^ v < >", "hop"), ("8 2 4 6", "hop"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Ride the logs, dodge the cars.", "Coins: +5. Every 3rd screen: a life.")
PACE = 0.13  # waits inside play and key loops were tuned when sleep() ran 0.13x real time: keep that feel
HELD = 0.0085  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd) to match
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits, killswitch, frame and rd every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
TOP, LH, NR, CW, M = 12, 15, 12, 16, 72  # top bar height, lane height, lanes, a hop sideways; how far things go off screen before coming back
OK, BACK, WHITE, INK = (95, 24), (64, 22), (255, 255, 255), (20, 20, 20)
DIRS = {14: (0, -1), 62: (0, -1), 34: (0, 1), 82: (0, 1), 23: (-1, 0), 71: (-1, 0), 25: (1, 0), 73: (1, 0)}  # ^ 8 v 2 < 4 > 6
THEMES = ("1e4628 0f2814 2a2e3a 8c8c96 1e3c6e 8c5a32 eb4650 3c78dc f0c850 ffe6a0", "b4d78c 5a8c3c 8c8c8c f0f0f0 78b4e6 a0703c c83c3c 3c64b4 e07828 fff0b4",  # own colours: grass, tree, road, road line,
          "6e8c3c 3c5a1e 4a3c32 c8b496 3c6e8c 7a4a24 e65a46 6e96c8 f0c850 ffe6b4", "3c7832 1e461e 323a34 a0a8a0 285a78 6e4628 eb5a46 5a96c8 f0dc50 ffe68c",  # water, log, 3 cars, the hopper
          "50a064 2a6e3c 283c4a 8cb4c8 145a96 8c6440 ff6e6e f0d250 a08cf0 fff0c8", "a0e6b4 5ab478 c8b4c0 ffffff 96d2f0 c8966e e65a78 6e8cdc f09650 fff096",
          "5a6e3c 323c1e 3c283c c896a0 46467a 8c5032 ff4664 6e78e6 ff8c50 ffd2a0", "0c3c14 06200a 0a140a 289646 0a1e3c 1e5a28 ff5032 b4ff3c 50ff78 b4ff3c",
          "505050 2a2a2a 1e1e1e 969696 3c3c3c 787878 f0f0f0 b4b4b4 d2d2d2 ffffff")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, GRASS, TREE, ROAD, LINE, WATER, TIMBER, CARS, HERO, SEL
    th = n; TN, c = colours(n); BG, PANEL, TEXT, DIM, ACCENT, BAD, GRASS, TREE, ROAD, LINE, WATER, TIMBER = c[:12]; CARS, HERO = c[12:15], c[15]
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
set_theme(0)
K, SHOWN = [0, 0], [0, 0, 0]  # best and last score (kept between games; save codes keep the best); what the top bar shows
SAVE = (("K", 0), "th")  # what the home screen's save code keeps
def ly(r): return TOP + r * LH  # lane r's top (0: the top lane, NR - 1: the bottom one)
def lanes(lv):  # a new screen of lanes for level lv: [kind (0 grass, 1 road, 2 river), steps it waits between moves, step (+ right, - left), things [x, width, colour]]
    L, r, d = [[0, 0, 0, [], -1] for i in range(NR)], NR - 2, 1  # the top and bottom lanes are grass, without trees; the last item: a coin's x on grass (-1: none)
    while r > 0:
        k = randint(1, 2) if L[r + 1][0] == 0 or random() < 0.4 else 0  # after grass: road or river; after those, mostly a rest on the grass
        for i in range(min(r, randint(1, (2, min(4, 2 + lv // 2), min(3, 1 + lv // 2))[k]))):  # how many lanes of it: more as the levels go up
            d = -d; p = max(1, randint(2, 5) - lv // 3) + (k == 2); T = []  # p: how many ticks between steps: smaller is quicker
            if k == 0: T = [[c * CW + 2, 12, 0] for c in range(W // CW) if random() < 0.18 and c != W // CW // 2]  # trees (never in the middle column)
            else:
                n = randint(2, 3) + (k == 1 and lv > 2); g = (W + M) // n  # n things spread evenly round the loop
                for j in range(n): w = (randint(2, 4) * 8 if randint(0, 3) else 48) if k == 1 else randint(6, 8) * 8; T.append([j * g + randint(0, max(0, g - w - 40)) - M // 2, w, CARS[randint(0, 2)] if k == 1 else TIMBER])
            c = [x * CW for x in range(W // CW) if not [1 for o in T if o[0] <= x * CW + 8 < o[0] + o[1]]] if k == 0 and random() < 0.6 else []  # a coin, not under a tree
            L[r] = [k, p, 2 * d, T, c[randint(0, len(c) - 1)] if c else -1]; r -= 1
            if r < 1: break
    return L
def paint(L, r, a, b):  # columns a to b-1 of lane r: the ground, then whatever is on it there
    a, b = max(0, a), min(W, b)
    if a >= b: return
    k, p, v, T, cx = L[r]; y = ly(r); rect(a, y, b - a, LH, (GRASS, ROAD, WATER)[k])
    if a < cx + CW and cx < b and cx >= 0: rect(cx + 5, y + 4, 6, 7, ACCENT); rect(cx + 4, y + 5, 8, 5, ACCENT); rect(cx + 7, y + 5, 2, 5, mix(ACCENT, WHITE, 0.5))  # a coin
    if k == 1 and L[r - 1][0] == 1:  # a dashed line between two road lanes
        for x in range(a - a % 16, b, 16): rect(max(a, x), y, min(b, x + 8) - max(a, x), 1, LINE)
    for x, w, c in T:
        x0, x1 = max(a, x), min(b, x + w)
        if x0 < x1:
            if k == 0: rect(x0, y + 2, x1 - x0, LH - 4, TREE)
            else: rect(x0, y + 3 - (k == 2), x1 - x0, LH - 6 + 2 * (k == 2), c)
def scene(L):  # every lane
    for r in range(NR): paint(L, r, 0, W)
def hero(x, r, c=None):  # the hopper at x in lane r: a round body, two eyes and a beak
    y = ly(r); c = c or HERO; rect(x + 3, y + 3, 10, 9, c); rect(x + 4, y + 2, 8, 11, c)
    rect(x + 5, y + 4, 2, 2, INK); rect(x + 9, y + 4, 2, 2, INK); rect(x + 7, y + 7, 2, 2, ACCENT)
def move(L, r, hx, hr):  # lane r moves one step: each thing paints its front edge and wipes its back one; the hopper rides a log
    k, p, v, T = L[r][:4]; y, bg, t, h = ly(r), (ROAD, WATER)[k - 1], 3 - (k == 2), LH - 6 + 2 * (k == 2)
    for o in T:
        x, w = o[0], o[1]
        if v > 0: rect(x, y + t, v, h, bg); rect(x + w, y + t, v, h, o[2])
        else: rect(x + w + v, y + t, -v, h, bg); rect(x + v, y + t, -v, h, o[2])
        o[0] = x + v
        if v > 0 and o[0] >= W: o[0] -= W + M  # gone off one side: round to the other, out of sight
        elif v < 0 and o[0] + w <= 0: o[0] += W + M
    if hr == r and k == 2: paint(L, r, hx, hx + CW); hx += v; hero(hx, r)  # carried along
    elif hr == r: hero(hx, r)  # (a car went over it: hit() ends it)
    return hx
def hit(L, x, r):  # is the hopper at x in lane r caught: by a car, in the water or carried off the screen?
    k, p, v, T = L[r][:4]
    if k == 1: return [1 for o in T if o[0] < x + 13 and x + 3 < o[0] + o[1]]
    return k == 2 and (x < -4 or x > W - 12 or not [1 for o in T if o[0] <= x + 8 < o[0] + o[1]])
def bar(sc, lives, lv):  # the top bar: score, level and lives in the middle, best; only what changed
    f = FM["small"]; y = (TOP - f[2]) // 2 - f[1]
    for k, s, c in ((0, "SCORE %d" % sc, HERO), (1, "LEVEL %d   LIVES %d" % (lv, lives), TEXT), (2, "BEST %d" % max(K[0], sc), ACCENT)):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, y + f[1] - 1, SHOWN[k][2] + 2, f[2] + 2, PANEL)
            w = tw(s, "small"); x = (6, (W - w) // 2, W - 6 - w)[k]; draw_string(x, y, s, c, "small"); SHOWN[k] = (s, x, w)
def hud(a, b, la, lb):  # a little road and river in a window, the title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen()
    for y, h, c in ((10, 34, GRASS), (44, 52, ROAD), (96, 16, GRASS), (112, 50, WATER), (162, 20, GRASS)): rect(8, y, 172, h, c)
    for x in range(8, 180, 16): rect(x, 70, 8, 1, LINE)
    for x, y, w, c in ((20, 50, 34, CARS[0]), (110, 50, 24, CARS[1]), (60, 76, 48, CARS[2]), (150, 76, 30, CARS[0])): rect(x, y, w, 15, c)
    for x, y, w in ((8, 116, 64), (110, 116, 56), (40, 140, 72), (140, 140, 40)): rect(x, y, w, 16, TIMBER)
    rect(30, 18, 12, 14, TREE); rect(140, 22, 12, 14, TREE); hero(86, 6); frame("ROAD HOP", a, b, la, lb)
def play(R=None):  # one game (R: carry on a round left with HOME); returns the score, or -1 if left from the pause menu
    lv, sc, lives = 1, 0, 3; L = lanes(lv); hx, hr, far, tk = W // 2, NR - 1, NR - 1, [0] * NR  # far: the furthest lane reached on this screen; tk: each lane's ticks
    if R: lv, sc, lives, L, hx, hr, far, tk = R
    live(lambda: (lv, sc, lives, L, hx, hr, far, tk))
    def draw(): clear_screen(); scene(L); hero(hx, hr); rect(0, 0, W, TOP, PANEL); SHOWN[:] = [0, 0, 0]; bar(sc, lives, lv)
    again = keep(draw, 1); again(); show_screen(); last = getkey()
    while True:
        k = rd(); new_key = k != last; last = k; dead = 0
        if k in BACK and new_key:
            if pause(again): return -1
            again(); show_screen(); last = getkey(); continue
        if k in DIRS and new_key:
            d = DIRS[k]; r2, x2 = hr + d[1], hx + d[0] * CW
            if L[r2 % NR][0] != 2: x2 = (x2 + CW // 2) // CW * CW  # on land, back in line with the columns
            if 0 <= r2 < NR and 0 <= x2 <= W - CW and not (L[r2][0] == 0 and [1 for o in L[r2][3] if o[0] <= x2 + 8 < o[0] + o[1]]):  # (not into a tree)
                paint(L, hr, hx, hx + CW); hx, hr = x2, r2
                if L[hr][4] == hx: L[hr][4] = -1; sc += 5; paint(L, hr, hx, hx + CW); bar(sc, lives, lv)  # a coin picked up
                hero(hx, hr)
                if hr < far: far = hr; sc += 1; bar(sc, lives, lv)
                if hr == 0:  # across: the next screen, a little quicker
                    show_screen(); sleep(0.3); lv += 1; sc += 5; lives = min(5, lives + (lv % 3 == 1)); L = lanes(lv); hx, hr, far = (hx + CW // 2) // CW * CW, NR - 1, NR - 1; again()  # every 3rd screen: a life
            show_screen()
        moved = 0
        for r in range(1, NR - 1):
            if L[r][0]:
                tk[r] += 1
                if tk[r] >= L[r][1]: tk[r] = 0; hx = move(L, r, hx, hr); moved = 1
        dead = hit(L, hx, hr)
        if moved: show_screen()
        if dead:  # the hopper flashes, then starts this screen again from the bottom
            for i in range(6): hero(hx, hr, (BAD, HERO)[i % 2]); show_screen(); sleep(0.12)
            lives -= 1
            if not lives: return sc
            paint(L, hr, hx, hx + CW); hx, hr, far = W // 2, NR - 1, NR - 1; hero(hx, hr); bar(sc, lives, lv); show_screen()
        sleep(0.01 * PACE)
def pause(again):  # returns True to leave the game; again: draws the game as it is (in a new theme)
    sel = 0
    while True:
        status("PAUSED", ACCENT, 0)
        sel = menu(("RESUME", "THEME: " + TN, "MAIN MENU"), sel)
        if sel != 1: return sel == 2
        set_theme((th + 1) % len(THEMES)); again()
def game(R=None):  # one game; True to play again
    sc = play(R); live()
    if sc < 0: return False
    new = sc > K[0]; K[1] = sc
    if new: K[0] = sc
    hud(sc, K[0], "SCORE", "BEST"); status("NEW BEST!" if new else "GAME OVER", ACCENT, 0); status("Out of lives", TEXT, 1)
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
            while game(): pass
hud, stat, status, item, controls = keep(hud, 1), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
