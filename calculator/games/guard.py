# TOWER GUARD (fx-CG100) arrows: cursor  OK: build/upgrade  1-6: build  EXE: send wave/speed  DEL: pause  x: black screen
try: from casioplot import *
except ImportError: print("guard.py is for the calculator. On a PC run guard_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from math import sin, cos
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("^ v < >", "move"), ("OK", "build/upgrade"), ("1 - 6", "build tower"), ("EXE", "wave / speed"), ("DEL", "pause / quit"))
TIPS = ("Stop enemies reaching", "the end of the road.")
PACE, REP = 0.13, (24, 5)  # waits inside key loops were tuned when sleep() ran 0.13x real time: keep that feel; REP: a held key's waits before it repeats
HELD, FR = 0.0085, 0  # a key read takes ~8.75 ms with no key down but ~0 with one: pad held reads (rd); FR: a wait each frame (the PC's frames are quicker)
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits, killswitch, frame and rd every game shares
from guarddat import *  # guarddat.py: the maps, towers, upgrades, enemies and waves, and the cell size (CS), columns (NC), rows (NR), top bar (TOP)
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; menus: panel x and width, window bottom, top button row
OK, BACK, GO, WHITE, INK = (95, 24), (64, 22), 95, (255, 255, 255), (20, 20, 20)  # GO: EXE sends the next wave, then changes the speed
MOVE, DIG = {14: (0, -1), 34: (0, 1), 23: (-1, 0), 25: (1, 0)}, (81, 82, 83, 71, 72, 73)  # arrows; the keys 1-6 build that tower
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, GRASS, TUFT, ROAD, WATER, ROCK, TREE, ROOF, SEL, CUR, GC, GROUND, RIP, PAL, FC, SC
    th = n; TN, c = colours(n); BG, PANEL, TEXT, DIM, ACCENT, BAD, GRASS, TUFT, ROAD, WATER, ROCK, TREE, ROOF = c
    SEL = INK if sum(ACCENT) > 450 else WHITE; CUR = INK if sum(GRASS) > 400 else WHITE; GC = (255, 210, 60) if sum(PANEL) < 450 else (170, 115, 0)  # text on a picked item; the cursor; gold
    GROUND, RIP, PAL = (GRASS, ROAD, WATER, GRASS, GRASS, GRASS), mix(WATER, WHITE, 0.3), (ROCK, TREE, ROOF, INK, (110, 75, 40), mix(ROCK, WHITE, 0.35))  # each kind of cell's ground; ripples; scenery
    FC = [hx(f[7]) if f[7] else mix(ROAD, WHITE, 0.55) for f in FOES]; SC = [mix(c, (140, 210, 255), 0.55) for c in FC]  # enemies, and chilled
set_theme(0)
TC = [hx(t[2]) for t in TOWERS]; TD = [mix(c, (0, 0, 0), 0.45) for c in TC]; TE = [hx(t[3][0]) for t in TOWERS]  # towers: colour, edge, emblem
DONE, BW, AUTO, BS, MS = [0] * len(MAPS), [0] * len(MAPS), [0], [0], [0]  # each map: 0 not won, 1 won, 2 won without losing a life; best wave; send waves at once; last tower and map picked
SAVE = ("DONE", "BW", "AUTO", "th")  # what the home screen's save code keeps
TWR, TWS, E, GONE, DOT, Q, SHOWN, PAN, msg, SEEN = {}, [], [], [], [[], []], [], [0] * 4, [0, 0], ["", 0], {}  # towers by cell, in order; enemies; gone; dots shown, to show; spawns; bar; panel rows
FN = TX = TY = 0  # frames drawn (enemies marked with it this frame overlap another one); the tower aiming (for CLOSE)
KEYF = (lambda e: -e[0], lambda e: e[0], lambda e: -e[1], lambda e: (e[4] - TX) ** 2 + (e[5] - TY) ** 2)  # aim at: first, last, strong, close
def setup(m):  # a new game on map m: its cells and roads, no towers or enemies
    global MAP, SEG, LEN, gold, lives, wave, run, spd, T, NW, MUL, cur, lost
    MAP, SEG, LEN = roads(m); M = MAPS[m]; TWR.clear(); TWS[:] = []; E[:] = []; GONE[:] = []; DOT[:] = [[], []]; Q[:] = []; msg[1] = 0; SEEN.clear()
    gold, lives, wave, run, spd, T, NW, MUL, cur, lost = M[2], M[3], 0, 0, 1, 0, M[1], M[4], NC // 2 + NC * 7, 0
    while MAP[cur]: cur += 1  # (the cursor starts on the grass)
