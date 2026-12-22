#!/usr/bin/env python3
# BUG HUNT: a robot plays the calculator's own files with random keys, very fast and with no window, and says what goes wrong and
# where. Run python3 test.py for every game, or name some: python3 test.py snake chess
#   -n 20  play each game 20 times (each time differently)     -t 8  for up to 8 seconds each     --seed 5  start from game 5 (to repeat one)
#   -j 6  play 6 at once (2 unless you say: more is quicker, but can make the computer lag)
#   --slow  the screens that draw the most     --unrun  the lines of code no game reached
# What it looks for: errors; loops that never end; drawing the calculator can't do (see casioplot.py); a screen that comes back different
# after the black screen key (x, x) or after going HOME and back; scores that don't survive the save code; names used but never made;
# Python the calculator doesn't have; and an out of date copy-to-calculator folder.
import ast, builtins, json, os, random, re, signal, subprocess, sys, threading, time, traceback, types
sys.dont_write_bytecode = True
import play, casioplot as cp
KILL, HOME, DEL = 74, 12, 64
TURNS = ("chess", "mines", "nine", "pack", "slide")  # nothing moves by itself in these, so HOME and back must give the same screen
MODULES = {"casioplot", "math", "random", "sys", "gc"}  # what the calculator has of its own
class Done(BaseException): pass  # the robot has played enough
class Stuck(Exception): pass  # nothing drawn and no key read for too long

