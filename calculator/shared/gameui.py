# GAMEUI (fx-CG100 and PC): the game code every game shares, so it's loaded (and compiled) once: the colour themes, the
# menus, the controls screen, the info boxes, waiting for a key, and the killswitch (x blacks out the screen until it's
# pressed again). A game loads it with from gameui import * and then use(globals()), so these read its colours, layout
# (PX, PW, BOT, ROW), KEYS, TIPS and so on; a game that needs something different defines its own after the import.
# On the calculator it sits next to the games with gamekit.py; on PC, plot_pc.py stands in for gamekit.py.
from gamekit import *
rawkey = getkey  # the key reader without the killswitch
COMMON = ("NIGHT 161a2c 262c4a ecf0fc 8c96c3 ffaa3c eb3c46", "PAPER f0eade ded4c6 463a30 78695a b4461e c82828", "WOOD 281e18 403026 f5ecdc bea58c ffbe46 eb3c3c",  # themes, the same in every game: name, BG, PANEL, TEXT, DIM, ACCENT, BAD
    "FOREST 122018 203628 e6f5e8 8caf96 f0c850 eb4646", "OCEAN 0a1e2c 143246 e0f4fa 7eaabe 3cdcd2 ff5a5a", "CANDY fce4ec f0c8d8 782850 a05078 c8326e b41e3c",
    "SUNSET 2a1430 46233f ffe8dc c8968c ff8c50 ff4664", "RETRO 000000 0c1c0c 50ff78 289646 b4ff3c ff5032", "MONO 101010 242424 f0f0f0 969696 f0f0f0 b4b4b4")
KILL, _G = 74, {}  # the killswitch key (x); _G: the running game's globals
def use(g):  # the game g (its globals()) is running: the code here reads its colours and layout, and keeps its own killswitch log
    global _G
    _G = g
    if "LOG" not in g: g["LOG"], g["AGAIN"], g["OFF"], g["SNAP"], g["KEPT"] = [], [0, 0], [0], [0], [0]  # LOG: the draws since the screen was last cleared; AGAIN: drawing them again; OFF: x still held
    # SNAP: while a round is on, a function giving what's needed to carry it on; KEPT: what it gave when HOME was pressed
def live(f=0): _G["SNAP"][0] = f  # a round is on (f: its snapshot), or (no f) it's over
def kept(): K = _G["KEPT"]; r, K[0] = K[0], 0; return r  # the round left with HOME (0: none), handed over once
def colours(n):  # theme n: its name, then its colours as (r, g, b): COMMON's six, then the game's own (its THEMES[n])
    t = (COMMON[n] + " " + _G["THEMES"][n]).split(); return t[0], [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in t[1:]]
