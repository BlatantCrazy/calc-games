# NINE GRID (fx-CG100) arrows: move  1-9: write  0: clear  SHIFT: notes  OK/EXE: hint  DEL: pause (in menu: quit)  x: black screen
try: from casioplot import *
except ImportError: print("nine.py is for the calculator. On a PC run nine_pc.py instead."); raise SystemExit
try: import homekey as hub  # homekey.py: the home screen (home.py) shares its font measures and pauses this game when HOME is pressed
except ImportError: hub = None
from random import randint
from gamekit import *  # gamekit.py: sleep, the font measures (FM, AW, TL), tw and rect, loaded once for every game and the home screen
FM = dict(FM)  # this game's own copy, as it adds its keycap sizes
KEYS = (("< > ^ v", "move"), ("1-9 0", "write / clear"), ("SHIFT", "notes on / off"), ("OK EXE", "hint (twice)"), ("DEL", "pause / quit"))  # keys, what they do
TIPS = ("Each row, column and box", "holds 1 to 9 once each.")
PACE, REP = 0.13, (24, 5)  # waits inside key loops were tuned when sleep() ran 0.13x real time: keep that feel; REP: a held key's waits before it repeats
# ===================== game (same as PC) =====================
from gameui import *; use(globals())  # gameui.py: the themes, menus, controls screen, info boxes, key waits and killswitch every game shares
W, H, PX, PW, BOT, ROW = 384, 192, 188, 188, 182, 82  # screen; panel x and width, window bottom, top button row
CS, BX, BY = 18, 4, 8  # a cell's inside, the board's top left (thin lines 1 pixel, box lines 2: 176 pixels across)
OK, BACK, WHITE = (95, 24), (64, 22), (255, 255, 255)
MOVES = {23: (0, -1), 25: (0, 1), 14: (-1, 0), 34: (1, 0)}
NUMK = {81: 1, 82: 2, 83: 3, 71: 4, 72: 5, 73: 6, 61: 7, 62: 8, 63: 9}  # the digit keys
CLEAR, NOTE = (91,), (31,)  # 0, SHIFT
LV = ("EASY", "MEDIUM", "HARD")
THEMES = ("7884b4 262c4a 323a5e 46508c ecf0fc 7cc4ff", "463a30 faf6ee ece4d6 dccca8 463a30 2850c8", "1e140c eed8b2 e2c89c d2aa78 281e18 a0461e",  # own colours: lines, cell, its row/column/box,
          "0c1810 e6f5e8 d2e8d6 b4d8a0 122018 1e7846", "04121e e0f4fa cce8f2 a8d8ea 0a1e2c 1e64b4", "782850 fff4f8 fce4ec f6c8dc 782850 1e78b4",  # the same digit, given digits, yours
          "c8968c 2a1430 3a1c38 5a2d50 ffe8dc ffb43c", "289646 000000 0c1c0c 1e4628 50ff78 b4ff3c", "969696 101010 242424 3c3c3c f0f0f0 a8a8a8")
def set_theme(n):
    global th, TN, BG, PANEL, TEXT, DIM, ACCENT, BAD, LINE, CELL, PEER, SAME, INK, USER, SEL
    th = n; TN, c = colours(n); BG, PANEL, TEXT, DIM, ACCENT, BAD, LINE, CELL, PEER, SAME, INK, USER = c
    SEL = (20, 20, 20) if sum(ACCENT) > 450 else WHITE  # text on a picked item
    for i in range(81): drawn[i] = None
