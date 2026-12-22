# CHATUI (fx-CG100): Calc Chat's screen, so it looks like the games: the chat above, the line you type at the bottom. Copy it next to chat.py.
# Letter lock (abc/ABC): keys type their orange letters (A on x ... Z on 0, . is a space); ALPHA swaps abc and ABC. SHIFT, ALPHA: lock or
# unlock. Unlocked (123): numbers, and the maths keys type sqrt( ^ ^2 exp( , sin( cos( tan( ( ) *10^ ans; ALPHA: the next key is a letter
# (a), twice: a capital (A). SHIFT then a key: its green function (nroot( logb( log( ln( asin( pi = [ ] ...), or a letter in the other case.
# CATALOG (or TOOLS, VARIABLE): accents, functions, symbols to pick. Up: your last message again  Left, right: move the cursor  EXE/OK: send  DEL/BACK: delete (on an
# empty line: leave the chat)  HOME (or send home): the home screen  AC: stop (from the home screen: back to the Shell, R() comes back).
import casioplot as _cp
try: import homekey as hub  # homekey.py: the home screen (home.py); hub.go pauses the chat and shows it
except ImportError: hub = None
_F = hub.FONTS if hub and hub.FONTS else None  # the home screen's font measures, if it ran: (FM, AW, TL)
_Z = "large" if _F and _F[1]["large"]["M"] * 32 <= 378 else "medium"  # the chat's font: large if 30 characters fit
_LH, _T = (_F[0][_Z][2] + 6, max(0, _F[0][_Z][1] - 2)) if _F else (16, 0)  # line height; blank rows above the letters
_INK, _YOU, _DIM, _W = (0, 0, 0), (30, 90, 200), (150, 150, 160), (255, 255, 255)
_PAD = {91: "0", 81: "1", 82: "2", 83: "3", 71: "4", 72: "5", 73: "6", 61: "7", 62: "8", 63: "9", 92: ".", 84: "+", 85: "-", 74: "*", 75: "/"}
_ABC = dict(zip((41, 42, 43, 44, 45, 46, 51, 52, 53, 54, 55, 56, 61, 62, 63, 71, 72, 73, 74, 75, 81, 82, 83, 84, 85, 91, 92), "abcdefghijklmnopqrstuvwxyz "))  # ALPHA letters: X=A ... 0=Z, .=space
_FN = {41: "x", 42: "/", 43: "sqrt(", 44: "^", 45: "^2", 46: "exp(", 51: ",", 52: "sin(", 53: "cos(", 54: "tan(", 55: "(", 56: ")", 93: "*10^", 94: "ans"}  # 123 mode: the maths keys (94: FORMAT, Ans in orange)
_SF = {41: "->", 43: "nroot(", 44: "logb(", 45: "log(", 46: "ln(", 51: ":", 52: "asin(", 53: "acos(", 54: "atan(", 55: "=", 61: "pi", 63: "i", 71: "[", 72: "]", 85: "-"}  # SHIFT then a key: its green function
_SH, _AL, _BK = 31, 32, 22  # SHIFT, ALPHA, BACK (key codes matched to a photo of the keys and the manual's code map)
_CK = (33, 35, 36)  # VARIABLE, CATALOG, TOOLS: open the catalog (12 HOME, 13/15 tabs, 16/26 page up/down, 21 SETTINGS do nothing here)
_SY = "? ! . , ' \" ( ) [ ] = < > + - * / ^ % : ; # & @ $ ~ | _".split()
_PL = dict(zip("\xe1\xe9\xed\xf3\xfa\xfc\xf1\xc1\xc9\xcd\xd3\xda\xdc\xd1\xd7\xf7", "aeiouunAEIOUUNx/")); _PL.update({"\xbf": "", "\xa1": "", "\xb1": "+/-", "\xb0": " deg"})  # what the screen can't draw: its plain letter
_L, _ST, _K, IDLE = [], {"iy": 0, "dr": [], "a": 1, "u": 0, "o": 0, "i": 0, "sh": 0, "p": "", "c": (0, 0)}, [-1, 0], []  # lines; iy, dr: typed line top, drawn; a: alpha lock; u: caps; o: one-key ALPHA; i: cursor; sh: SHIFT; p: last line; c: catalog place
_MU = [None]  # mathui.py (maths drawn like a textbook), loaded with the first line of maths, with its font measures (0: none, so plain text)
def _mu():  # mathui.py, loaded the first time with its font measures (0: no mathui.py, or no memory for it, so plain text)
    if _MU[0] is None:
        try:
            import mathui; A = _F[1] if _F else None
            if A: W, M = lambda s, z: sum([A[z].get(c, A[z]["M"]) for c in s]), dict([(z, _F[0][z][1:3]) for z in _F[0]])
            else: W, M = mathui.fonts(("medium", "small"))  # (measured here when the home screen hasn't: it draws, so the screen is drawn again after)
            _MU[:] = [mathui, W, M, 2 - _T + sum(M[_Z]), 1 + (M[_Z][1] > 13)]  # ..., rows from a line's top to under its letters, line thickness
        except Exception: _MU[0] = 0
    return _MU[0]