def frame(t, a, b, la, lb):  # around the game's little window (8, 10 to 180, BOT): BG and the window's round corners; then the title and two stats
    G = _G; BG, BOT = G["BG"], G["BOT"]
    for x, y, w, h in ((0, 0, 384, 10), (0, BOT, 384, 192 - BOT), (0, 10, 8, BOT - 10), (180, 10, 204, BOT - 10)): rect(x, y, w, h, BG)  # (one big block is quicker than strips round the boxes)
    for j, k in ((0, 2), (1, 1), (BOT - 12, 1), (BOT - 11, 2)): rect(8, 10 + j, k, 1, BG); rect(180 - k, 10 + j, k, 1, BG)
    ctext(G["PX"] + G["PW"] // 2, 6, t, G["TEXT"], fit(t, G["PW"])); G["stat"](0, la, a); G["stat"](1, lb, b)
def rd(): k = _G["getkey"](); k and sleep(_G["HELD"]); return k  # a key read in play; on the calculator a key down reads faster than none, so wait the difference (the game's HELD)
def mix(c, d, t): return tuple(int(c[i] + (d[i] - c[i]) * t) for i in range(3))
def fit(s, w): return "large" if tw(s, "large") <= w else "medium" if tw(s, "medium") <= w else "small"
def ctext(cx, y, s, c, z): draw_string(cx - tw(s, z) // 2, y, s, c, z)
def rbox(x, y, w, h, c, j0=0):  # rounded corners, from row j0 down: the middle, then the columns either side
    rect(x + 2, y + j0, w - 4, h - j0, c)
    for i, k in ((1, 1), (0, 2)): a = max(j0, k); rect(x + i, y + a, 1, h - k - a, c); rect(x + w - 1 - i, y + a, 1, h - k - a, c)
def press(ok, rep=()):  # wait for a new press of one of the ok keys; a key in rep repeats while it's held (the game's REP: waits before the first repeat, then the rest)
    G = _G; held, P = G.setdefault("held", [0, 0]), G["PACE"]
    t = G["REP"][held[1] > 0] if held[0] in rep else 0
    while t and G["getkey"]() == held[0]: t -= 1; sleep(0.05 * P)
    if held[0] in rep and not t: held[1] += 1; return held[0]
    if G["AGAIN"][0]: return ok[0]  # drawing the screen again after the killswitch: no wait
    held[0], held[1], n = 0, 0, 0
    while n < 4: n = 0 if G["getkey"]() else n + 1; sleep(0.02 * P)  # up 4 reads in a row: keys bounce
    while held[0] not in ok: held[0] = G["getkey"]()
    return held[0]
def item(y, s, on):  # a menu button
    G = _G; PX, PW = G["PX"], G["PW"]; rbox(PX, y, PW, 22, G["ACCENT"] if on else G["PANEL"]); ctext(PX + PW // 2, y + 4, s, G["SEL"] if on else G["TEXT"], "medium")
def menu(items, sel):  # buttons on the right; up/down pick, OK chooses (its number), DEL goes back (-1)
    G = _G; y0, it, OK, BACK = G["ROW"] + (4 - len(items)) * 26, G["item"], G["OK"], G["BACK"]  # last item ends level with the board
    for i in range(len(items)): it(y0 + i * 26, items[i], i == sel)
    while True:
        show_screen(); k = G["press"]((14, 34, 62, 82) + OK + BACK)
        if k in OK + BACK: return sel if k in OK else -1
        it(y0 + sel * 26, items[sel], 0); sel = (sel + (1 if k in (34, 82) else -1)) % len(items); it(y0 + sel * 26, items[sel], 1)
def stat(k, label, val):  # box k (0 left, 1 right) with a label and a value
    G = _G; PX, PW, ROW = G["PX"], G["PW"], G["ROW"]; w, s = (PW - 6) // 2, str(val); x = PX + k * (w + 6)
    rbox(x, 34, w, ROW - 38, G["PANEL"])  # ends 4 pixels above row 0, like the gaps between rows
    ctext(x + w // 2, 38, label, G["DIM"], "small"); ctext(x + w // 2, 56, s, G["TEXT"], "medium" if tw(s, "medium") < w - 6 else "small")
def status(s, c, r):  # one line of info on row r, in a hollow box the shape of a button
    G = _G; PX, PW, FM = G["PX"], G["PW"], G["FM"]; y, d, BG = G["ROW"] + r * 26, mix(G["DIM"], G["BG"], 0.5), G["BG"]
    rect(PX - 4, y, 384 - PX + 4, 22, BG); rect(PX + 2, y, PW - 4, 1, d); rect(PX + 2, y + 21, PW - 4, 1, d)  # the outline: top, bottom, then each side
    for i, a, e in ((1, 1, 2), (1, 20, 21), (0, 2, 20)): rect(PX + i, y + a, 1, e - a, d); rect(PX + PW - 1 - i, y + a, 1, e - a, d)
    ctext(PX + PW // 2, y + (22 - FM["small"][2]) // 2 - FM["small"][1], s, c, "small")
def keycaps():  # the controls screen: each key as keycaps with what it does beside it, then tips (on the panel, which the game has cleared)
    G = _G; PX, PW, BOT, FM, KEYS, TIPS, TEXT, DIM, PANEL = G["PX"], G["PW"], G["BOT"], G["FM"], G["KEYS"], G["TIPS"], G["TEXT"], G["DIM"], G["PANEL"]; f, z = FM["small"], "small"
    def sw(s): return 0, tw(s, z) - 1  # (left, width) of the ink of s
    if "K" not in FM: FM["K"] = [([(k, sw(k)) for k in s.split()], a, sw(a)) for s, a in KEYS], [(t, sw(t)) for t in TIPS]  # (measured once, kept in the game's FM)
    K, T = FM["K"]; kw = max(sum(w + 11 for k, (l, w) in r) for r, a, b in K)  # a cap is ink + 8 wide, then a gap of 3
    x = x0 = PX + (PW - kw - 6 - max(b[1] for r, a, b in K)) // 2; y = 34 + (BOT - 34 - 20 * len(KEYS) - 14 * len(TIPS) - 3) // 2  # centre the whole block
    rbox(PX, 34, PW, BOT - 34, PANEL); c, m = mix(PANEL, TEXT, 0.15), (14 - f[2]) // 2 - f[1]
    for r, a, (l, w) in K:
        for k, (kl, kw2) in r:
            rbox(x, y, kw2 + 8, 16, mix(c, (0, 0, 0), 0.4)); rbox(x, y, kw2 + 8, 14, c)  # darker bottom edge
            draw_string(x + 4 - kl, y + m, k, G["ACCENT"], z); x += kw2 + 11
        draw_string(x0 + kw + 6 - l, y + m, a, TEXT, z); x, y = x0, y + 20
    rect(PX + 12, y, PW - 24, 1, mix(DIM, PANEL, 0.5))
    for i in range(len(T)): draw_string(PX + (PW - T[i][1][1]) // 2 - T[i][1][0], y + 5 + 14 * i, T[i][0], DIM, z)
    show_screen(); G["press"](G["OK"] + G["BACK"])
controls = keycaps  # (a game that clears its panel first defines its own controls, which ends with keycaps())
def keep(f, new=0, slot=lambda a: 0, re=0):  # log f's calls, to draw the screen again after the killswitch (with re instead, if given); new: f paints the whole screen, so the log starts over
    r = re or f
    def g(*a):  # a call in the same slot as an earlier one paints over it: only the later one is kept; calls made inside it aren't logged
        G = _G; LOG, AGAIN = G["LOG"], G["AGAIN"]
        if max(AGAIN): return f(*a)
        s = slot(a); LOG[:] = [] if new else [e for e in LOG if e[0] != r or e[1] != s]; LOG.append((r, s, a)); AGAIN[1] = 1; v = f(*a); AGAIN[1] = 0; return v
    return g
def getkey(gk=getkey):  # read the keys; the killswitch is handled here, so the game never sees it
    G = _G; OFF, k, on, n = G["OFF"], gk(), 0, 0
    if hub: hub.SH = 250 if k == 31 else 0 if k else max(0, getattr(hub, "SH", 0) - 1)  # SHIFT pressed lately (about 2 s of reads): AC then means OFF, and the home screen goes dark
    if k == 12 and hub and hub.go:  # HOME (12): keep the round, then the home screen, if it opened this game
        G["KEPT"][0] = G["SNAP"][0] and G["SNAP"][0]()
        try: back = hub.go(G["__name__"])  # (the calculator: leaves the game; opened again, main() carries the round on)
        except BaseException: G["SNAP"][0], G["AGAIN"][:] = 0, [0, 0]; raise
        if back: G["KEPT"][0] = 0; use(G); k, on, OFF[0] = KILL, 2, 0  # (PC: the window was only hidden: draw it all again)
    if OFF[0]: OFF[0] = 4 if k == KILL else OFF[0] - 1  # still held from bringing the screen back: ignored until 4 reads without it (keys bounce)
    if k != KILL or OFF[0]: return 0 if k == KILL else k
    rect(0, 0, 384, 192, (0, 0, 0)); show_screen()
    while on < 2: n = n + 1 if (gk() == KILL) == (on == 1) else 0; on, n = (on + 1, 0) if n > 3 else (on, n); sleep(0.02 * G["PACE"])  # let go, then press it again (4 reads in a row: keys bounce)
    OFF[0] = 4; G["AGAIN"][0] = 1; [f(*a) for f, s, a in G["LOG"]]; G["AGAIN"][0] = 0; show_screen(); return 0  # draw the screen again at once
