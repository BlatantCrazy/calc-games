# CASIOPLOT for PC: the calculator's screen and keys, as its own casioplot module gives them to the games: the same six
# functions, nothing more. It knows nothing about any game. It's strict: when a game asks for something the calculator can't
# do, or does differently, it says so and where (see BUGS), instead of quietly making it work.
# What's behind it is dev: window.py (a window and a keyboard, for playing) or test.py (a robot that hunts for bugs).
import sys
from pcfont import FONTS

__all__ = ["show_screen", "clear_screen", "set_pixel", "get_pixel", "draw_string", "getkey"]  # as on the calculator
W, H = 384, 192
buf = bytearray(b"\xff" * (W * H * 3))  # the screen: 3 bytes a pixel (red, green, blue)
count = [0, 0]  # pixels and strings drawn since dev last looked
dev = None  # has show(), called by show_screen, and key(who), the key code down now (0: none); who: the module asking

# ---- what a game did wrong: said once for each place in its code ----
BUGS = {}  # (message, where) -> [how many times, the details the first time]
def where(f):  # the calculator's files and lines that led here, innermost first
    L = []
    while f and len(L) < 6:
        n = f.f_code.co_filename.replace("\\", "/")
        if "/calculator/" in n: L.append("%s:%d" % (n.rsplit("/", 1)[1], f.f_lineno))
        f = f.f_back
    return " < ".join(L)
def bug(msg, more, f=None):
    w = where(f or sys._getframe(2)); k = (msg, " < ".join(w.split(" < ")[:2]))
    if k in BUGS: BUGS[k][0] += 1; return
    BUGS[k] = [1, more]; print("BUG: %s: %s\n     at %s" % (msg, more, w), file=sys.stderr)
def _whole(x, y, what):
    if type(x) is not int or type(y) is not int: bug("%s not at whole numbers" % what, "%r, %r" % (x, y), sys._getframe(2))
    return int(x), int(y)
def _rgb(c):
    try:
        if len(c) == 3 and type(c[0]) is type(c[1]) is type(c[2]) is int: return bytes(c)
    except (TypeError, ValueError): pass
    bug("A colour that isn't three whole numbers from 0 to 255", "%r" % (c,), sys._getframe(2))
    try: return bytes([min(255, max(0, int(v))) for v in c][:3])
    except TypeError: return b"\0\0\0"

# ---- the six functions ----
def clear_screen(): buf[:] = b"\xff" * (W * H * 3)
def show_screen(): dev.show()
def getkey(): return dev.key(sys._getframe(1).f_globals.get("__name__"))
def set_pixel(x, y, color=(0, 0, 0)):
    count[0] += 1
    if type(x) is not int or type(y) is not int: x, y = _whole(x, y, "set_pixel")
    c = _rgb(color)
    if 0 <= x < W and 0 <= y < H: i = (y * W + x) * 3; buf[i:i + 3] = c  # (off the screen: nothing happens)
def get_pixel(x, y):
    if type(x) is not int or type(y) is not int: x, y = _whole(x, y, "get_pixel")
    if not (0 <= x < W and 0 <= y < H): bug("get_pixel off the screen", "at %d, %d" % (x, y)); return None
    i = (y * W + x) * 3; return tuple(buf[i:i + 3])
def draw_string(x, y, s, color=(0, 0, 0), size="medium"):
    count[1] += 1
    if type(x) is not int or type(y) is not int: x, y = _whole(x, y, "draw_string")
    p = _rgb(color)
    if type(s) is not str: bug("draw_string of something that isn't text", repr(s)); s = str(s)
    if size not in FONTS: bug("A font that isn't small, medium or large", repr(size)); size = "medium"
    if x < 0 or y < 0: bug("draw_string starts left of the screen or above it: the calculator can't", "%r at %d, %d" % (s[:20], x, y))
    G = FONTS[size]
    for ch in s:
        if ch not in G: bug("draw_string of a letter the calculator's font may not have", repr(ch))
        adv, runs = G.get(ch) or G["?"]
        if x >= W: break
        for r, a, b in runs:  # each run of ink: row, first column, end column
            r += y; a, b = max(0, x + a), min(W, x + b)
            if 0 <= r < H and a < b: i = (r * W + a) * 3; buf[i:i + 3 * (b - a)] = p * (b - a)
        x += adv
