# CASIOPLOT for PC: stands in for the calculator's own casioplot module, so the games run on a computer unchanged.
# The window and the keyboard are tkinter. Run play.py, not this.
import sys, time
import tkinter as tk
from pcfont import FONTS

__all__ = ["show_screen", "clear_screen", "set_pixel", "get_pixel", "draw_string", "getkey"]  # as on the calculator
W, H = 384, 192  # the calculator's screen; the window shows it pixel for pixel
READ = 0.00875  # seconds a key read takes on the calculator with no key down (measured there)
PIXEL, STRING, SHOW = 20e-6, 160e-6, 0.011  # rough guesses at what the calculator's drawing costs, so games aren't too fast here
MAXDRAW = 0.05  # but never wait longer than this for one screen, so menus stay quick
speed = [1.0]  # F2 slower, F3 faster

# ---- the screen: 3 bytes a pixel (red, green, blue) ----
buf = bytearray(b"\xff" * (W * H * 3))
_cost = [0.0]
def _rgb(c): return bytes((int(c[0]) & 255, int(c[1]) & 255, int(c[2]) & 255))
def clear_screen(): buf[:] = b"\xff" * (W * H * 3)
def set_pixel(x, y, color=(0, 0, 0)):
    _cost[0] += PIXEL; x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H: i = (y * W + x) * 3; buf[i:i + 3] = _rgb(color)
def get_pixel(x, y):
    x, y = int(x), int(y)
    if not (0 <= x < W and 0 <= y < H): return None
    i = (y * W + x) * 3; return tuple(buf[i:i + 3])
def draw_string(x, y, s, color=(0, 0, 0), size="medium"):
    _cost[0] += STRING; x, y, p, G = int(x), int(y), _rgb(color), FONTS[size]
    for ch in str(s):
        adv, runs = G.get(ch) or G["?"]
        if x >= W: break
        for r, a, b in runs:  # each run of ink: row, first column, end column
            r += y; a, b = max(0, x + a), min(W, x + b)
            if 0 <= r < H and a < b: i = (r * W + a) * 3; buf[i:i + 3 * (b - a)] = p * (b - a)
        x += adv

# ---- the window ----
root = _pic = None  # the window; the picture in it
_shut = [False]
_old = bytearray(W * H * 3)  # the screen as the window has it, so only what changed is sent
def _title(): root.title("Calc Games" + ("" if speed[0] == 1 else "  -  speed %d%%" % round(speed[0] * 100)))
def _open():
    global root, _pic
    try: root = tk.Tk(className="calcgames")
    except tk.TclError as e: raise SystemExit("Can't open a window: %s" % e)
    root.configure(bg="black"); root.geometry("%dx%d" % (W, H)); root.resizable(False, False); _title()
    try: root.attributes("-type", "dialog")  # (Linux: so a tiling window manager floats it at its own size)
    except tk.TclError: pass
    _pic = tk.PhotoImage(master=root, width=W, height=H); clear_screen()
    tk.Label(root, image=_pic, bd=0, highlightthickness=0, bg="black").place(relx=0.5, rely=0.5, anchor="center")
    root.protocol("WM_DELETE_WINDOW", lambda: _shut.__setitem__(0, True))
    root.bind("<Configure>", _size)
    root.bind("<KeyPress>", lambda e: key_down(e.keysym, e.keycode, e.char)); root.bind("<KeyRelease>", lambda e: key_up(e.keycode))
    root.bind("<FocusOut>", lambda e: (held.clear(), _going.clear()))  # clicked away: let every key go
    _upload(); root.update(); root.focus_force()
_asks = [0]
def _size(e):  # some window managers open it at a size of their own: ask again for the calculator's (a few times, then let them have it)
    if e.widget is root and (e.width, e.height) != (W, H) and _asks[0] < 5: _asks[0] += 1; root.after(30, lambda: root.geometry("%dx%d" % (W, H)))
def _close():
    if root: root.destroy()
def _upload():  # send the window what changed: in bands of 16 rows, each from its first changed block of 16 columns to its last
    n = W * 3
    for y in range(0, H, 16):
        if buf[y * n:(y + 16) * n] == _old[y * n:(y + 16) * n]: continue
        X = [x for x in range(0, W, 16) if any(buf[r * n + x * 3:r * n + x * 3 + 48] != _old[r * n + x * 3:r * n + x * 3 + 48] for r in range(y, y + 16))]
        a, b = X[0], X[-1] + 16; d = b"".join([buf[r * n + a * 3:r * n + b * 3] for r in range(y, y + 16)])
        root.tk.call(_pic, "put", b"P6 %d 16 255\n" % (b - a) + d, "-format", "ppm", "-to", a, y, b, y + 16)
    _old[:] = buf