def _math(t):  # a reply line's maths layout (roots, powers, stacked fractions), or None: plain text
    if not [1 for m in ("^", "sqrt", "cbrt", "root", "logb", "/", "pi", " x", "+/-") if m in t] or not _mu(): return None
    try: return _MU[0].lay(t, _Z, _MU[1], _MU[2], _MU[4], 376, 2 * _LH)
    except Exception: return None
def _hh(B):  # a chat line's rows above its baseline and below (maths can make it taller), or (its height, 0)
    if not B: return _LH, 0
    a = _MU[3]; return max(a, B.a + 1, -min([t[2] for t in B.I if t[0] == "s"] + [0])), max(_LH - a, B.d + 1)
def _box(x, y, w, h, c):
    sp = _cp.set_pixel
    for j in range(y, y + h):
        for i in range(x, x + w): sp(i, j, c)
def _press(idle=None):  # wait for the next key press (a key counts as let go after 3 reads with no key, as keys bounce); idle: run after 20 reads with none
    while True:
        k = _cp.getkey()
        if hub: hub.SH = 250 if k == 31 else 0 if k else max(0, getattr(hub, "SH", 0) - 1)  # SHIFT pressed lately: AC then means OFF (the home screen goes dark)
        if not k: _K[1] += 1; _K[0] = 0 if _K[1] > 2 else _K[0]; IDLE and idle and _K[1] > 20 and idle(); continue
        if k == _K[0]: _K[1] = 0; continue
        _K[0], _K[1] = k, 0; return k
# The line being typed is text, with the maths keys' templates in it: a tag, its boxes split by _SP, then _EN. Every place in it is a cursor place.
_TG, _SP, _EN = "\x01\x02\x03\x04\x05", "\x1e", "\x1f"  # tags: sqrt, nroot, logb, power, fraction; box divider; end
_TP = {42: "\x05\x1e\x1f", 43: "\x01\x1f", 44: "\x04\x1f", 45: "\x042\x1f", 46: "e\x04\x1f", 93: "*10\x04\x1f"}  # 123 mode: fraction, root, power, x^2, e^, x10^
_TS = {43: "\x02\x1e\x1f", 44: "\x03\x1e\x1f"}  # SHIFT: nth root, log to a base
_LX = {"\x01": "sqrt(%s)", "\x02": "nroot(%s,%s)", "\x03": "logb(%s,%s)", "\x04": "^%s", "\x05": "(%s/%s)"}
def _lin(s, i=0):  # the line as text for the chat (from i to the end of its box): sqrt(a), nroot(a,b), logb(a,b), ^a, (a/b); and where it stopped
    o = ""
    while i < len(s) and s[i] not in _SP + _EN:
        c = s[i]; i += 1
        if c in _TG:
            A = []
            while 1:
                a, i = _lin(s, i); A.append(a if c < "\x04" or a and not [1 for q in a if not (q.isalpha() or q.isdigit() or q == ".")] else "(" + a + ")"); i += 1
                if i > len(s) or s[i - 1] == _EN: break
            c = _LX[c] % tuple(A)
        o += c
    return o, i
def _in(s, i):  # where the innermost template the cursor place i is in starts, or -1
    d = 0
    while i:
        i -= 1; c = s[i]
        if c == _EN: d += 1
        elif c in _TG:
            if not d: return i
            d -= 1
    return -1
def _ends(s, t):  # where the template starting at t has its box dividers and its end
    E, d, j = [], 0, t
    while j + 1 < len(s):
        j += 1; c = s[j]
        if c in _TG: d += 1
        elif c == _EN and d: d -= 1
        elif c in _SP + _EN and not d:
            E.append(j)
            if c == _EN: break
    return E