class Robot:
    def __init__(s, game, seed, secs):
        s.game, s.r, s.end, s.q, s.reads, s.shows, s.want, s.found, s.cost, s.back = game, random.Random(seed), time.monotonic() + secs, [], 0, 0, None, [], {}, 0
        r = s.r; s.keys = [14, 34, 23, 25] * r.choice((1, 3, 6)) + [24, 95] * r.choice((1, 2, 4)) + [13, 15, 31, 36, 91] + [81, 82, 83, 71, 72, 73, 61, 62, 63] * r.choice((0, 1, 1)) + [64, 22] * r.choice((0, 0, 1))
        if game == "chat": s.keys = [41, 42, 43, 44, 45, 46, 51, 52, 53, 54, 55, 56, 61, 62, 63, 71, 72, 73, 75, 81, 82, 83, 84, 85, 91, 92, 93, 94, 74] + [14, 34, 23, 25, 31, 32, 35, 64, 22] * 2 + [95] * r.choice((1, 4, 9))
        s.hold, s.gap = r.choice((2, 5, 12)), r.choice((5, 5, 12))
    def sleep(s, t): s.tick()
    def tick(s):
        if time.monotonic() > s.end: raise Done
        if hasattr(signal, "alarm"): signal.alarm(25)
    def bug(s, msg): s.found.append(msg)
    def show(s):
        s.tick(); s.shows += 1; k = cp.where(sys._getframe(2)); n, w = cp.count; cp.count[:] = [0, 0]
        c = s.cost.setdefault(k, [0, 0, 0]); d = n + 8 * w; c[0] += 1; c[1] += d; c[2] = max(c[2], d)
        if s.want and s.want[0] == "x":  # the screen drawn again after the black screen key?
            if s.dark < 0: s.dark = not any(cp.buf); s.want = s.want if s.dark else None  # (not dark: x wasn't taken, as it was still held)
            elif not sys.modules["gameui"]._G["AGAIN"][0]: s.same("the black screen key"); s.want = None
    def same(s, what):
        n, A, B = cp.W * 3, s.want[1], bytes(cp.buf); D = [i // 3 for i in range(0, len(A), 3) if A[i:i + 3] != B[i:i + 3]]
        if len(D) > (0 if s.name in TURNS and what[0] == "t" else 1500):  # (in the others something has moved on by a step or a spark has gone; after HOME, a message or a picked piece)
            X, Y = [i % cp.W for i in D], [i // cp.W for i in D]
            s.bug("The screen is different after %s\n     at %s|%d pixels, from %d,%d to %d,%d" % (what, s.want[2], len(D), min(X), min(Y), max(X), max(Y)))
            if os.environ.get("SHOTS"):
                p = os.path.join(os.environ["SHOTS"], "%s-%d-%d" % (s.game, s.r.randrange(10 ** 6), len(D)))
                for e, b in (("a", A), ("b", B)): open(p + e + ".ppm", "wb").write(b"P6 %d %d 255\n" % (cp.W, cp.H) + b)
    def key(s, who):
        s.tick(); s.reads += 1; f = sys._getframe(2)
        if who == "home" and s.game != "home":  # only to test HOME: back into the game
            if s.want and s.want[0] == "home": s.back += 1; return 0 if s.back % 12 < 8 else DEL
            if s.back < 0: s.back += 1; return 0  # (opening the game: it waits for no key)
            s.back = -8; s.q[:] = []; raise KeyboardInterrupt  # it quit to the home screen: AC, then open it again
        if s.want and s.want[0] == "home" and who != "home":
            if s.name in TURNS: s.same("HOME and back")
            s.want = None; s.q[:] = [0] * 6
        if not s.q: s.plan(who, f)
        k = s.q.pop(0)
        if k == "x": s.want, s.dark = ("x", bytes(cp.buf), cp.where(f)), -1; k = KILL
        if k == "home":
            k, g = HOME, sys.modules["gameui"]._G if who == "gameui" else {"SNAP": [0]}; s.want, s.back, on = ("home", bytes(cp.buf), cp.where(f)), 0, who == "gameui" and g["SNAP"][0]
            while f and on: on = f.f_code.co_name not in ("menu", "keycaps"); f = f.f_back
            s.name = s.game if on else ""  # (a menu isn't kept: it comes back to the game, or to the main menu)
        if k == "ac": s.back = -8; s.q[:] = []; raise KeyboardInterrupt
        return k
    def plan(s, who, f):
        r = s.r; p = r.random(); s.want = None; s.name = sys.modules["gameui"]._G.get("__name__") if who == "gameui" else ""
        if p < 0.03 and who == "gameui": s.q += [0] * 5 + ["x"] + [KILL] * r.randint(0, 5) + [0] * 6 + [KILL] * 6
        elif p < 0.04 and s.game != "home": s.q += [0] * 5 + ["home"]
        elif p < 0.043: s.q += ["ac"]
        else: s.q += [r.choice(s.keys)] * r.randint(1, s.hold) + [0] * r.randint(0, s.gap)

ASKS = """what is %w|who was %w|%w|%w %w %w|tell me about %w|define %w|how do you calculate %w|translate %w to spanish|how do you say %w in spanish|what does %w mean|translate hola %w|
%s|%s|%s|what is %s|solve %e=%n|solve %e=%e|solve %e=%n, %e=%n|expand %e|expand (%e)(%e)|factorise %e|factorise %n|simplify %e|simplify (%e)/(%e)|complete the square %e|rationalise %n/sqrt%n|differentiate %e|integrate %e|
integrate %e from %n to %n|%n %u to %u|how many %u in a %u|%n% of %n|increase %n by %n%|round %s to %n decimal places|round %s to %n sf|%s in standard form|hcf of %n and %n|lcm of %n and %n|factors of %n|is %n prime|%n mod %n|
%n in binary|%n in hex|binary %n to decimal|average of %n %n %n|median %n, %n, %n|%n!|%nC%n|area of a circle radius %n|volume of a cone radius %n height %n|area of a trapezium %n %n %n|%n as a fraction|
joke|fact|riddle|quiz|guess|%n|%n|stop|more|say more|help|roll %nd%n|flip|my name is %w|what is my name|i like %w|i feel %w|remember %w|what do you remember|babble about %w|continue the %w|next word the|catalog|%n|0|capital of %w|rock|
reverse %w|times table %n|%n times table|why|how|because|i am %n|random number %n %n|how many letters in %w|what about it|solve it|factorise it|%w is %w|%n %w %n""".replace("\n", "").split("|")
def talk(R):  # Calc Chat, asked straight out: thousands of questions, sums and nonsense
    import chat, know, idx, tr; r = R.r; chat.ready(); T = {}
    W = [w for L in (know.KB, idx.K) for e in L for w in e.split("=")[0].split("/") if w] + "the a you hello sun dogs eating profesora est\xe1 ?? : [ ' \" , . - + x".split() + ["", " "]
    def num(): return r.choice(("0", "1", "2", "-3", "7", "12", "0.5", "360", "1/2", "3.75", "1e5", "99999", str(r.randint(-50, 5000))))
    def ex(): return "".join([r.choice(("+", "-")) + r.choice(("", "2", "3", "12", "1/2", "sqrt3")) + r.choice(("x^2", "x", "x", "x^3", "y", "xy", "", "5")) for i in range(r.randint(1, 4))]).lstrip("+") or "x"
    def sum_(d=0): return num() if d > 2 or r.random() < 0.3 else r.choice(("%s+%s", "%s-%s", "%s*%s", "%s/%s", "%s^%s", "(%s)(%s)", "%s x %s", "%s %s", "nroot(%s,%s)", "logb(%s,%s)")) % (sum_(d + 1), sum_(d + 1)) if r.random() < 0.7 else r.choice(("sqrt(%s)", "sin(%s)", "tan %s", "log(%s)", "ln %s", "(%s)", "-%s", "%s!", "asin %s", "cbrt %s", "%s%%", "exp(%s)", "pi*%s", "ans+%s", "(%s")) % sum_(d + 1)
    while True:
        q = re.sub("%([wsenu])", lambda m: {"w": lambda: r.choice(W), "s": sum_, "e": ex, "n": num, "u": lambda: r.choice(list(chat.U) + ["bananas"])}[m.group(1)](), r.choice(ASKS))
        sys.stderr.write("\n? " + q); sys.stderr.flush()  # (so it's known which one never came back)
        R.reads += 1; R.tick(); t = time.monotonic(); signal.alarm(6)
        try: v = chat.reply(q)
        except Stuck: R.bug("Calc Chat never finishes|%r" % q); continue
        except Exception as e:
            L = [t for t in traceback.extract_tb(e.__traceback__) if "/calculator/" in t.filename]; R.bug("%s: %s\n     at %s|%r" % (type(e).__name__, e, " < ".join("%s:%d" % (os.path.basename(t.filename), t.lineno) for t in L[::-1][:4]), q)); continue
        if v is not None and type(v) is not str: R.bug("Calc Chat's answer isn't text|%r: %r" % (q, v))
        if time.monotonic() - t > 1: R.bug("Calc Chat is slow over this|%r: %.1f seconds here, far more on the calculator" % (q, time.monotonic() - t))
        if os.environ.get("SAY"): sys.stderr.write("> %s\n%s\n" % (q, v))

def run(game, seed, secs, unrun):  # one robot, one game: what it found, as a dict
    lines = {}
    if unrun:
        M = sys.monitoring; M.use_tool_id(3, "unrun"); M.set_events(3, M.events.LINE)
        def line(code, n):
            f = code.co_filename.replace("\\", "/")
            if "/calculator/" in f: lines.setdefault(f, set()).add(n)
            return M.DISABLE
        M.register_callback(3, M.events.LINE, line)
    random.seed(seed); R = Robot(game, seed, secs); sys.modules["homesave"] = None; cp.dev = R; err = None; out = sys.stdout; sys.stdout = open(os.devnull, "w")
    def stuck(*a): raise Stuck("no key read and nothing shown for 25 seconds")
    if hasattr(signal, "SIGALRM"): signal.signal(signal.SIGALRM, stuck)
    home = None
    try:
        home = play.load(R.sleep); home.welcome = lambda: None
        if game == "chat" and seed % 2 and hasattr(signal, "alarm"): sys.modules["homekey"].go = home.suspend; talk(R)
        while True: home.AT[:] = [game] if game != "home" else []; R.back = -8; home.resume()
    except Done: pass
    except BaseException as e:
        T = [t for t in traceback.extract_tb(e.__traceback__) if "/calculator/" in t.filename.replace("\\", "/")]
        err = "%s: %s\n     at %s" % (type(e).__name__, e, " < ".join("%s:%d" % (os.path.basename(t.filename), t.lineno) for t in T[::-1][:6]))
    if hasattr(signal, "alarm"): signal.alarm(0)
    if err: R.bug(err)
    if home and home.PEND is not None:  # the save code gives every number back?
        c = home.code(); D = home.decode(c)
        if D is None: R.bug("The save code can't be read back: " + c)
        for n, m in home.MODS.items():
            if D is None or not hasattr(m, "SAVE"): continue
            V, d = home.vals(m), home.DEF[n]; got = D.get(n, []); got = got + d[len(got):]
            if got != V: R.bug("%s: the save code changes %r to %r" % (n, V, got))
    sys.stdout = out
    return {"game": game, "seed": seed, "reads": R.reads, "shows": R.shows, "bugs": R.found + ["%s\n     at %s|%s" % (k + (v[1],)) for k, v in cp.BUGS.items()], "cost": R.cost, "lines": {f: sorted(v) for f, v in lines.items()}}

def static():  # what can be seen without playing
    B, files = [], {n: os.path.join(d, n) for d, _, N in os.walk(play.CALC) for n in N if n.endswith(".py")}; have = MODULES | {n[:-3] for n in files} | {"homesave"}
    out = os.path.join(play.ROOT, "copy-to-calculator")
    for n, p in sorted(files.items()):
        raw = open(p, "rb").read(); s = raw.decode("utf-8")
        if len(n) > 11: B.append("%s: the name is longer than 8 letters" % n)
        for i, l in enumerate(s.split("\n")): l.isascii() or B.append("%s:%d: a character the calculator may not have" % (n, i + 1))
        for a in ast.walk(ast.parse(s)):
            t = type(a).__name__
            if t in ("JoinedStr", "NamedExpr", "Match", "AsyncFunctionDef", "TryStar", "AnnAssign"): B.append("%s:%d: %s: the calculator's Python doesn't have it" % (n, a.lineno, t))
            for m in [x.name for x in a.names] if t == "Import" else [a.module] if t == "ImportFrom" else []:
                if m not in have: B.append("%s:%d: imports %s, which the calculator doesn't have" % (n, a.lineno, m))
        if n != "module.py":
            c = os.path.join(out, n)
            if not os.path.exists(c) or open(c, "rb").read() != raw: B.append("copy-to-calculator/%s is out of date: run collect.py" % n)
    cp.dev = Robot("home", 0, 60); sys.modules["homesave"] = None; home = play.load(cp.dev.sleep); hub = sys.modules["homekey"]; hub.go = home.suspend  # (go: so a game imported doesn't start)
    for n in sorted(files):
        if n in ("home.py", "keycg.py", "keytest.py", "module.py"): m = home if n == "home.py" else None
        else: m = __import__(n[:-3])
        if not m: continue
        def look(c):
            yield c
            for k in c.co_consts:
                if isinstance(k, types.CodeType): yield from look(k)
        import dis; C = list(look(compile(open(files[n], encoding="utf-8").read(), n, "exec"))); I = [(c, i) for c in C for i in dis.get_instructions(c)]
        made = set(vars(m)) | {i.argval for c, i in I if i.opname == "STORE_GLOBAL"} | set(dir(builtins))
        for name in sorted({i.argval for c, i in I if i.opname in ("LOAD_GLOBAL",)} - made): B.append("%s: uses %s, which is never made" % (n, name))
    return B

def main():
    A, n, t, first, slow, unrun, jobs_ = sys.argv[1:], 4, 4.0, 0, False, False, 2; G = []
    if A[:1] == ["--one"]: print(json.dumps(run(A[1], int(A[2]), float(A[3]), A[4] == "1"))); return
    while A:
        a = A.pop(0)
        if a == "-n": n = int(A.pop(0))
        elif a == "-t": t = float(A.pop(0))
        elif a == "--seed": first = int(A.pop(0)); n = 1
        elif a == "-j": jobs_ = max(1, int(A.pop(0)))
        elif a == "--slow": slow = True
        elif a == "--unrun": unrun = True
        elif a.startswith("-"): raise SystemExit(open(__file__, encoding="utf-8").read().split("import ast")[0])
        else: G.append(a)
    if hasattr(os, "nice"): os.nice(19)  # (out of the way of everything else the computer is doing)
    from concurrent.futures import ThreadPoolExecutor
    def one(j):  # (each in a Python of its own, as the games keep things in their modules)
        p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--one", j[0], str(j[1]), str(t), "01"[unrun]], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try: out, e = p.communicate(timeout=t + 40)
        except subprocess.TimeoutExpired: p.kill(); out, e = p.communicate(); return {"game": j[0], "seed": j[1], "reads": 0, "shows": 0, "bugs": ["It never came back|after " + e.split("\n")[-1]], "cost": {}, "lines": {}}
        try: return json.loads(out.strip().split("\n")[-1])
        except ValueError: return {"game": j[0], "seed": j[1], "reads": 0, "shows": 0, "bugs": ["The robot itself stopped: " + e[-800:]], "cost": {}, "lines": {}}
    names = [f[:-3] for f in os.listdir(os.path.join(play.CALC, "games")) if f not in ("chesslib.py", "guarddat.py")] + ["chat", "home"]; bad = 0
    for g in G:
        if g not in names: raise SystemExit("Games: " + " ".join(sorted(names)))
    G = G or sorted(names); jobs = [(g, first + i) for i in range(n) for g in G]
    print("Playing %d games %d times..." % (len(G), n), flush=True)
    with ThreadPoolExecutor(jobs_) as ex: R = list(ex.map(one, jobs))
    S = static(); bad += len(S)
    for b in S: print("FILES  " + b)
    for g in G:
        M = [r for r in R if r["game"] == g]; B = {}
        for r in M:
            for b in r["bugs"]: b, e = (b + "|").split("|")[:2]; B.setdefault(b, []).append((r["seed"], e))  # (e: the details, different each time)
        print("%-7s %7d keys read, %6d screens, %s" % (g, sum(r["reads"] for r in M), sum(r["shows"] for r in M), "no bugs found" if not B else "%d found:" % len(B))); bad += len(B)
        for b in B: print("   - %s\n     (%d times; game %s)" % (b, len(B[b]), "; ".join([("%d: %s" % e).rstrip(": ") for e in B[b][:3]])))
        if slow:
            C = {}
            for r in M:
                for k, (a, b, c) in r["cost"].items(): o = C.setdefault(k, [0, 0, 0]); o[0] += a; o[1] += b; o[2] = max(o[2], c)
            for k, (a, b, c) in sorted(C.items(), key=lambda e: -e[1][1])[:8]: print("     %6d screens, about %6d pixels each, most %6d: %s" % (a, b // a, c, k))
    if unrun:
        L = {}
        for r in R:
            for f, v in r["lines"].items(): L.setdefault(f, set()).update(v)
        for f in sorted(L):
            def look(c): return {x[2] for x in c.co_lines() if x[2]}.union(*[look(k) for k in c.co_consts if isinstance(k, types.CodeType)])
            m = sorted(look(compile(open(f, encoding="utf-8").read(), f, "exec")) - L[f] - {0})
            if m: print("Never run in %s: %s" % (os.path.basename(f), " ".join(map(str, m))))
    print("Nothing wrong found." if not bad else "%d thing%s to look at." % (bad, "s" * (bad != 1))); sys.exit(bad > 0)

if __name__ == "__main__": main()