def show_screen():
    _upload(); d = min(MAXDRAW, _cost[0] + SHOW); _cost[0] = 0.0; wait(d)

# ---- the keys (by tkinter's names) ----
UP, DOWN, LEFT, RIGHT, SHIFT, NOTE = 14, 34, 23, 25, 31, 1000
KEYS = {"Up": UP, "Down": DOWN, "Left": LEFT, "Right": RIGHT, "w": UP, "s": DOWN, "a": LEFT, "d": RIGHT,  # arrows, or WASD
    "Return": 95, "KP_Enter": 95, "space": 24, "Escape": 64, "BackSpace": 64, "Delete": 64,  # Enter: EXE; Space: OK; Esc, Backspace, Delete: DEL
    "Home": 12, "h": 12, "Prior": 13, "Next": 15, "q": 13, "e": 15, "bracketleft": 13, "bracketright": 15,  # Home, H: HOME; Page Up/Down, Q/E: |< >|
    "Shift_L": SHIFT, "Shift_R": SHIFT, "Tab": 36, "t": 36, "c": 35, "v": 33, "F1": 21, "x": 74, "KP_Multiply": 74,  # Tab, T: TOOLS; C: CATALOG; F1: SETTINGS (save code); X: black screen
    "period": 92, "KP_Decimal": 92, "KP_Delete": 92}
for _i, _c in enumerate((91, 81, 82, 83, 71, 72, 73, 61, 62, 63)):  # digits, and the keypad's (Num Lock on or off)
    for _k in (str(_i), "KP_%d" % _i, "KP_" + "Insert End Down Next Left Begin Right Home Up Prior".split()[_i]): KEYS[_k] = _c
PADDLE = {"w": SHIFT, "s": 91, "i": 36, "k": 95}  # Paddle Ball, 2 players: W/S left, I/K right
CHAT = {"Up": UP, "Down": DOWN, "Left": LEFT, "Right": RIGHT, "Return": 95, "KP_Enter": 95, "Escape": 12, "BackSpace": 64, "Delete": 64, "Home": 12, "Tab": 35}  # Calc Chat (letters are typed): Esc: home screen, Tab: catalog
held, taps, typed, _going, _n = [], [], [], {}, [0]  # keys down now, newest last; quick taps no read has seen yet; Calc Chat's typing; keys maybe let go; reads
_who = [None]  # the module that read the keys last
def _game():  # the game that's running, by its module's name (None: the home screen or the chat)
    g = sys.modules.get("gameui"); return g._G.get("__name__") if g and _who[0] not in ("home", "chatui") else None
def key_down(name, code, char=""):
    if len(name) == 1: name = name.lower()  # (Caps Lock)
    again = _going.pop(code, None) is not None or any(e[0] == code for e in held)  # a held key repeats: tkinter says down, up, down, up...
    if name in CHAT: typed.append(CHAT[name])
    elif len(char) == 1 and 32 <= ord(char) < 127: typed.append(NOTE + ord(char))
    if again: return
    if name in ("F2", "F3"): speed[0] = min(3.0, max(0.25, speed[0] + (0.25 if name == "F3" else -0.25))); _title()
    else:
        k = (_game() == "paddle" and PADDLE.get(name)) or KEYS.get(name)
        if k: held.append([code, k, 0])
def key_up(code): _going[code] = time.monotonic()  # let go, unless it's down again at once (a repeat)
def _pump():  # take what the window has to say
    root.update(); now = time.monotonic()
    if _shut[0]: raise SystemExit  # the window was closed
    for c in [c for c in _going if now - _going[c] > 0.012]:
        del _going[c]
        for e in [e for e in held if e[0] == c]:
            held.remove(e)
            if not e[2]: taps.append((e[1], now))
def wait(s):  # wait s seconds, keeping the window alive
    s /= speed[0]; end = time.monotonic() + s
    while True:
        _pump(); left = end - time.monotonic()
        if left <= 0: return
        time.sleep(min(left, 0.01))
def getkey():
    _who[0] = sys._getframe(1).f_globals.get("__name__"); _pump()
    if _who[0] == "chatui":  # Calc Chat: each letter once, let go in between
        _n[0] += 1; taps.clear()
        if typed and _n[0] > 4: _n[0] = 0; return typed.pop(0)
        time.sleep(0.001 if typed else 0.005); return 0
    typed.clear(); now = time.monotonic()
    while taps:
        k, t = taps.pop(0)
        if now - t < 0.3: return k
    if not held: wait(READ); return 0
    for e in held: e[2] = 1
    K, g = [e[1] for e in held], _game()
    if g == "lander" and UP in K: return 61 if LEFT in K else 63 if RIGHT in K else UP  # engine and turn at once
    if g == "paddle" and len(K) > 1: _n[0] += 1; return K[_n[0] % len(K)]  # two players' keys take turns
    return K[-1]
