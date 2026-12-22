# TOWER GUARD's data (fx-CG100 and PC): the maps, towers, upgrades, enemies and waves. Copy it next to guard.py.
# A map: name, waves to win, gold and lives to start with, enemy health (%), scenery (% of the grass with rocks and trees),
# its roads (each a list of corners x, y in cells, 32 x 15; -1, 32 and 15 are off the edge; a road that ends inside the map
# ends at a keep), its lakes (x, y, width, height in cells; a road over water is a bridge)
from casioplot import draw_string
from gamekit import tw
MAPS = (("MEADOW", 10, 650, 40, 85, 6, ((-1, 2, 26, 2, 26, 7, 5, 7, 5, 12, 32, 12),), ()),
    ("BROOK", 12, 650, 40, 90, 5, ((-1, 7, 5, 7, 5, 2, 12, 2, 12, 12, 19, 12, 19, 2, 26, 2, 26, 10, 32, 10),), ((15, 0, 2, 15),)),
    ("SPIRAL", 15, 650, 35, 105, 4, ((-1, 1, 29, 1, 29, 13, 2, 13, 2, 4, 25, 4, 25, 10, 7, 10, 7, 7, 19, 7),), ()),
    ("CROSSING", 15, 600, 35, 110, 6, ((-1, 4, 22, 4, 22, 11, 9, 11, 9, 1, 28, 1, 28, 12, 32, 12),), ((0, 9, 6, 6),)),
    ("TWIN GATES", 18, 700, 30, 110, 5, ((-1, 2, 12, 2, 12, 7, 32, 7), (-1, 12, 12, 12, 12, 7, 32, 7)), ((20, 1, 6, 4), (20, 10, 6, 4))),
    ("CANYON", 20, 600, 30, 115, 22, ((-1, 13, 4, 13, 4, 2, 11, 2, 11, 12, 18, 12, 18, 2, 25, 2, 25, 12, 32, 12),), ()),
    ("LAKESIDE", 20, 600, 25, 120, 5, ((-1, 2, 25, 2, 25, 12, 6, 12, 6, 6, 17, 6, 17, 15),), ((9, 8, 7, 3), (27, 4, 5, 8))),
    ("ZIGZAG", 22, 600, 25, 125, 8, ((15, -1, 15, 3, 3, 3, 3, 7, 28, 7, 28, 11, 8, 11, 8, 15),), ((0, 11, 5, 4),)),
    ("FORKED", 25, 700, 20, 130, 7, ((-1, 3, 10, 3, 10, 7, 32, 7), (-1, 11, 10, 11, 10, 7, 32, 7)), ((14, 0, 5, 3), (22, 10, 6, 5))),
    ("MARSH", 25, 600, 20, 135, 4, ((32, 3, 3, 3, 3, 11, 28, 11, 28, 7, 11, 7, 11, 15),), ((0, 0, 4, 2), (14, 0, 6, 2), (16, 12, 3, 3), (20, 8, 5, 2), (0, 13, 8, 2))),
    ("SHORTCUT", 28, 650, 20, 140, 9, ((-1, 7, 10, 7, 10, 2, 21, 2, 21, 12, 32, 12),), ((24, 2, 6, 5),)),
    ("LAST STAND", 30, 750, 15, 150, 8, ((-1, 2, 18, 2, 18, 7, 32, 7), (-1, 12, 18, 12, 18, 7, 32, 7)), ((4, 5, 6, 4),)))