def _tk(s, i, c):  # mathui tokens for s from i to the end of its box, with the cursor at c (an empty box is drawn as one); and where it stopped
    L = []
    while 1:
        if i == c: L.append(["cur"])
        if i >= len(s) or s[i] in _SP + _EN: return L, i
        t = s[i]; i += 1
        if t in _TG:
            A = []
            while 1:
                a, i = _tk(s, i, c); A.append([["box", 1]] if a == [["cur"]] else a or [["box"]]); i += 1
                if i > len(s) or s[i - 1] == _EN: break
            L.append(["r", A[0], 0] if t == "\x01" else ["r", A[1], A[0]] if t == "\x02" else ["lb", A[0], A[1]] if t == "\x03" else ["^", A[0]] if t == "\x04" else ["f", A[0], A[1], ["g", A[0]], ["g", A[1]]])
        else: L.append(["x"] if t == "*" and _MU[0] else ["c", t])
def _rows(s, c, p="> "):  # line s laid out in rows that fit across the screen, the cursor at c (-1: none): [(row, height)], and the cursor's row
    if not [1 for q in s if q in _TG] or not _mu():  # plain text: 32 letters a row
        t = p + (s[:c] + "|" + s[c:] if c >= 0 else s); return [(t[i:i + 32], _LH) for i in range(0, len(t), 32)], max(0, len(p) + c) // 32
    m, W, M, th = _MU[0], _MU[1], _MU[2], _MU[4]; R, x = [[]], 0
    for N in [["c", q] for q in p] + _tk(s, 0, c)[0]:
        w = W(N[1], _Z) if N[0] == "c" else m._row([N], _Z, W, M, th, 1).w
        if x + w > 376 and R[-1]:  # a new row (after the last space if there is one)
            k = [j + 1 for j in range(len(R[-1]) - 1) if R[-1][j][0] == ["c", " "]]; k = k[-1] if k else len(R[-1])
            R.append(R[-1][k:]); del R[-2][k:]; x = sum([q[1] for q in R[-1]])
        R[-1].append((N, w)); x += w
    O, r = [], 0
    for L in R:
        L = [q[0] for q in L]; B = m._row(L, _Z, W, M, th, 1); O.append((B, max(_LH, B.a + B.d + 4)))
        if "cur" in repr(L): r = len(O) - 1
    return O, r
def _win(R, r):  # the rows shown: the cursor's, then as many above it (then below) as fit in 96 rows; and their height
    a = b = r; h = R[r][1]
    while a and h + R[a - 1][1] <= 96: a -= 1; h += R[a][1]
    while b + 1 < len(R) and h + R[b + 1][1] <= 96: b += 1; h += R[b][1]
    return R[a:b + 1], h
def _put(t, c):  # one row of the typed line in colour c
    B, y = t
    if isinstance(B, str): _cp.draw_string(4, y - _T, B, c, _Z)
    else: _MU[0].draw(B, 4, y + B.a + 1, c, _cp.draw_string, _cp.set_pixel)
def _line(s, R=None):  # the line being typed (taller when it needs more rows: then the whole screen again); the old one drawn again in white wipes it
    if not R: _ST["i"] = min(_ST["i"], len(s)); R = _win(*_rows(s, _ST["i"]))
    y = 190 - R[1]
    if y != _ST["iy"]: return _all(s)
    for t in _ST["dr"]: _put(t, _W)
    D = []
    for B, h in R[0]: D.append((B, y)); y += h
    _ST["dr"] = D
    for t in D: _put(t, _YOU)
def _bot(s):  # after clearing the screen: the line being typed and the rule above it
    _ST["i"] = min(_ST["i"], len(s)); R = _win(*_rows(s, _ST["i"])); _ST["iy"], _ST["dr"] = 190 - R[1], []; _box(0, 187 - R[1], 384, 1, _DIM); _line(s, R)
def _mode():  # abc/ABC (letter lock), a/A (the next key is a letter) or 123 (numbers and maths), top right like Casio's alpha mark; SHIFT when it's pressed
    a, o = _ST["a"], _ST["o"]; t = ("ABC" if _ST["u"] else "abc") if a else "A" if o == 2 else "a" if o else "123"
    _box(350, 0, 34, 14, _INK if a or o else _W); _cp.draw_string(353, 0, t, _W if a or o else _INK, "small")
    _box(306, 0, 42, 14, _INK if _ST["sh"] else _W)
    if _ST["sh"]: _cp.draw_string(309, 0, "SHIFT", _W, "small")