drawn = [None] * 81  # what each cell shows
set_theme(0)
BANK = (  # puzzles: the givens (0: blank), then the solution; 8 for each level (easy, medium, hard), each shuffled into many more when dealt
    "009702310010600004700510020091000258000090000275000940050074002400006030023908400869742315512683794734519826691437258348295671275861943956374182487126539123958467",
    "700593080000406200600000003209015064006204800450860702300000008005308000060947001724593186531486279698172453289715364176234895453869712347651928915328647862947531",
    "000402905000890162000001700000607029900524008140908000003200000426083000708106000681472935374895162259361784835617429967524318142938657513249876426783591798156243",
    "005400310001950004300070080018090000459030176000060950040020001100047800026008400975486312281953764364271589618795243459832176732164958847529631193647825526318497",
    "080942700000700030000031004605320400047090310008074506700260000060009000001457090183942765496785132572631984615328479247596318938174526759263841364819257821457693",
    "070500140102008000450103920000000370807030609026000000081306097000800203034007050973562148162498735458173926519684372847235619326719584281356497795841263634927851",
    "000791300106003000907800002420170005003020900700035028600009207000500806005462000258791364146253789937846512429178635583624971761935428614389257392517846875462193",
    "000031090010800735000005140349500007500103002200009354034200000825007060090350000758431296412896735963725148349582617576143982281679354134268579825917463697354821",
    "090007000060100009780520001800010000509030107000060002900052016300006050000800090491687325265143879783529641826715934549238167137964582978352416312496758654871293",
    "000800000000090564407052000050600097300000002970008010000430208183020000000005000539864721821397564467152983254613897318579642976248315695431278183726459742985136",
    "810002095004003800200000600020000300630090047009000050002000004001800500540700028813672495964513872257489631425167389638295147179348256382956714791824563546731928",
    "000000050074900006003658000952080070000000000060020418000492800600003720080000000896247351574931286123658947952184673418376592367529418731492865645813729289765134",
    "080026704040000000270910000000070008450000031300050000000098047000000010705140020183526794549837162276914385962371458457689231318452679631298547824765913795143826",
    "020640700040100290000020000070000300560893017009000080000070000094002070001085020125649738647138295983527164478216359562893417319754682256971843894362571731485926",
    "000004080009005740457081000003000607000050000602000500000270853028500100070800000231764985869325741457981236513498627794652318682137594146279853328546179975813462",
    "075009400900030000100400090000104600790020085001805000080007002000060008003200960875619423946732851132458796528174639794326185361895274689547312217963548453281967",
    "090000006008400100007005080000148900020000050009253000060800300003009700200000060492781536538426197617935284756148923321697458849253671964872315183569742275314869",
    "030640000900003504700900002000200005007060800800009000300006008109700003000031060532647189916823574784915632691278345257364891843159726375496218169782453428531967",
    "064000000300594001200300000000005080001687500040100000000003005400759008000000340564271893387594621219368457673945182921687534845132976198423765436759218752816349",
    "021300000080020000000000829300600050100405007090007001514000000000040010000006940621398574789524136453761829347619258162485397895237461514973682936842715278156943",
    "000085003000900000070040850086300000005060700000002980061070040000004000200690000142785693538926417679143852986317524425869731713452986361578249897234165254691378",
    "100000700605000040004570001000009800900605004006300000300021600020000408001000009193462785675198243284573961457219836932685174816347592348921657529736418761854329",
    "009000140050090003008006070000050002042000850500010000090700400600030080013000900769523148451897623328146579987654312142379856536218794895762431674931285213485967",
    "007000060006014000290006000009003086800050004540200900000600018000370600070000200187529463356714892294836157729143586861957324543268971432695718918372645675481239")