# A tower: name, cost, colour, its emblem (colour, then x y w h boxes), what it does, its stats. Stats (and upgrades, which add
# to them): r range, c reload (ticks), d damage, n targets (cannon: 1 hits all in range), s blast size, t stun, w slowed speed
# (- %), o slow time, h sees hidden, p through armour, b brittle (+1 hurt), g gold and l lives each wave, f faster reload %,
# e more range % and k more damage for the towers near it, v they see hidden
TOWERS = (("ARCHER", 100, "3c963c", ("f0e6c8", 5, 3, 2, 7, 3, 4, 2, 2, 7, 4, 2, 2), "Shoots arrows at the first enemy", "r36 c13 d2 n1"),
    ("CANNON", 260, "5a5f6e", ("141414", 4, 3, 4, 6, 3, 4, 6, 4), "Bombs hurt a whole group", "r34 c36 d3 s14 p1"),
    ("FROST", 220, "64b4e6", ("ffffff", 5, 2, 2, 8, 2, 5, 8, 2), "Slows every enemy near it", "r28 c30 w45 o45 p1"),
    ("ZAP", 320, "8c50d2", ("ffe650", 6, 2, 2, 3, 4, 5, 4, 2, 4, 7, 2, 3), "Lightning jumps from foe to foe", "r38 c28 d2 n3 p1"),
    ("MINE", 400, "a0783c", ("ffd23c", 4, 3, 4, 6, 3, 4, 6, 4), "Digs up gold after each wave", "g45"),
    ("BEACON", 450, "d24646", ("ffffff", 5, 3, 2, 7, 3, 3, 6, 2), "Towers near it shoot faster", "r40 f15"))
# Each tower's upgrades: 3 on path A, then 3 on path B: name, cost, what it adds, its stats (added to the tower's).
# One path can go to 3; the other then stops at 1.
UPG = ((("QUICK DRAW", 90, "Shoots faster", "c-5"), ("TWIN SHOT", 220, "Hits 2 enemies", "n1"), ("ARROW STORM", 650, "Fast, hits 3", "c-5 n1 d1"),
        ("LONG BOW", 80, "More range", "r14"), ("EAGLE EYE", 240, "Sees hidden, hits harder", "h1 d2"), ("DEADEYE", 800, "Huge hits through armour", "d10 p1 r30 c6")),
    (("BIG BOMBS", 200, "Bigger blasts", "s6"), ("HEAVY SHELLS", 380, "More damage", "d3"), ("INFERNO", 1000, "Huge fiery blasts", "s8 d5 c-8"),
        ("QUICK LOAD", 180, "Fires faster", "c-12"), ("STUN SHELLS", 420, "Stuns what it hits", "t24"), ("QUAKE", 1100, "Shakes all in range", "n1 t16 d4 c8")),
    (("DEEP CHILL", 160, "Slows more, longer", "w-20 o15"), ("WIDE FROST", 260, "Bigger area", "r12"), ("ICE AGE", 850, "Freezes them solid", "t20 c10"),
        ("ICE SHARDS", 200, "Frost hurts", "d1"), ("BRITTLE", 360, "Chilled foes take +1", "b1 d1"), ("BLIZZARD", 950, "Fast, harsh storm", "d3 c-14")),
    (("ARC", 220, "Jumps to 5", "n2"), ("STORM COIL", 420, "Jumps to 8, more range", "n3 r8"), ("TEMPEST", 1200, "Jumps to 14", "n6 d2 c-8"),
        ("CHARGED", 260, "More damage", "d2"), ("OVERLOAD", 520, "Sees hidden, hits harder", "d4 h1"), ("SKY HAMMER", 1500, "Massive bolts", "d16 c-10")),
    (("DEEP SHAFT", 300, "More gold", "g35"), ("GOLD VEIN", 600, "Lots more gold", "g70"), ("MOTHER LODE", 1500, "Piles of gold", "g170"),
        ("SHRINE", 300, "+1 life each wave", "l1"), ("TEMPLE", 500, "+3 lives, more gold", "l2 g15"), ("SANCTUM", 1200, "+8 lives, more gold", "l5 g40")),
    (("WAR DRUMS", 300, "Faster still", "f10"), ("BATTLE HORN", 600, "Even faster", "f10"), ("RALLY", 1400, "Faster, +2 damage", "f10 k2"),
        ("RADAR", 250, "Towers see hidden", "v1"), ("SPYGLASS", 400, "+20% tower range", "e20"), ("COMMAND", 1200, "+3 damage, range", "k3 e10")))