def spawn(k, p, d=0, s=0):  # a new enemy k on road p, d hundredths of a pixel along it: [d, health, kind, segment, x, y, drawn x, y, slow, slowed speed, stun, road, hit, brittle, drawn colour, overlap frame]
    if k not in SEEN: SEEN[k] = 1; FOES[k][9] and say(FOES[k][9], 150)  # a new kind of enemy: a tip
    E.append([d, max(1, HP[k] * MUL * (100 + 10 * (wave - 1) + 2 * max(0, wave - 10) ** 2) // 10000), k, s, -99, -99, None, 0, 0, 100, 0, p, 0, 0, 0, 0]); place(E[-1])
def place(e):  # e's x, y from how far along its road it is
    S = SEG[e[11]]; i, d = e[3], e[0] // 100
    while i + 1 < len(S) and d >= S[i + 1][0]: i += 1
    s = S[i]; e[3] = i; e[4] = s[1] + s[3] * (d - s[0]); e[5] = s[2] + s[4] * (d - s[0])
def gone(e, split=0):  # e has died (split: a splitter leaves two blobs) or got through: wipe it next frame
    e[1] = 0; e[6] is None or GONE.append((e[6], e[7], SZ[e[2]]))
    if split and KIND[e[2]] & 2: spawn(0, e[11], e[0], e[3]); spawn(0, e[11], max(0, e[0] - 700), e[3])
def hurt(e, d, p, t):  # tower t hits e for d (p: through armour)
    global gold
    d = d - (0 if p else AR[e[2]]) + (e[13] if e[8] else 0)
    if e[1] > 0 and d > 0:
        e[1] -= d; e[12] |= 1
        if e[1] <= 0: gold += GOLD[e[2]]; t[11] += 1; gone(e, 1)
def stun(e, n): e[10] = max(e[10], n * (not KIND[e[2]] & 4))  # (bosses can't be stunned)
def fire(t):  # tower t shoots, if anything is in reach (else it looks again in 4 ticks)
    global TX, TY
    S, k, x, y = t[6], t[2], t[9], t[10]; R, h = S["r"] ** 2, S.get("h", 0)
    C = [e for e in E if e[1] > 0 and (e[4] - x) ** 2 + (e[5] - y) ** 2 <= R and (h or k == 2 or not KIND[e[2]] & 1)]  # (frost chills hidden ones too)
    if not C: t[5] = 3; return
    t[5], d, p = S["c"], S.get("d", 0), S.get("p", 0)
    if k == 2:  # frost: everything in reach
        for e in C: e[9] = min(e[9] if e[8] else 100, S["w"]); e[8], e[13] = max(e[8], S["o"]), S.get("b", 0); stun(e, S.get("t", 0)); hurt(e, d, p, t)
        return ring(x, y, S["r"], (200, 240, 255))
    TX, TY = x, y; C.sort(key=KEYF[t[8]])
    if k == 0:
        for e in C[:S["n"]]: hurt(e, d, p, t)
    elif k == 1:  # a bomb on the first one (QUAKE: all in reach)
        a, b, s = C[0][4], C[0][5], S["s"] ** 2
        for e in C if S.get("n") else [e for e in E if e[1] > 0 and (e[4] - a) ** 2 + (e[5] - b) ** 2 <= s]: hurt(e, d, p, t); stun(e, S.get("t", 0))
        ring(x, y, S["r"], ACCENT) if S.get("n") else ring(a, b, S["s"], (255, 160, 40), 8)
    else:  # lightning: on to the nearest one not hit yet, n times
        P, L, a = [e for e in E if e[1] > 0 and (h or not KIND[e[2]] & 1) and (e[4] - x) ** 2 + (e[5] - y) ** 2 < R + 3600], [C[0]], C[0]
        for i in range(S["n"] - 1):
            b, m = None, 1000
            for e in P:
                g = (e[4] - a[4]) ** 2 + (e[5] - a[5]) ** 2
                if g < m and not [1 for f in L if f is e]: b, m = e, g
            if not b: break
            L.append(b); a = b
        for i in range(len(L)): line(L[i - 1][4] if i else x, L[i - 1][5] if i else y, L[i][4], L[i][5]); hurt(L[i], d, p, t)
def tick():  # one step: enemies come and move, towers shoot, waves end
    global T, lives, run, gold, lost
    T += 1
    while Q and Q[-1][0] <= T: spawn(Q.pop()[1], len(Q) % len(SEG))  # (two roads: enemies take turns)
    for e in E:
        if e[10]: e[10] -= 1; continue
        v = SP[e[2]]
        if e[8]: e[8] -= 1; v = v * e[9] // 100
        e[0] += v; place(e)
        if e[0] >= LEN[e[11]] * 100: lives -= LEAK[e[2]]; lost = 1; gone(e)
    for t in TWS:
        if t[5]: t[5] -= 1
        elif t[2] < 4: fire(t)
    if [1 for e in E if e[1] <= 0]: E[:] = [e for e in E if e[1] > 0]
    if not Q and not E:  # wave cleared: pay out
        run = 0; gold += 100 + 20 * wave + sum([t[6].get("g", 0) for t in TWS]); lives += sum([t[6].get("l", 0) for t in TWS]); BW[cm] = max(BW[cm], wave)
def mrect(x, y, w, h, c): h -= max(0, TOP - y); h > 0 and rect(x, max(y, TOP), w, h, c, 1)  # rect (in pixels: it runs every frame), kept below the top bar
def flat(i): k = MAP[i]; return i != cur and (k == 1 or k == 0 and i * 7 % 13 and i not in TWR or k == 2 and i % 3)  # just ground (no scenery, tower or cursor)?
def at(x, y): return (y - TOP) // CS * NC + x // CS  # the cell at pixel x, y
def dot(x, y, c):  # a 2x2 dot for an effect, shown next frame for one frame: only on plain ground, not under a panel
    if 0 <= x < W - 1 and TOP <= y < H - 1 and not PAN[0] <= (y - TOP) // CS < PAN[1] and flat(at(x, y)) and flat(at(x + 1, y + 1)) and flat(at(x + 1, y)) and flat(at(x, y + 1)): DOT[1].append((x, y, c))
def fx():  # the ground back under last frame's dots, then the new ones; returns the road cells painted (enemies on them are drawn whole)
    R = {}
    for x, y, c in DOT[0]:
        for p in (x, x + 1):
            for q in (y, y + 1):
                i = at(p, q)
                if flat(i) and not PAN[0] <= i // NC < PAN[1]: set_pixel(p, q, GROUND[MAP[i]]); R[i] = MAP[i] == 1
    for x, y, c in DOT[1]: rect(x, y, 2, 2, c, 1)
    DOT[0], DOT[1] = DOT[1], []; return R
def ring(x, y, r, c, n=0, f=dot): n = n or max(8, r // 3); [f(x + int(r * cos(6.283 * i / n)), y + int(r * sin(6.283 * i / n)), c) for i in range(n)]  # a dotted circle (n dots)
def line(a, b, c, d): n = max(abs(c - a), abs(d - b)) // 4 + 1; [dot(a + (c - a) * i // n, b + (d - b) * i // n, (255, 240, 90)) for i in range(n + 1)]  # a dotted line of lightning
def sprite(x, y, k, a=0, b=0):  # tower k with its upgrades (pips: path A on the left, B on the right)
    rect(x + 1, y + 1, 10, 10, TD[k]); rect(x + 2, y + 2, 8, 8, TC[k]); m = TOWERS[k][3]
    for i in range(1, len(m), 4): rect(x + m[i], y + m[i + 1], m[i + 2], m[i + 3], TE[k])
    for i in range(3): i < a and rect(x, y + 1 + 3 * i, 2, 2, (255, 210, 60)); i < b and rect(x + 10, y + 1 + 3 * i, 2, 2, (90, 220, 255))
def deco(i, x, y):  # what's on cell i (its ground is painted): scenery, then its tower
    k = MAP[i]
    if k == 0 and i * 7 % 13 == 0: rect(x + 3 + i % 5, y + 5, 2, 2, TUFT)
    elif k == 2 and i % 3 == 0: rect(x + 3, y + 4 + i % 4, 5, 1, RIP)
    for c, a, b, w, h in SCENE[k]: rect(x + a, y + b, w, h, PAL[c])
    t = TWR.get(i)
    if t: sprite(x, y, t[2], t[3], t[4])
def cell(i): x, y = i % NC * CS, TOP + i // NC * CS; rect(x, y, CS, CS, GROUND[MAP[i]]); deco(i, x, y)
def runs(a, b, x0, y0, z, C):  # cells a to b - 1 in runs of one kind in a row, z pixels a cell, kind k in colour C[k] (0: left as it is)
    while a < b:
        j = a + 1
        while j % NC and j < b and MAP[j] == MAP[a]: j += 1
        C[MAP[a]] and rect(x0 + a % NC * z, y0 + a // NC * z, (j - a) * z, z, C[MAP[a]]); a = j
def band(r0, r1):  # map rows r0 to r1 - 1: the grass in one go, the road and water in runs, then what's on them
    rect(0, TOP + r0 * CS, W, (r1 - r0) * CS, GRASS); runs(r0 * NC, r1 * NC, 0, TOP, CS, (0, ROAD, WATER, 0, 0, 0))
    for i in range(r0 * NC, r1 * NC): deco(i, i % NC * CS, TOP + i // NC * CS)
def hue(e): k = e[2]; return SC[k] if e[8] or e[10] else FC[k]  # enemy e's colour: chilled or stunned ones look icy
def foe(e):  # enemy e, whole
    s = SZ[e[2]]; h = s // 2; e[14] = hue(e); mrect(e[4] - h, e[5] - h, s, s, e[14]); e[6], e[7], e[12] = e[4], e[5], e[12] & 1
    if e[2] == 6: mrect(e[4] - 2, e[5] - 2, 4, 4, (200, 40, 40))
def cursor(): x, y, c = cur % NC * CS, TOP + cur // NC * CS, CUR if MAP[cur] != 1 else ACCENT; rect(x, y, CS, 1, c); rect(x, y + CS - 1, CS, 1, c); rect(x, y + 1, 1, CS - 2, c); rect(x + CS - 1, y + 1, 1, CS - 2, c)
def bar():  # the top bar: wave, gold, lives, then what EXE does (or a message); only what changed
    f = FM["small"]; y = (TOP - f[2]) // 2 - f[1]; s = msg[0] if msg[1] else "SPEED " + ">" * spd if run else "EXE: SEND WAVE %d" % (wave + 1)
    for k, s, c in ((0, "WAVE %d" % wave + "/%d" % NW * (wave <= NW), TEXT), (1, "$%d" % gold, GC), (2, "LIVES %d" % lives, BAD if lives < 6 else TEXT), (3, s, ACCENT)):
        if not SHOWN[k] or SHOWN[k][0] != s:
            if SHOWN[k]: rect(SHOWN[k][1] - 1, 0, SHOWN[k][2] + 2, TOP, PANEL)
            w = min(tw(s, "small"), W - 10 - 148 - tw("LIVES 88", "small")); x = (4, 92, 148, W - 4 - w)[k]; squeeze(x, y, s, c, w if k == 3 else W); SHOWN[k] = (s, x, w)
def say(s, n=40): msg[0], msg[1] = s, n; bar()  # a message in the top bar for n frames
def scene():  # the whole game screen
    SHOWN[:] = [0] * 4; rect(0, 0, W, TOP, PANEL); band(0, NR); DOT[:] = [[], []]; GONE[:] = []
    for e in E: foe(e)
    cursor(); bar()
def paint():  # what changed: the effects, enemies that went or moved (just the strips they left and reached), the cursor, the top bar
    global FN
    R = fx(); FN += 1; L = E[:]; L.sort(key=lambda e: e[4]); n = len(L); g = GONE[:]; GONE[:] = []
    for x, y, s in g: h = s // 2; mrect(x - h, y - h, s, s, ROAD); R[at(x - h, max(TOP, y - h))] = R[at(x + h, y + h)] = R[at(x - h, y + h)] = R[at(x + h, max(TOP, y - h))] = 1
    for i in range(n):  # enemies close together (or near a gone one) are drawn whole, as wiping one's strip can cut into the other
        e, j = L[i], i + 1
        while j < n and L[j][4] - e[4] < 20:
            m = (SZ[e[2]] + SZ[L[j][2]] + 1) // 2 + 2 * spd + 1  # (half their sizes, and how far they can go in a frame)
            if L[j][4] - e[4] < m and abs(L[j][5] - e[5]) < m: e[15] = L[j][15] = FN
            j += 1
    W2 = []
    for e in E:
        x, y, a, b = e[6], e[7], e[4], e[5]; s = SZ[e[2]]; h = s // 2; c = hue(e)
        if e[12] & 2 and x is not None: mrect(x - 1, y - 1, 2, 2, e[14])  # last frame's hit spark goes
        e[12] &= 1
        w = x is None or c != e[14] or e[15] == FN or e[2] == 6 or R and (R.get(at(a - h, max(TOP, b - h))) or R.get(at(a + h, b + h)) or R.get(at(a - h, b + h)) or R.get(at(a + h, max(TOP, b - h))))
        if x is not None and (x != a or y != b):
            if abs(a - x) >= s or abs(b - y) >= s: mrect(x - h, y - h, s, s, ROAD); w = 1
            else:
                if a != x: mrect((x if a > x else a + s) - h, y - h, abs(a - x), s, ROAD); w or mrect((a + s - (a - x) if a > x else a) - h, b - h, abs(a - x), s, c)
                if b != y: mrect(x - h, (y if b > y else b + s) - h, s, abs(b - y), ROAD); w or mrect(a - h, (b + s - (b - y) if b > y else b) - h, s, abs(b - y), c)
            e[6], e[7] = a, b
        if w: W2.append(e)
    for e in W2: foe(e)
    for e in E:
        if e[12] & 1 and e[2] < 6: mrect(e[4] - 1, e[5] - 1, 2, 2, WHITE); e[12] = 2  # a hit: a white spark in the middle for a frame
    if MAP[cur] == 1 and (E or g): cursor()
    if msg[1]: msg[1] -= 1
    bar()
def txt(x, y, s, c, w=0): squeeze(x, y - FM["small"][1], s, c, w or W - 4 - x)  # small text with its ink from y down, kept inside w pixels
def rows(i, n):  # the n rows a panel takes: at the bottom, or the top if the cursor (cell i) is low
    PAN[0] = 0 if i // NC >= 7 else NR - n; PAN[1] = PAN[0] + n; y = TOP + PAN[0] * CS; rect(0, y, W, n * CS, PANEL); rect(0, y if PAN[0] else y + n * CS - 1, W, 1, DIM); return y
def reach(i, r):  # the range ring round cell i (the last one goes), and the enemies again (not under the panel)
    r and ring(i % NC * CS + 6, TOP + i // NC * CS + 6, r, WHITE, max(12, r // 2)); fx()
    for e in E: TOP + PAN[0] * CS - 6 < e[5] < TOP + PAN[1] * CS + 6 or foe(e)
def bpanel(i, s):  # the build panel: the six towers (s picked), then what the picked one does
    y = rows(i, 4)
    for k in range(6):
        x, U, c = k * 64, TOWERS[k], SEL if k == s else TEXT
        if k == s: rbox(x + 2, y + 2, 60, 30, ACCENT)
        sprite(x + 6, y + 5, k); txt(x + 22, y + 7, "%d $%d" % (k + 1, U[1]), c if gold >= U[1] else BAD, 41); ctext(x + 32, y + 20 - FM["small"][1], U[0], c, "small")
    U = TOWERS[s]; r = stats(s, 0, 0).get("r"); txt(6, y + 36, U[0] + ": " + U[4] + ("   RANGE %d" % r if r else ""), TEXT)
def upanel(t, s):  # tower t's panel: its two upgrade paths, aim, sell (row s picked)
    y = rows(t[1] * NC + t[0], 5); k = t[2]; sprite(4, y + 3, k, t[3], t[4]); txt(20, y + 5, "%s  %d-%d   KILLS %d" % (TOWERS[k][0], t[3], t[4], t[11]), TEXT)
    for j in range(4):
        a = t[3 + j] if j < 2 else 0; u = UPG[k][3 * j + a] if j < 2 and a < 3 else 0; c = SEL if j == s else TEXT
        if j == s: rect(2, y + 16 + 11 * j, W - 4, 11, ACCENT)
        txt(6, y + 18 + 11 * j, line_(t, j), BAD if u and gold < u[1] and j != s else c)
def close():  # a panel has gone: the map under it again
    band(PAN[0], PAN[1]); PAN[:] = [0, 0]; LOG[:] = [e for e in LOG if e[0] not in (bpanel, upanel)]; paint(); show_screen()
def build(i, k):  # tower k on cell i, if there's the gold
    global gold
    c = TOWERS[k][1]
    if gold < c: say("NEED $%d" % c); return 0
    gold -= c; t = TWR[i] = [i % NC, i // NC, k, 0, 0, 0, {}, c, 0, i % NC * CS + 6, TOP + i // NC * CS + 6, 0]; TWS.append(t); boost(TWS); cell(i); bar(); return 1
def builder(i):  # the build panel on cell i: < > pick, OK or 1-6 builds
    s = BS[0]
    while True:
        reach(i, stats(s, 0, 0).get("r", 0)); bp(i, s); show_screen(); k = press((23, 25) + OK + BACK + DIG, (23, 25))
        if k in DIG: s = DIG.index(k); k = 24
        if k in BACK or k in OK and build(i, s): break
        if k in (23, 25): s = (s + (1 if k == 25 else -1)) % 6
    BS[0] = s; close()
def towerp(i):  # tower i's panel: ^ v pick, OK does it
    global gold
    t, s = TWR[i], 0
    while True:
        reach(i, t[6].get("r", 0) if t[2] != 4 else 0); up(t, s); show_screen(); k = press((14, 34) + OK + BACK, (14, 34))
        if k in BACK: break
        if k in (14, 34): s = (s + (1 if k == 34 else -1)) % 4; continue
        a, o = t[3 + s] if s < 2 else 0, t[4 - s] if s < 2 else 0; c = UPG[t[2]][3 * s + a][1] if s < 2 and a < 3 else 0
        if s == 2: t[8] = (t[8] + 1) % 4 * (t[2] < 4)
        elif s == 3: gold += t[7] * 7 // 10; del TWR[i]; TWS[:] = [u for u in TWS if u is not t]; boost(TWS); cell(i); bar(); break
        elif a > 2 or a and o > 1: say("THAT PATH IS CLOSED")
        elif gold < c: say("NEED $%d" % c)
        else: gold -= c; t[7] += c; t[3 + s] += 1; boost(TWS); bar()
    close()
def send():  # the next wave
    global wave, run, T; wave += 1; Q[:] = waves(wave, NW); T, run = 0, 1
def play(m, R=0):  # one game on map m (R: carry on one left with HOME: the towers and enemies are still here); returns 1 if won, 0 if lost, -1 if left from the pause menu
    global cm, cur, spd
    cm, won = m, R[1] if R else 0; R or setup(m); live(lambda: (m, won)); again = keep(scene, 1); again(); show_screen(); last, rep = getkey(), 0
    while True:
        k = rd(); new = k != last; last = k; rep = 0 if new else rep + 1
        if k in MOVE and (new or rep > 8 and rep % 2):
            d = MOVE[k]; o = cur; cur = (cur // NC + d[1]) % NR * NC + (cur % NC + d[0]) % NC; cell(o); cursor()
        elif new and k in BACK:
            if pause(again): return -1
            again(); last = getkey()
        elif new and (k == 24 or k in DIG):
            if cur in TWR: towerp(cur)
            elif MAP[cur]: say("CAN'T BUILD THERE")
            elif k in DIG: build(cur, DIG.index(k)); cursor()
            else: builder(cur)
            last = getkey()
        elif new and k == GO:
            if run: spd = spd % 3 + 1
            else: send()
        for i in range(spd if run else 0): run and tick()
        paint(); show_screen()
        if lives <= 0: return 0
        if not run and wave >= NW and not won:
            DONE[m] = max(DONE[m], 1 + (not lost)); won = 1; status("MAP WON!", ACCENT, 0); status("No lives lost!" if not lost else "%d lives left" % lives, TEXT, 1)
            if menu(("FREE PLAY", "MAIN MENU"), 0) != 0: return 1
            again(); last = getkey()
        elif not run and AUTO[0] and wave: send()
        sleep(FR)
def pause(again):  # returns True to leave the game; again: draws the game as it is (in a new theme)
    sel = 0
    while True:
        status("PAUSED", ACCENT, -1); sel = menu(("RESUME", "AUTO WAVES: " + ("ON" if AUTO[0] else "OFF"), "THEME: " + TN, "QUIT GAME"), sel)
        if sel == 1: AUTO[0] ^= 1
        elif sel == 2: set_theme((th + 1) % len(THEMES)); again()
        else: return sel == 3
def hud(a, b, la, lb):  # a little road with towers and enemies in a window, the title and two numbers in boxes; callers fill menu rows 0-3
    clear_screen(); rect(8, 10, 172, BOT - 10, GRASS)
    for x, y, w, h in ((8, 40, 120, 14), (114, 40, 14, 80), (40, 106, 88, 14), (40, 106, 14, 76)): rect(x, y, w, h, ROAD)
    for x, y, k, i, j in ((40, 20, 0, 2, 1), (88, 66, 1, 1, 0), (140, 84, 3, 0, 3), (64, 128, 2, 2, 0), (140, 140, 5, 1, 1), (18, 140, 4, 0, 0)): sprite(x, y, k, i, j)
    for x, y, k in ((30, 47, 0), (60, 47, 1), (121, 70, 3), (121, 98, 2), (80, 113, 5), (47, 150, 6)): s = SZ[k]; rect(x - s // 2, y - s // 2, s, s, FC[k])
    ring(94, 72, 34, WHITE, 16, lambda x, y, c: rect(x, y, 2, 2, c)); frame("TOWER GUARD", a, b, la, lb)
def open_(m): return m < 3 or DONE[m - 1]  # the first three maps are open; each one after opens when the one before is won
def pscreen(m):  # the map picker: map m small in the window, its numbers on the right
    M = MAPS[m]; o = open_(m); setup(m); clear_screen(); rect(8, 10, 172, BOT - 10, mix(BG, PANEL, 0.5)); frame("TOWER GUARD", M[1], BW[m], "WAVES", "BEST")
    ctext(94, 22, M[0], TEXT, fit(M[0], 160)); ctext(94, 44 - FM["small"][1], "MAP %d OF %d" % (m + 1, len(MAPS)), DIM, "small")
    runs(0, NC * NR, 14, 60, 5, (GRASS, ROAD, WATER, ROCK, TREE, ROOF))
    s = ("NOT WON YET", "WON", "WON, NO LIVES LOST")[DONE[m]] if o else "WIN MAP %d TO OPEN" % m
    ctext(94, 146 - FM["small"][1], s, ACCENT if DONE[m] else DIM, "small"); ctext(94, 162 - FM["small"][1], "< >  OTHER MAPS", DIM, "small")
    status("Lives %d   Gold $%d" % (M[3], M[2]), TEXT, 0); status("Enemy health %d%%" % M[4], DIM, 1); status("%d road%s" % (len(M[6]), "s" * (len(M[6]) > 1)), DIM, 2); item(ROW + 78, "PLAY" if o else "LOCKED", o)
def pick():  # choose a map: < > change it, OK plays it; returns its number, or -1
    m = MS[0]
    while True:
        ps(m); show_screen(); k = press((23, 25) + OK + BACK, (23, 25))
        if k in BACK: return -1
        if k in OK and open_(m): MS[0] = m; return m
        if k in (23, 25): m = (m + (1 if k == 25 else -1)) % len(MAPS)
def game(m, R=0):  # games on map m until the main menu is picked
    while play(m, R) == 0:
        R = live(); hud(wave, BW[m], "WAVE", "BEST"); status("DEFEAT", BAD, 0); status("The enemies got through", TEXT, 1)
        if menu(("TRY AGAIN", "MAIN MENU"), 0) != 0: return
def main():
    use(globals()); sel, R = 0, kept()  # (opened again from the home screen: the shared code works for this game again)
    if R: hud(0, 0, "WON", "PERFECT"), game(R[0], R), live()  # left with HOME: straight back into it
    while True:
        hud("%d/%d" % (len([d for d in DONE if d]), len(MAPS)), len([d for d in DONE if d > 1]), "WON", "PERFECT")
        sel = menu(("PLAY", "THEME: " + TN, "CONTROLS", "QUIT"), max(0, sel))
        if sel in (-1, 3): break
        if sel == 1: set_theme((th + 1) % len(THEMES))
        elif sel == 2: controls()
        else:
            m = pick(); m < 0 or game(m); live()
hud, stat, status, item, controls, ps = keep(hud, 1), keep(stat, 0, lambda a: a[0]), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(controls), keep(pscreen, 1)  # the draws the killswitch logs
bp, up = keep(bpanel, 0, lambda a: 0), keep(upanel, 0, lambda a: 0)
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