def _all(s):  # the whole screen
    _cp.clear_screen(); _bot(s); k, y = len(_L), 0
    while k and y + sum(_hh(_L[k - 1][2])) <= _ST["iy"] - 3: k -= 1; y += sum(_hh(_L[k][2]))  # the last lines that fit
    y = 0
    for t, c, B in _L[k:]:
        a, b = _hh(B)
        if B: _MU[0].draw(B, 4, y + a, c, _cp.draw_string, _cp.set_pixel)
        else: _cp.draw_string(4, y + 2 - _T, t, c, _Z)
        y += a + b
    _mode(); _cp.show_screen()
def _idle(s):  # chat.py's waiting work (loading know.py, brain.py and cat.py), with "loading" top right meanwhile; then the screen again
    _cp.draw_string(254, 0, "loading", _DIM, "small"); _cp.show_screen(); IDLE.pop(0)(); _all(s)
def _cats():  # the catalog's sections: accents (typed as the n~ style shortcuts, as the screen can't draw them), functions, symbols
    try: import cat; a, f = list(cat.KEYS), cat.CAT[1][1]
    except ImportError: a, f = [], "sqrt( cbrt( ^ pi sin( cos( tan( log( ln( exp( abs( !".split()
    return (("Accents", a), ("Functions", f), ("Symbols", _SY))
def _cell(C, n, i, on):  # one item of the catalog (on: picked, white on black)
    x, y = 2 + i % 6 * 63, 20 + i // 6 * 17
    _box(x, y, 62, 16, _INK if on else _W); _cp.draw_string(x + 4, y, C[n][1][i], _W if on else _INK, "medium")