# An enemy: name, health, speed (pixels per 100 ticks), gold, lives it takes, size, armour, colour ("": see-through), 1 hidden,
# 2 splits in two, 4 boss (can't be stunned), the tip shown when it first comes
FOES = (("BLOB", 4, 100, 3, 1, 6, 0, "e6323c", 0, ""), ("DART", 3, 190, 3, 1, 5, 0, "ff9a1e", 0, "DARTS: FAST!"), ("BRUTE", 22, 55, 10, 4, 8, 0, "6e3c8c", 0, "BRUTES: TOUGH, SLOW"),
    ("SHELL", 8, 75, 7, 2, 7, 2, "3c6e96", 0, "SHELLS: ARROWS BOUNCE OFF"), ("SHADE", 6, 120, 6, 2, 6, 0, "", 1, "SHADES HIDE: GET EAGLE EYE"),
    ("SPLITTER", 8, 85, 5, 2, 7, 0, "2ea04a", 2, "SPLITTERS SPLIT IN TWO"), ("TITAN", 120, 40, 150, 15, 10, 0, "1e1e1e", 4, "A TITAN IS COMING!"))
# The waves: enemy, first wave, how many then, more each 4 waves, ticks between them, most; the titan comes every 10th wave and last
PLAN = ((0, 1, 8, 6, 14, 30), (1, 3, 3, 4, 12, 25), (5, 5, 2, 3, 22, 16), (3, 6, 2, 3, 24, 16), (2, 8, 1, 2, 40, 10), (4, 9, 3, 3, 16, 18))
def squeeze(x, y, s, c, w, z="small"):  # s at x, y in at most w pixels: if it's too wide, its letters go closer (up to 2 px each), then it's cut
    n, q = tw(s, z), 0
    if n <= w: return draw_string(x, y, s, c, z)
    while q < 2 and n - q * len(s) > w: q += 1
    for ch in s:
        a = tw(ch, z) - q
        if a > w: break
        draw_string(x, y, ch, c, z); x, w = x + a, w - a
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # "rrggbb" -> (r, g, b)
THEMES = ("2a5a3a 3c784c c2a878 2e6eb4 8a8a9a 1e4a2a b4464b", "b8d098 98b878 e8dcc0 88b8e0 9a9088 6a9a50 b4461e", "6e8040 8a9a50 c8a878 4a7aa0 8a8078 3e5a22 a04a28",  # the game's own colours
          "2e6a32 3e8442 b89c6c 2a6488 7c8478 1a4a1e c84646", "3a7a5a 4c9470 d8c89c 1e5a8c 7c94a0 245a3c e05a5a", "a8dcb0 8ccc98 fff0c8 9cd0f0 c8b4c0 5aa878 e0507a",  # grass, tuft,
          "5a6a3c 6e7e48 d8a878 3c4a8a 8a7080 3a4a24 ff6450", "0c2a10 145a1e 1e3c1e 0a2a4a 3c6e3c 0a4a14 ff5032", "3a3a3a 4a4a4a 9a9a9a 1e1e1e 6e6e6e 2a2a2a d2d2d2")  # road, water, rock, tree, roof