MARK = ("010110010010111", "110001010100111", "110001010001110", "101101111001001", "111100110001110", "011100110101010", "111001010010010", "010101010101010", "010101011001110")  # 3x5 digits for notes
RUNS = [[(j % 3, j // 3) for j in range(15) if MARK[d][j] == "1"] for d in range(9)]  # each note's pixels
UNIT = [[r * 9 + k for k in range(9)] for r in range(9)] + [[k * 9 + c for k in range(9)] for c in range(9)] + [[b // 3 * 27 + b % 3 * 3 + a * 9 + e for a in range(3) for e in range(3)] for b in range(9)]
PEERS = [[j for j in range(81) if j != i and (j // 9 == i // 9 or j % 9 == i % 9 or j // 27 == i // 27 and j % 9 // 3 == i % 9 // 3)] for i in range(81)]
def cx(c): return BX + 2 + c * 19 + c // 3  # a column's left, a row's top
def cy(r): return BY + 2 + r * 19 + r // 3
def deal(lv):  # a puzzle of level lv, shuffled: digits swapped round, rows and columns moved within their bands, bands moved, maybe turned
    p = BANK[lv * 8 + randint(0, 7)]; D = list(range(1, 10))
    for i in range(8, 0, -1): j = randint(0, i); D[i], D[j] = D[j], D[i]
    def mix3():  # the 9 lines in a shuffled order that keeps the bands of 3 together
        B = [0, 1, 2]; O = []
        for i in (2, 1): j = randint(0, i); B[i], B[j] = B[j], B[i]
        for b in B:
            L = [0, 1, 2]
            for i in (2, 1): j = randint(0, i); L[i], L[j] = L[j], L[i]
            O += [3 * b + x for x in L]
        return O
    R, C, t = mix3(), mix3(), randint(0, 1)
    def at(s, i): r, c = R[i // 9], C[i % 9]; v = int(s[(c * 9 + r) if t else (r * 9 + c)]); return D[v - 1] if v else 0
    return [at(p[:81], i) for i in range(81)], [at(p[81:], i) for i in range(81)]
def scene():  # the board's lines (the cells go on top) and the background left of the panel
    rect(0, 0, PX - 4, H, BG); rect(BX, BY, 176, 176, LINE)
    for i in range(81): drawn[i] = None
def cell(i, v):  # v: (digit, kind 0 empty 1 given 2 yours 3 yours and wrong, notes, shade 0-2, cursor)
    d, k, nt, sh, cu = v; x, y = cx(i % 9), cy(i // 9); c = (CELL, PEER, SAME)[sh]
    rect(x, y, CS, CS, c)
    if cu: rect(x, y, CS, 2, ACCENT); rect(x, y + CS - 2, CS, 2, ACCENT); rect(x, y + 2, 2, CS - 4, ACCENT); rect(x + CS - 2, y + 2, 2, CS - 4, ACCENT)
    if d: f = FM["medium"]; draw_string(x + (CS - f[3]) // 2, y + (CS - f[2]) // 2 - f[1], str(d), (INK, INK, USER, BAD)[k], "medium")
    elif nt:
        m = mix(INK, c, 0.35)
        for e in range(9):
            if nt >> e & 1:
                for a, b in RUNS[e]: set_pixel(x + 2 + e % 3 * 6 + a, y + 1 + e // 3 * 6 + b, m)
def look(G, S, N, cur, chk):  # how every cell should look
    v, dc, pc = [], G[cur] if cur >= 0 else 0, {j: 1 for j in PEERS[cur]} if cur >= 0 else {}  # pc: the cursor's row, column and box
    for i in range(81):
        d = G[i]; k = 0 if not d else 1 if GIV[i] else 3 if chk and d != S[i] or [1 for j in PEERS[i] if G[j] == d] else 2
        sh = 2 if dc and d == dc else 1 if i in pc else 0
        v.append((d, k, 0 if d else N[i], sh, i == cur))
    return v
def show(v):
    if drawn[0] is None:  # nothing drawn yet: every cell in the plain colour at once, a box at a time, then the thin lines
        for b in range(9):
            x, y = cx(b % 3 * 3), cy(b // 3 * 3); rect(x, y, 56, 56, CELL)
            for k in (18, 37): rect(x + k, y, 1, 56, LINE); rect(x, y + k, 56, 1, LINE)
        drawn[:] = [(0, 0, 0, 0, False)] * 81
    for i in range(81):
        if drawn[i] != v[i]: cell(i, v[i]); drawn[i] = v[i]
GIV = [0] * 81  # which cells were given
def panel(lv, left, notes, hints, miss, msg):  # the panel in play
    hud(LV[lv], left, "LEVEL", "TO FILL"); status("NOTES ON (SHIFT)" if notes else "Notes off (SHIFT)", ACCENT if notes else DIM, 0)
    status("Hints left: %d" % hints, DIM, 1); status("Mistakes: %d" % miss, BAD if miss else DIM, 2); status(msg, ACCENT, 3)
def hud(a, b, la, lb):  # title and stats over the panel (the board stays as it is)
    rect(PX - 4, 0, W - PX + 4, 34, BG); ctext(PX + PW // 2, 6, "NINE GRID", TEXT, fit("NINE GRID", PW)); stat(0, la, a); stat(1, lb, b)
def menu_hud(a, b, la, lb):  # the main menu: a little board in the window, the title and two numbers in boxes
    clear_screen(); rect(8, 10, 172, BOT - 10, mix(BG, LINE, 0.25)); f = FM["small"]; x0, y0 = 20, 22
    rect(x0, y0, 148, 148, LINE)
    for i in range(81):
        x, y = x0 + 1 + i % 9 * 16 + i % 9 // 3, y0 + 1 + i // 9 * 16 + i // 9 // 3; d = DEMO[i]; rect(x, y, 15, 15, PEER if i // 9 == 4 or i % 9 == 4 else CELL)
        if d != "0": draw_string(x + (15 - f[3]) // 2, y + (15 - f[2]) // 2 - f[1], d, USER if i in (22, 40, 58) else INK, "small")
    frame("NINE GRID", a, b, la, lb)
DEMO = "530070000600195000098000060800060003400803001700020006060000280000419005000080079"
def play(lv, chk, G0=None):  # one puzzle (G0: carry on with a saved one); returns 1 solved, 0 left (it's kept to carry on), -1 quit
    global CUR
    if G0: G, S, N, cur, hints, miss, notes = G0
    else: G, S = deal(lv); N, cur, hints, miss, notes = [0] * 81, 40, 3, 0, 0
    for i in range(81): GIV[i] = 1 if G0 is None and G[i] else GIV[i] if G0 else 0
    CUR = (lv, G, S, N, cur, hints, miss, notes)
    msg, ask = "Fill every cell!", 0; P = pv = (lv, G.count(0), notes, hints, miss, msg)  # P: what the panel should show, pv: what it shows
    def draw(): clear_screen(); scene(); rect(PX - 4, 0, W - PX + 4, H, BG); show(look(G, S, N, cur, chk[0])); panel(*P)
    again = keep(draw, 1); again()
    live(lambda: (lv, G, S, N, cur, hints, miss, notes))  # (left with HOME: carried on like CONTINUE)
    while True:
        CUR = (lv, G, S, N, cur, hints, miss, notes); show(look(G, S, N, cur, chk[0])); P = (lv, G.count(0), notes, hints, miss, msg)
        if P != pv: panel(*P); pv = P  # (only when something in it changed)
        show_screen()
        k = press(tuple(MOVES) + tuple(NUMK) + CLEAR + NOTE + OK + BACK, MOVES); ask = ask + 1 if k in OK else 0
        if k in BACK:
            r = pause(chk, again)
            if r: return -1 if r == 2 else 0
            again(); pv = P
        elif k in MOVES: cur = (cur // 9 + MOVES[k][0]) % 9 * 9 + (cur % 9 + MOVES[k][1]) % 9  # off an edge: on at the other side
        elif k in NOTE: notes = 1 - notes
        elif GIV[cur]: msg = "That digit was given"
        elif k in CLEAR: G[cur], N[cur], msg = 0, 0, "Cleared"
        elif k in OK:  # a hint: OK twice fills this cell in
            if not hints: msg = "No hints left"
            elif ask < 2: msg = "OK again: a hint (%d left)" % hints
            else:
                G[cur], N[cur], hints, ask, msg = S[cur], 0, hints - 1, 0, "Hint: it's a %d" % S[cur]
                for j in PEERS[cur]: N[j] &= ~(1 << S[cur] - 1)
        elif notes: d = NUMK[k]; N[cur] ^= 1 << d - 1; G[cur] = 0; msg = "Note %d" % d
        else:
            d = NUMK[k]; G[cur], N[cur] = d, 0; msg = ""
            if d != S[cur]: miss += 1  # (counted against the solution, shown in red only if CHECK is on, or when it clashes)
            for j in PEERS[cur]: N[j] &= ~(1 << d - 1)  # it rules d out of the notes around it
        if G == S:
            CUR = None; show(look(G, S, N, -1, 0)); show_screen()
            for i in range(9):  # the boxes light up one by one
                for j in UNIT[18 + i]: cell(j, (G[j], 1, 0, 2, 0))
                show_screen(); sleep(0.04)
            return 1
def pause(chk, again):  # 0 resume, 1 main menu (the puzzle kept), 2 quit it
    sel = 0
    while True:
        rect(PX - 4, ROW, W - PX + 4, H - ROW, BG); sel = menu(("RESUME", "CHECK: " + ("ON", "OFF")[1 - chk[0]], "THEME: " + TN, "MAIN MENU"), sel)
        if sel == 1: chk[0] = 1 - chk[0]
        elif sel == 2: set_theme((th + 1) % len(THEMES)); again()
        else: return 1 if sel == 3 else 0
CUR, WINS, OPT = None, [0, 0, 0], [1]  # CUR: the puzzle being played (kept after MAIN MENU); WINS: puzzles solved per level; OPT: check (mistakes in red)
SAVE = ("WINS", "th", "OPT")  # what the home screen's save code keeps
def main():
    global CUR
    use(globals())  # (opened again from the home screen: the shared code works for this game again)
    sel, lv = 0, 0
    while True:
        menu_hud(sum(WINS), LV[lv] if not CUR else LV[CUR[0]], "SOLVED", "LEVEL")
        it = ("CONTINUE" if CUR else "PLAY", "NEW PUZZLE" if CUR else "THEME: " + TN, "CONTROLS", "QUIT")
        R = kept()
        if R: CUR = R
        sel = 0 if R else menu(it, max(0, sel))
        if sel in (-1, 3): break
        if sel == 1 and not CUR: set_theme((th + 1) % len(THEMES)); continue
        if sel == 2: rect(PX - 4, 34, W - PX + 4, H - 34, BG); controls(); continue
        G0 = None
        if sel == 0 and CUR: lv = CUR[0]; G0 = CUR[1:]
        else:
            status("Pick a level", ACCENT, 0); k = menu(LV, lv)
            if k < 0: continue
            lv = k
        while True:
            r = play(lv, OPT, G0); live(); G0 = None
            if r < 1:
                if r < 0: CUR = None
                break
            WINS[lv] += 1; hud(WINS[lv], LV[lv], "SOLVED", "LEVEL"); rect(PX - 4, ROW, W - PX + 4, H - ROW, BG); status("SOLVED! Well done", ACCENT, 0)
            if menu(("NEXT PUZZLE", "MAIN MENU"), 0) != 0: break
hud, menu_hud, status, item, stat, controls = keep(hud), keep(menu_hud, 1), keep(status, 0, lambda a: a[2]), keep(item, 0, lambda a: a[0]), keep(stat, 0, lambda a: a[0]), keep(controls)  # the draws the killswitch logs
if not (hub and hub.go): main()  # (opened from the home screen, it calls main() itself)
