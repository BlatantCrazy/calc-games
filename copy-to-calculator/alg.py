# CALC CHAT's maths (calculator and PC): put it next to chat.py, which loads it when a message has a number. Exact algebra: expand,
# factorise, solve, complete the square, surds, fractions; a number is (top, bottom), an expression {(k, letters): number} meaning
# number*sqrt(k)*letters (3x^2y*sqrt2 is {(2, "xxy"): (3, 1)}). Also FN and pre() for chat's calculator: cbrt, gcd, 5!, 5C2 (chat.py does trig in degrees).
from math import sqrt, floor, log10
try: from alg2 import more
except (ImportError, MemoryError): more = lambda m: None
def gcd(a, b):
    while b: a, b = b, a % b
    return abs(a)
def Q(n, d=1):  # n/d in lowest terms, bottom positive
    if not d: raise ZeroDivisionError
    g = gcd(n, d) * (1 if d > 0 else -1); return (n // g, d // g)
def qadd(a, b): return Q(a[0] * b[1] + b[0] * a[1], a[1] * b[1])
def qmul(a, b): return Q(a[0] * b[0], a[1] * b[1])
def qinv(a): return Q(a[1], a[0])
def qs(a): return str(a[0]) + ("/%d" % a[1] if a[1] > 1 else "")
def sf(v):  # v to 3 significant figures
    a, d = abs(v), 2
    while a and a < 100: a *= 10; d += 1
    while a >= 1000: a /= 10; d -= 1
    return ("%." + str(max(d - 2, 0)) + "f") % v
def rt(a): return qs(a) + (" (%s)" % sf(a[0] / a[1]) if a[1] > 1 else "")  # an answer, with its decimal if it's a fraction
def surd(n):  # n = s*s*k with k square-free: (s, k)
    s, i = 1, 2
    while i * i <= n:
        while n % (i * i) == 0: n //= i * i; s *= i
        i += 1
    return s, n
ONE = (1, "")
def C(q): return {ONE: q} if q[0] else {}
def padd(p, q, s=1):
    r = dict(p)
    for k in q:
        c = qadd(r.get(k, (0, 1)), (s * q[k][0], q[k][1]))
        if c[0]: r[k] = c
        elif k in r: del r[k]
    return r
def pmul(p, q):
    r = {}
    for (a, x), c in p.items():
        for (b, y), d in q.items():  # sqrt a * sqrt b = g * sqrt(a/g * b/g)
            g = gcd(a, b); r = padd(r, {(a // g * (b // g), "".join(sorted(x + y))): qmul(qmul(c, d), (g, 1))})
    return r
def pinv(p):  # 1/p for a number like 2, sqrt3 or 2+sqrt3 (times the conjugate 2-sqrt3); ValueError if it has letters
    L = [{k: p[k]} for k in p] or [1 / 0]
    if len(L) > 2 or [1 for k in p if k[1]]: raise ValueError
    c = padd(L[0], L[1], -1) if len(L) > 1 else p; d = pmul(p, c)
    if list(d) != [ONE]: raise ValueError
    return pmul(c, C(qinv(d[ONE])))
# ---- reading: 2x(x+1)^2, (3+sqrt2)/4, x**2, x2 (x^2)
def toks(s):
    T, i = [], 0
    while i < len(s):
        c, j = s[i], i + 1
        if c in "0123456789.":
            while j < len(s) and s[j] in "0123456789.": j += 1
        elif s[i:i + 4] in ("sqrt", "root"): j = i + 4
        elif c == " ": i = j; continue
        elif not c.isalpha() and c not in "+-*/^()": raise ValueError
        T.append(s[i:j]); i = j
    return T
def parse(s):
    T, i = toks(s), [0]
    def peek(): return T[i[0]] if i[0] < len(T) else ""
    def take(): i[0] += 1; return T[i[0] - 1]  # (IndexError past the end)
    def expr():
        p = term()
        while peek() in ("+", "-") and peek(): s = take(); p = padd(p, term(), 1 if s == "+" else -1)
        return p
    def term():
        p = unary()
        while peek() and peek() not in ("+", "-", ")"):  # 2x, 3(x+1), x/2: a number or bracket next to another multiplies
            t = peek()
            if t in ("*", "/"): take()
            q = unary(); p = pmul(p, pinv(q) if t == "/" else q)
        return p
    def unary():
        if peek() in ("-", "+") and peek(): s = take(); return pmul(C((-1 if s == "-" else 1, 1)), unary())
        return power()
    def power():
        p = atom()
        if T[i[0] - 1].isalpha() and len(T[i[0] - 1]) == 1 and peek()[:1].isdigit(): p = ppow(p, int(take()))  # x2 = x^2
        while peek() == "^":
            take(); n = unary(); e = n.get(ONE, (0, 1))
            if len(n) > (1 if n else 0) or e[1] != 1 or not 0 <= e[0] <= 20: raise ValueError
            p = ppow(p, e[0])
        return p
    def atom():
        t = take()
        if t == "(":
            p = expr(); return p if take() == ")" else [][1]
        if t in ("sqrt", "root"):  # sqrt(n/d) = sqrt(n*d)/d
            p = atom(); a = p.get(ONE, (0, 1))
            if len(p) > (1 if p else 0) or a[0] < 0: raise ValueError
            s, k = surd(a[0] * a[1]); return {(k, ""): Q(s, a[1])} if a[0] else {}
        if t[0] in "0123456789.":
            a = t.split(".") + [""]
            if len(a) > 3: raise ValueError
            return C(Q(int(a[0] + a[1]), 10 ** len(a[1])))
        if t.isalpha(): return {(1, t): (1, 1)}
        raise ValueError
    p = expr()
    if i[0] != len(T): raise ValueError
    return p
def ppow(p, n): return pmul(p, ppow(p, n - 1)) if n else C((1, 1))
# ---- writing: x^2+x-6, 4+2sqrt3, (5+sqrt13)/2
def mono(x):  # "xxy" -> x^2y
    s, i = "", 0
    while i < len(x):
        j = i
        while j < len(x) and x[j] == x[i]: j += 1
        s += x[i] + ("^%d" % (j - i) if j - i > 1 else ""); i = j
    return s
def order(p): return sorted(p, key=lambda k: (-len(k[1]), k[1], k[0]))  # highest powers first, surds after whole numbers
def show(p):
    if not p: return "0"
    D, s = 1, ""
    for c in p.values(): D = D * c[1] // gcd(D, c[1])
    for k in order(p):
        n = p[k][0] * D // p[k][1]; t = mono(k[1]) + ("sqrt%d" % k[0] if k[0] > 1 else "")
        s += ("-" if n < 0 else "+" if s else "") + (str(abs(n)) if abs(n) != 1 or not t else "") + t
    return s if D == 1 else s + "/%d" % D if len(p) == 1 else "(%s)/%d" % (s, D)
def value(p): return sum([c[0] / c[1] * sqrt(k[0]) for k, c in p.items()])
def num(v): return "%.10g" % v
# ---- polynomials in one letter
def coefs(p):  # (letter, [c0, c1, c2, ...]) for p in one letter with no surds; None otherwise
    v = "".join([k[1] for k in p])
    if [1 for k in p if k[0] > 1] or len(set(v)) > 1: return None
    v = v[:1] or "x"; return v, [p.get((1, v * i), (0, 1)) for i in range(max([len(k[1]) for k in p] + [0]) + 1)]
def ints(c):  # numbers c (last one leading) as (s, whole numbers with no common factor, leading positive) with c = s * them
    D, g = 1, 0
    for x in c: D = D * x[1] // gcd(D, x[1])
    N = [x[0] * D // x[1] for x in c]
    for n in N: g = gcd(g, n)
    g *= -1 if [n for n in N if n][-1] < 0 else 1; return Q(g, D), [n // g for n in N]
def divs(n):
    n, L, i = abs(n), [], 1
    while i * i <= n:
        if n % i == 0: L += [i, n // i]
        i += 1
    return L
def roots(a):  # rational roots (p, q) of whole-number coefficients a (lowest power first), and what's left over
    R = []
    while len(a) > 1 and a[0] == 0: R.append((0, 1)); a = a[1:]
    f = 1
    while f and len(a) > 1:
        f = 0
        for p in [d * s for d in divs(a[0]) for s in (1, -1)]:
            for q in divs(a[-1]):
                if gcd(p, q) == 1 and sum([a[i] * p ** i * q ** (len(a) - 1 - i) for i in range(len(a))]) == 0:
                    b, n = [0] * (len(a) - 1), len(a) - 1  # divide by (qx - p)
                    b[n - 1] = a[n] // q
                    for i in range(n - 1, 0, -1): b[i - 1] = (a[i] + p * b[i]) // q
                    R.append((p, q)); a, f = b, 1; break
            if f: break
    return R, a
def fac(p):  # p factorised, or None if it doesn't
    if [1 for k in p if k[0] > 1] or not p: return None
    K = order(p); m = ""
    for ch in sorted(set(K[0][1])):  # letters in every term
        m += ch * min([k[1].count(ch) for k in K])
    s, N = ints([p[k] for k in K][::-1]); q = {}
    for k, n in zip(K[::-1], N):
        x = k[1]
        for ch in m: x = x.replace(ch, "", 1)
        q[(1, x)] = (n, 1)
    F, c = [], coefs(q)
    if c and len(c[1]) > 2:
        R, a = roots(ints(c[1])[1]); v = c[0]
        for r in sorted(R, key=lambda r: (abs(r[0] / r[1]), -r[0])):
            f = "(" + show({(1, v): (r[1], 1), ONE: (-r[0], 1)}) + ")"
            if F and F[-1][0] == f: F[-1][1] += 1
            else: F.append([f, 1])
        F = [f + ("^%d" % n if n > 1 else "") for f, n in F]
        if len(a) > 1: F.append("(" + show(dict([((1, v * i), (a[i], 1)) for i in range(len(a)) if a[i]])) + ")")
    elif len(q) > 1: F = ["(" + show(q) + ")"]
    else: m += list(q)[0][1]
    f = show({(1, m): s}) if m or s[1] > 1 or abs(s[0]) > 1 else "-" if s[0] < 0 else ""
    if len(F) + (f not in ("", "-")) + len([x for x in F if x[-1] != ")"]) < 2: return None  # (x-3)^2 counts as two
    return f + "".join(F)
def solve1(p):  # ---- solving: p = 0, in one letter
    c = coefs(p)
    if not c: return None
    v, c = c; n = len(c) - 1
    if n < 1: return "That's true for every %s." % v if not p else "No %s makes that true." % v
    if n == 1: return "%s = %s" % (v, rt(qmul((-c[0][0], c[0][1]), qinv(c[1]))))
    a = ints(c)[1]; R, b = roots(a); X = []
    for r in sorted(R, key=lambda r: r[0] / r[1]): X += [] if Q(r[0], r[1]) in X else [Q(r[0], r[1])]
    if len(b) == 1: return (fac(p) or "") + " = 0\n" + " or ".join(["%s = %s" % (v, rt(x)) for x in X])
    if n > 2: return None
    C0, B, A = a; D = B * B - 4 * A * C0
    if D < 0: return "No real solutions: b^2-4ac = %d is negative." % D
    s, k = surd(D); g = gcd(gcd(B, s), 2 * A); b0, s0, d0 = -B // g, s // g, 2 * A // g
    t = ("%d " % b0 if b0 else "") + "+/- " + ("%d" % s0 if s0 > 1 else "") + "sqrt%d" % k
    t = t if d0 == 1 else "(%s)/%d" % (t, d0) if b0 else t + "/%d" % d0
    return "%s = %s\n%s = %s or %s" % (v, t, v, sf((-B - sqrt(D)) / (2 * A)), sf((-B + sqrt(D)) / (2 * A)))
def solve(e):  # an equation, or several with commas or "and" between
    P = []
    for q in e.replace(" and ", ",").split(","):
        if q.strip():
            l, r = (q + "=0").split("=")[:2]; P.append(padd(parse(l), parse(r), -1))
    if len(P) == 1: return solve1(P[0])
    V = sorted(set("".join([k[1] for p in P for k in p])))
    if len(V) != len(P) or [1 for p in P for k in p if k[0] > 1 or len(k[1]) > 1]: return "For simultaneous equations I need straight-line ones, as many as letters: solve 2x+y=7, x-y=2"
    n = len(V); M = [[p.get((1, v), (0, 1)) for v in V] + [qmul(p.get(ONE, (0, 1)), (-1, 1))] for p in P]
    for i in range(n):
        r = [j for j in range(i, n) if M[j][i][0]]
        if not r: return "Those equations don't have just one answer."
        M[i], M[r[0]] = M[r[0]], M[i]
        for j in range(n):
            if j != i and M[j][i][0]:
                f = qmul(M[j][i], qinv(M[i][i])); M[j] = [qadd(a, qmul(f, (-b[0], b[1]))) for a, b in zip(M[j], M[i])]
    return ", ".join(["%s = %s" % (V[i], rt(qmul(M[i][n], qinv(M[i][i])))) for i in range(n)])
def square(p):  # complete the square: a(x+h)^2+k
    c = coefs(p)
    if not c or len(c[1]) != 3: return "I can complete the square for x^2 ones, like: complete the square x^2+6x+5"
    v, (c0, b, a) = c; h = qmul(b, qinv(qmul(a, (2, 1)))); k = qadd(c0, qmul(qmul(b, h), (-1, 2))); s = ("" if a == (1, 1) else "-" if a == (-1, 1) else qs(a)) + ("(%s%s%s)^2" % (v, "+" if h[0] > 0 else "-", qs((abs(h[0]), h[1]))) if h[0] else v + "^2")
    s += ("+" + qs(k) if k[0] > 0 else qs(k) if k[0] else ""); return "= %s\nTurning point (%s, %s), a %s" % (s, qs((-h[0], h[1])), qs(k), "minimum" if a[0] > 0 else "maximum")
# ---- what chat.py calls
CMD = ("expand", "factorise", "factor", "solve", "complete the square", "simplify", "rationalise")
def rnd(m, f):  # round 3.14159 to 2 decimal places / to 3 sf / to the nearest 10; 0.75 as a fraction
    x, k, s = float(f[0]), int(float(f[1])) if len(f) > 1 else 0, "sig" in m or "s.f" in m or " sf" in m; n, z = "nearest" in m and k, -1 if f[0][0] == "-" else 1
    if "fraction" in m and "." in f[0]: a, b = f[0].split("."); t, d = int(a + b), 10 ** len(b); g = gcd(abs(t), d); return "%s = %d/%d" % (f[0], t // g, d // g)
    if "round" in m: d = 0 if n else k - 1 - int(floor(log10(abs(x)))) if s and x else k; v = z * (floor(abs(x) / k + .5) * k if n else floor(abs(x) * 10 ** d + .5 + 1e-9) / 10 ** d); return "= " + (("%." + str(d) + "f") % v if d > 0 else num(v))
def alg(m, calc=None, S=None):  # a reply for algebra like expand (x+3)(x-2), or None if it isn't algebra (calc, S: chat's calculator and its state)
    m = " " + m.lower().replace("**", "^").replace("\xd7", "*").replace("\xf7", "/").replace("?", "").replace("factorize", "factorise").replace("rationalize", "rationalise") + " "
    try:
        f = [t for t in m.split() if t.replace(".", "", 1).lstrip("-").isdigit()]; r = f and ("round" in m or "fraction" in m and "%" not in m) and rnd(m, f) or more(m); m = r if r and r[0] == " " else m
        if r and r[0] != " ": (S if S is not None and (" an expression" in r or r[:3] == "= (") else {})["x"] = r[2:] if r[0] == "=" else m.strip(); return r  # (S["x"]: the last expression, for "solve it")
        n, q = [int(t) for t in m.replace(",", " ").replace("(", " ").replace(")", " ").split() if t.isdigit()], m.replace(" and ", ",")
        m = " solve" + m if "=" in q.strip(" =") and not [c for c in CMD if c in m] and [c for c in q if c.isalpha()] and not [i for i in range(len(q)) if q[i] not in "0123456789.+-*/^()=, abcdefghijklmnopqrstuvwxyz" or q[i - 1:i + 1].isalpha()] else m
        for a, b in ((("hcf", "gcd", "highest common", "greatest common"), "HCF"), (("lcm", "lowest common", "least common"), "LCM")):
            if [x for x in a if x in m] and len(n) > 1 and min(n) > 0:
                g, l = n[0], n[0]
                for x in n[1:]: g, l = gcd(g, x), l * x // gcd(l, x)
                return "%s of %s = %d" % (b, " and ".join([str(x) for x in n]), g if b == "HCF" else l)
        for c in [c for c in CMD if c in m][:1]:
            e = (m[m.find(c) + len(c):].replace(":", " ") + " for ").split(" for ")[0].split()
            while e and e[0] in ("fully", "of", "the", "this", "out", "and", "simplify", "s", "it", "that", "answer", "again", "please"): e = e[1:]
            e = e or (S or {}).get("x", "").split()  # solve it, factorise that: the last expression
            if c == "solve": return solve(" ".join(e))
            p = parse(" ".join(e)); (S or {})["x"] = show(p)
            if c == "complete the square": return square(p)
            if c[:6] == "factor":
                n, d, F = p.get(ONE, (0, 1)), 2, []; x = n[0]
                if list(p) == [ONE] and n[1] == 1 and n[0] > 1:  # a number: its prime factors, like 360 = 2^3 x 3^2 x 5
                    while x > 1:
                        d, k = d if d * d <= x else x, 0
                        while x % d == 0: x //= d; k += 1
                        F += [str(d) + ("^%d" % k if k > 1 else "")] if k else []; d += 1
                    return "%d is prime." % n[0] if F == [str(n[0])] else "%d = %s" % (n[0], " x ".join(F))
                f = fac(p); (S or {})["x"] = f or show(p); return "= " + f if f else show(p) + " doesn't factorise."
            return "= " + show(p) + ("" if [1 for k in p if k[1]] or list(p) in ([ONE], []) else " = " + num(value(p)))
        for a in (" what is ", " calculate ", " work out ", " = "):
            if m.startswith(a): m = " " + m[len(a):]
        m = m.strip().strip("=").strip()
        p = {} if [c for c in m.replace("sqrt", "").replace("root", "") if c.isalpha() or c == "."] else parse(m)  # (whole numbers: chat's calculator)
        if p and (list(p) != [ONE] or p[ONE][1] > 1) and len(show(p)) < 40: (S or {})["ans"] = value(p); return "= " + show(p) + " = " + num(value(p))
    except ZeroDivisionError: return "Can't divide by zero!"
    except Exception: pass
    if not calc: return None  # (below: chat's calculator, with the functions in FN; for numbers like 5!, 5C2, sin 30, 4.5x10^4)
    s = (pre(m) or m).strip(); f = "standard form" in s
    for a in ("standard form", " in ", " as ", "write ", "convert "): s = s.replace(a, " ")
    v = calc(s)
    if not isinstance(v, (int, float)) or isinstance(v, bool): return v
    S["ans"] = v; a, n = abs(v), 0
    if isinstance(v, int) and a >= 10 ** 10: d = str(a); return "= %s%s.%sx10^%d" % ("-" if v < 0 else "", d[0], d[1:10].rstrip("0") or "0", len(d) - 1)
    if not f and (1e-4 <= a < 1e10 or not a): return "= " + num(v)
    while a >= 10: a /= 10; n += 1
    while a and a < 1: a *= 10; n -= 1
    return "= %s%sx10^%d" % ("-" if v < 0 else "", num(a), n)
def fa(n): return [][1] if n != int(n) or n < 0 else 1 if n < 2 else int(n) * fa(n - 1)  # n! ([][1]: an error, for Math ERROR)
def npr(n, r): return [][1] if r != int(r) or not 0 <= r <= n else fa(n) // fa(n - r)
FN = {"cbrt": lambda x: -(-x) ** (1 / 3) if x < 0 else x ** (1 / 3), "nroot": lambda n, x: -(-x) ** (1 / n) if x < 0 and n % 2 == 1 else x ** (1 / n), "logb": lambda b, x: log10(x) / log10(b),
      "int": int, "gcd": gcd, "hcf": gcd, "lcm": lambda a, b: a * b // gcd(a, b), "fact": fa, "npr": npr, "ncr": lambda n, r: npr(n, r) // fa(r)}
def pre(s):  # 5! -> fact(5), 5C2 -> ncr(5,2), 5P2 -> npr(5,2), for chat's calculator; None if neither is in s
    T, i = [], 0
    while i < len(s):
        j = i + 1
        if s[i].isalpha():
            while j < len(s) and s[j].isalpha(): j += 1
        elif s[i] in "0123456789.":
            while j < len(s) and s[j] in "0123456789.": j += 1
        T += [s[i:j]] if s[i] != " " else []; i = j
    def end(k, d):  # where the number, or bracket with its function name, starting at k (d=1) or ending at k (d=-1) ends
        if d > 0 and T[k].isalpha() and k + 1 < len(T) and T[k + 1] == "(": k += 1
        if T[k] in "()":
            n = 0
            while 1:
                n += (T[k] == "(") - (T[k] == ")")
                if not n: break
                k += d
        return k - (d < 0 and k > 0 and T[k - 1].isalpha())
    f = 0
    while 1:
        k = [k for k in range(len(T)) if T[k] in ("!", "c", "p", "ncr", "npr", "choose") and k and T[k - 1][-1] in "0123456789)" and (T[k] == "!" or k + 1 < len(T) and T[k + 1][0] in "0123456789(")]
        if not k: return " ".join(T) if f else None
        k, f = k[0], 1
        if T[k] == "!": a = end(k - 1, -1); T[a:k + 1] = ["fact("] + T[a:k] + [")"]
        else: a, b = end(k - 1, -1), end(k + 1, 1); T[a:b + 1] = ["npr(" if T[k] in ("p", "npr") else "ncr("] + T[a:k] + [","] + T[k + 1:b + 1] + [")"]