HP, SP, GOLD, LEAK, SZ, AR, KIND = [[f[i] for f in FOES] for i in range(1, 7)] + [[f[8] for f in FOES]]
AIM = ("FIRST", "LAST", "STRONG", "CLOSE")  # what a tower aims at
CS, NC, NR, TOP = 12, 32, 15, 12  # cell size, columns, rows, the top bar's height
def roads(m):  # map m's cells (0 grass, 1 road, 2 water, 3 rock, 4 tree, 5 keep), and each road's segments (start, x, y, step x, y) and length
    M = MAPS[m]; C, SEG, LEN = [0] * (NC * NR), [], []
    for p in M[6]:
        S, d = [], 0
        for j in range(0, len(p) - 2, 2):
            a, b, c, e = p[j:j + 4]; ux, uy = (c > a) - (c < a), (e > b) - (e < b); n = abs(c - a) + abs(e - b)
            S.append((d, a * CS + 6, TOP + b * CS + 6, ux, uy)); d += n * CS
            for i in range(n + 1):
                x, y = a + ux * i, b + uy * i
                if 0 <= x < NC and 0 <= y < NR: C[y * NC + x] = 1
        SEG.append(S); LEN.append(d); x, y = c + ux, e + uy
        if 0 <= c < NC and 0 <= e < NR and 0 <= x < NC and 0 <= y < NR: C[y * NC + x] = 5  # it ends inside: the keep just past it
    for c, r, w, h in M[7]:
        for i in range(r * NC + c, (r + h) * NC + c, NC):
            for j in range(i, i + w): C[j] = C[j] or 2
    for i in range(NC * NR):
        h = (i % NC * 37 + i // NC * 101 + i % NC * (i // NC) * 7 + len(M[0]) * 13) % 100
        if not C[i] and h < M[5]: C[i] = 3 if h % 3 == 0 else 4
    return C, SEG, LEN
def waves(w, n):  # wave w (of n): (tick, enemy) for each, the last to come first
    L = [(i * g, k) for k, w0, a, b, g, m in PLAN if w >= w0 for i in range(min(m, a + (w - w0) * b // 4))]
    L += [(0, 6)] * (w % 10 == 0 or w == n) + [(300, 6)] * (w >= 20 and w % 10 == 0); L.sort(); t = -9
    for i in range(len(L)): t = max(L[i][0], t + 8); L[i] = (t, L[i][1])  # at least 8 ticks apart, so they don't come out on top of each other
    L.reverse(); return L
def stats(k, a, b):  # tower k's stats with a upgrades on path A and b on path B
    S = {}
    for s in [TOWERS[k][5]] + [UPG[k][i][3] for i in range(a)] + [UPG[k][3 + i][3] for i in range(b)]:
        for w in s.split(): S[w[0]] = S.get(w[0], 0) + int(w[1:])
    return S
def boost(TWS):  # every tower's stats, with the best boost of each kind from the beacons in reach
    B = [(b, stats(5, b[3], b[4])) for b in TWS if b[2] == 5]  # (t: [column, row, kind, path A, path B, reload, stats, spent, aim, x, y, kills])
    for t in TWS:
        S = stats(t[2], t[3], t[4]); f = e = k = v = 0
        for b, s in B:
            if t[2] < 4 and (b[9] - t[9]) ** 2 + (b[10] - t[10]) ** 2 <= s["r"] ** 2: f, e, k, v = max(f, s.get("f", 0)), max(e, s.get("e", 0)), max(k, s.get("k", 0)), v or s.get("v", 0)
        if "c" in S: S["c"] = max(2, S["c"] * (100 - f) // 100); S["r"] = S["r"] * (100 + e) // 100; S["d"] = S.get("d", 0) + k * (S.get("d", 0) > 0); S["h"] = S.get("h", 0) or v
        t[6] = S
SCENE = ((), (), (), ((0, 2, 4, 8, 6), (0, 3, 3, 6, 8), (5, 4, 4, 2, 2)), ((4, 5, 8, 2, 3), (1, 2, 3, 8, 5), (1, 3, 1, 6, 8)),  # each kind of cell's scenery: colour (0 rock,
    ((0, 1, 5, 10, 7), (0, 1, 3, 2, 2), (0, 9, 3, 2, 2), (2, 4, 1, 4, 4), (3, 5, 8, 2, 4)))  # 1 tree, 2 roof, 3 ink, 4 trunk, 5 light rock), x, y, w, h: a rock, a tree, the keep
def line_(t, j):  # row j of tower t's panel: path A, path B, what it aims at, sell
    k, a = t[2], t[3 + j] if j < 2 else 0; u = UPG[k][3 * j + a] if j < 2 and a < 3 else 0
    if j < 2: return "AB"[j] + ": " + ("MAXED" if a > 2 else "CLOSED: the other path is past 1" if a and t[4 - j] > 1 else "%s  $%d  %s" % (u[0], u[1], u[2]))
    return ("AIM: " + AIM[t[8]] if k < 4 else "MAKES GOLD EACH WAVE" if k == 4 else "BOOSTS TOWERS IN ITS RING") if j == 2 else "SELL FOR $%d" % (t[7] * 7 // 10)
