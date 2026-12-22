#!/usr/bin/env python3
# CALC GAMES on PC. Run it for the home screen with every game, or name a game to open it at once: python3 play.py snake
# It runs the calculator's own files, unchanged, from the calculator folder next to this one. casioplot.py stands in for the
# calculator's screen and keys, window.py shows them; anything the calculator couldn't do is printed here as a BUG with its file and line.
import os, sys, types
sys.dont_write_bytecode = True  # no clutter next to the calculator's files
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CALC = os.path.join(ROOT, "calculator")
sys.path[:0] = [HERE]; sys.path += [d for d, _, f in os.walk(CALC) if any(n.endswith(".py") for n in f)]  # (this folder first, so casioplot is the PC one)
SAVE = os.path.join(HERE, "homesave.py")
HELP = """Keys   arrows or WASD  move        Enter  EXE      Space  OK
       Esc or Backspace  DEL       H or Home  home screen
       0-9  digits   Shift  SHIFT   Q E  |< >|    T  TOOLS
       X  black screen   F1  save code   F2 F3  speed
Paddle Ball, 2 players: W S and I K.   Calc Chat: just type; Esc goes home."""

def load(sleep):  # the calculator's home.py, all but its last line, which starts it. sleep: the one thing swapped, as the calculator's counts loops to pass the time
    import gamekit; gamekit.sleep = sleep
    m = types.ModuleType("home"); p = m.__file__ = os.path.join(CALC, "shared", "home.py")
    with open(p, encoding="utf-8") as f: s = f.read().rstrip()
    if not s.endswith("\nresume()"): raise SystemExit("home.py has changed: its last line should be resume()")
    sys.modules["home"] = m; exec(compile(s[:-len("resume()")], p, "exec"), m.__dict__); return m

def keep(home):  # every game's scores and settings, in the calculator's own save code
    if home.PEND is None: return  # (closed before the old ones were read)
    with open(SAVE + ".new", "w") as f: f.write('S="%s"\n' % home.code())
    os.replace(SAVE + ".new", SAVE)

def main():
    want = sys.argv[1].lower().replace(".py", "") if len(sys.argv) > 1 else None
    try: import tkinter
    except ImportError: raise SystemExit("The games need tkinter, which this Python doesn't have.\nDebian, Ubuntu, Mint: sudo apt install python3-tk\nArch, CachyOS: sudo pacman -S tk\nFedora: sudo dnf install python3-tkinter")
    import window
    home = load(window.wait); names = [a[1] for a in home.APPS]
    if want and want not in names: raise SystemExit("Games: " + " ".join(names))
    import chatui; window.letters(chatui)
    print(HELP); window.open_()
    if want: home.AT[:] = [want]; home.welcome = lambda: None
    try: home.resume()
    except KeyboardInterrupt: pass
    finally: keep(home); window.close()

if __name__ == "__main__": main()