def _catalog(s):  # CATALOG: arrows pick (past the edge: the next section), OK or EXE types it; DEL or CATALOG closes it
    C = [x for x in _cats() if x[1]]; n, i = _ST["c"]; n = n % len(C); i = min(i, len(C[n][1]) - 1); new = 1
    while True:
        if new:
            _cp.clear_screen(); _cp.draw_string(4, 0, "CATALOG  < %s >  %d/%d" % (C[n][0], n + 1, len(C)), _INK, "medium")
            for j in range(len(C[n][1])): _cell(C, n, j, j == i)
            _cp.draw_string(4, 20 + (len(C[n][1]) + 5) // 6 * 17 + 4, "Arrows: pick  OK: type it  DEL: back", _DIM, "small")
            _bot(s); _cp.show_screen(); new = 0
        k = _press(); N = len(C[n][1]); _ST["c"] = (n, i)
        if k in (24, 95): return C[n][1][i]
        if k in (64, _BK, 12) or k in _CK: return ""
        j = i + (k == 25) - (k == 23) + 6 * ((k == 34) - (k == 14))
        if k not in (14, 23, 25, 34): continue
        if 0 <= j < N: _cell(C, n, i, 0); i = j; _cell(C, n, i, 1); _cp.show_screen(); continue
        n = (n + (1 if j >= N else -1)) % len(C); M = len(C[n][1]); i = 0 if k == 25 else M - 1 if k == 23 else min(i % 6 if k == 34 else (M - 1) // 6 * 6 + i % 6, M - 1); new = 1
def _home(s):  # HOME: the home screen, while the chat waits; back here, draw it again
    _ST["k"] = s  # (the home screen leaves the chat: the line being typed is kept)
    if hub and hub.go and hub.go("chat"): _all(s); return 1
def print(*a):  # the chat's lines go up the screen (drawn when it waits for you)
    for t in " ".join([str(x) for x in a]).split("\n"): t = "".join([_PL.get(c, c) for c in t]) if [1 for c in t if c > "~"] else t; _L.append((t, _INK, _math(t)))
    del _L[:-40]
def _ins(s, ch):  # ch typed at the cursor, which moves past it
    i = _ST["i"]; _ST["i"] = i + len(ch); return s[:i] + ch + s[i:]
def _ud(s, i, d):  # up (d -1) or down (d 1) from cursor place i: the end of the box above or below in the template it's in (or one round it); i if none; -1: not in one
    t, n = _in(s, i), -1
    while t >= 0:
        E = _ends(s, t); b = len([j for j in E if j < i]) + d; n = i
        if 0 <= b < len(E): return E[b]
        t = _in(s, t)
    return n
def _tpl(s, t):  # template t typed at the cursor, which goes into its first box if that's empty (or after it)
    i = _ST["i"]; j = [j for j in range(1, len(t)) if t[j] in _SP + _EN and t[j - 1] in _TG]; s = _ins(s, t)
    if j: _ST["i"] = i + j[0]
    return s
def input(p=""):  # type with the calculator's keys; EXE sends it
    s, e = _ST.pop("k", ""), 0; _ST["sh"] = _ST["o"] = 0; _ST["i"] = len(s); _all(s)  # e: the last key was a DEL that emptied the line
    try:
        while True:
            k = _press(lambda: _idle(s)); d, e, sh, o = e, 0, _ST["sh"], _ST["o"]; _ST["sh"] = _ST["o"] = 0
            if k == 12 and not _home(s) or k in (64, _BK) and not s and not d: raise EOFError  # leave the chat (main() stops at EOFError): HOME with no home screen to go to, or DEL on an empty line (not the press right after emptying it)
            elif k == 12: pass
            elif k == _SH: _ST["sh"] = not sh; _mode(); _cp.show_screen()
            elif k == _AL:  # SHIFT, ALPHA: letter lock on or off; locked: abc <-> ABC; unlocked: a (one letter), A, then 123 again
                if sh: _ST["a"] ^= 1; _ST["u"] = 0
                elif _ST["a"]: _ST["u"] ^= 1
                else: _ST["o"] = (o + 1) % 3
                _mode(); _cp.show_screen()
            elif k in _CK: s = _ins(s, _catalog(s)); _all(s)
            elif k in (14, 34, 23, 25, 64, _BK):  # up, down: the box above or below (or up: the last message again); left, right: move the cursor (past an end: round to the other); DEL: delete before it
                i = _ST["i"]; j = _ud(s, i, (k == 34) * 2 - 1) if k in (14, 34) else -1
                if j >= 0: _ST["i"] = j
                elif k == 14: s = _ST["p"] or s; _ST["i"] = len(s)
                elif k in (23, 25): _ST["i"] = (i + k - 24) % (len(s) + 1)
                elif i and s[i - 1] in _TG + _SP + _EN:  # at a box's edge: a template with all its boxes empty goes, else the cursor steps back into it
                    t = i - 1 if s[i - 1] in _TG else _in(s, i - 1); E = _ends(s, t)
                    if E and not [q for q in s[t + 1:E[-1]] if q != _SP]: s = s[:t] + s[E[-1] + 1:]; _ST["i"] = t; e = not s
                    else: _ST["i"] = i - 1
                elif i: s = s[:i - 1] + s[i:]; _ST["i"] = i - 1; e = not s
                _line(s); _mode(); _cp.show_screen()
            elif k in (95, 24) and s.strip():
                if s.strip().lower() == "home" and _home(""): s = ""; continue
                _ST["p"] = s; _L.extend([(B, _YOU, None) if isinstance(B, str) else ("", _YOU, B) for B, h in _rows(s, -1, p)[0]])  # (drawn as typed)
                s = _lin(s)[0]; return s + ")" * (s.count("(") - s.count(")"))  # (closing any brackets left open)
            elif (_TS.get(k) if sh else None if _ST["a"] or o else _TP.get(k)) and (_MU[0] or _MU[0] is None and _mu() and _all(s) is None):  # a template (loading mathui.py the first time)
                s = _tpl(s, _TS[k] if sh else _TP[k]); _line(s); _mode(); _cp.show_screen()
            else:
                ch = _SF.get(k) if sh else None
                if not ch and (_ST["a"] or o): ch = _ABC.get(k, ""); ch = ch.upper() if (o == 2 if o else _ST["u"]) ^ sh else ch
                if not ch and not _ST["a"]: ch = _PAD.get(k) or _FN.get(k)
                if ch: s = _ins(s, ch); _line(s)
                _mode(); _cp.show_screen()
    except KeyboardInterrupt:  # AC: tell the home screen (the chat stops itself), so it stops too
        if hub and hub.go: hub.AC = 1
        raise
