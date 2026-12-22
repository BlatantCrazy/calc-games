# CALC CHAT's extra maths (calculator and PC): put it next to alg.py, which asks more() first. Percentages, mod, factors,
# roots in words, areas and volumes, 1e5, mixed numbers (3 1/2), two-letter difference of two squares, Syntax ERROR, and
# derivatives and integrals of polynomials (calc_d).
from math import sqrt, pi
def isn(t): return t.replace(".", "", 1).lstrip("-").isdigit()
def fr(t):  # "0.125" or "3/4" -> (top, bottom), exact
    if "/" in t: a, b = t.split("/", 1); return int(a), int(b)
    a, b = (t.split(".") + [""])[:2]; return int(a + b), 10 ** len(b)
def low(n, d):
    a, b = abs(n), abs(d)
    while b: a, b = b, a % b
    return (n // a, d // a) if a else (n, d)
def fs(n, d): n, d = low(n, d); return str(n) if d == 1 else "%d/%d" % (n, d)
def sq(n):  # whole square root of n, or None
    r = int(sqrt(n) + 0.5); return r if r * r == n else None
def dos(t):  # 4x^2-9y^2 -> (2x-3y)(2x+3y)
    if t.count("-") != 1 or t[0] == "-" or "+" in t: return None
    P = []
    for s in t.split("-"):
        i = 0
        while i < len(s) and s[i].isdigit(): i += 1
        k, v = int(s[:i] or 1), s[i:]
        if len(v) != 3 or not v[0].isalpha() or v[1:] != "^2" or not sq(k): return None
        P.append(("" if sq(k) == 1 else str(sq(k))) + v[0])
    return "= (%s-%s)(%s+%s)" % (P[0], P[1], P[0], P[1])
SH = (("circle", "r"), ("sphere", "r"), ("cylinder", "rh"), ("cone", "rh"), ("cube", "a"), ("square", "a"), ("rectangle", "ab"), ("triangle", "bh"), ("cuboid", "abc"), ("trapezium", "abh"))
def shape(m, n):  # area of a circle with radius 5, volume of a cylinder radius 2 height 5, area of a rectangle 3 by 4
    s = [x for x in SH if x[0] in m]
    if not s or not n: return None
    s, v = s[0][0], n + [n[-1]] * 3; r = v[0] / 2 if "diameter" in m else v[0]
    if "circumference" in m or "perimeter" in m and s == "circle": return "C = 2 pi r = %s" % g(2 * pi * r)
    if "perimeter" in m: return "P = %s" % g(4 * v[0] if s == "square" else 2 * (v[0] + v[1]) if s == "rectangle" else sum(n))
    if "surface" in m: return "A = %s" % g(4 * pi * r * r if s == "sphere" else 2 * pi * r * (r + v[1]) if s == "cylinder" else 6 * v[0] ** 2 if s == "cube" else 0)
    if "volume" in m:
        f = {"sphere": 4 / 3 * pi * r ** 3, "cylinder": pi * r * r * v[1], "cone": pi * r * r * v[1] / 3, "cube": v[0] ** 3, "cuboid": v[0] * v[1] * v[2]}
        return "V = %s" % g(f[s]) if s in f else None
    f = {"circle": pi * r * r, "square": v[0] ** 2, "rectangle": v[0] * v[1], "triangle": v[0] * v[1] / 2, "trapezium": (v[0] + v[1]) / 2 * v[2]}
    return "A = %s" % g(f[s]) if s in f else None
def g(v): return str(int(v)) if v == int(v) and abs(v) < 1e15 else "%.10g" % v
def calc_d(w):  # differentiate / integrate a polynomial: "derivative of x^3+2x", "integrate 3x^2 dx", "integrate x^2 from 0 to 3"
    k = [i for i in range(len(w)) if w[i] in ("differentiate", "derivative", "integrate", "integral") or len(w[i]) == 4 and w[i][:3] == "d/d"]
    if not k: return None
    from alg import parse, show, padd, Q
    i = k[0]; d, e, lim = w[i] not in ("integrate", "integral"), [], None
    for t in w[i + 1:]:
        if t in ("with", "wrt"): break
        if t not in ("of", "the", "dx", "please", "for", "me"): e.append(t)
    if "from" in e and "to" in e and e.index("to") == e.index("from") + 2 and isn(e[e.index("from") + 1]) and len(e) > e.index("to") + 1 and isn(e[e.index("to") + 1]):
        j = e.index("from"); lim = (float(e[j + 1]), float(e[j + 3])); e = e[:j] + e[j + 4:]
    try: p = parse(" ".join(e))
    except Exception: return None
    L = "".join([x[1] for x in p]); v = "x" if "x" in L or not L else L[0]
    for j in range(len(w) - 1):  # with respect to y, wrt y, d/dy
        if w[j] in ("to", "wrt") and w[j + 1].isalpha() and len(w[j + 1]) == 1 and j > i: v = w[j + 1]
    if w[i][:3] == "d/d": v = w[i][3]
    r = {}
    for q in p:
        sk, l, c = q[0], q[1], p[q]; n = l.count(v)
        if d: r = padd(r, {(sk, l.replace(v, "", 1)): Q(c[0] * n, c[1])}) if n else r
        else: j = len([x for x in l if x < v]); r = padd(r, {(sk, l[:j] + v + l[j:]): Q(c[0], c[1] * (n + 1))})
    if d: return "d/d%s (%s) = %s" % (v, show(p), show(r))
    if not lim: return "Integral of %s = %s + c" % (show(p), show(r))
    if [1 for x in r if x[1].replace(v, "")]: return None
    F = [sum([r[q][0] / r[q][1] * sqrt(q[0]) * a ** len(q[1]) for q in r]) for a in lim]
    return "Integral of %s from %s to %s = %s" % (show(p), g(lim[0]), g(lim[1]), g(round(F[1] - F[0], 10)))
def more(m, calc=None, num=None):  # a reply; or m rewritten (starting with a space) for alg.py to carry on with; or None
    w = m.replace("%", " % ").replace("?", " ").split(); n = [float(t) for t in w if isn(t)]
    r = calc_d(w)
    if r: return r
    s = m.strip()
    if s and not [c for c in s if c not in "0123456789.+-*/^() "] and [c for c in s if c.isdigit()]:
        if s.count("(") != s.count(")") or s[-1] in "+-*/^." or s[0] in "*/^": return "Syntax ERROR: check the brackets and signs."
    if "mod" in w and len(n) == 2 and n[1]: return "%s mod %s = %s" % (g(n[0]), g(n[1]), g(n[0] % n[1]))
    for a, k in (("increase", 1), ("decrease", -1)):
        if a in w and "%" in w and len(n) == 2: return "= %s" % g(n[0] * (1 + k * n[1] / 100))
    if "percentage" in m or "percent" in w:
        t = [x for x in w if isn(x) or "/" in x and isn(x.split("/")[0]) and isn(x.split("/", 1)[1])]
        if t and t[0] != "0": a, b = fr(t[0]); return "%s = %s%%" % (t[0], g(100 * a / b))
    if "fraction" in m and "%" in w and n: a, b = fr([t for t in w if isn(t)][0]); return "%s%% = %s" % (g(n[0]), fs(a, b * 100))
    if ("factors" in w or "factor" in w and "of" in w) and "prime" not in w and len(n) == 1 and n[0] == int(n[0]) and 0 < n[0] < 1e7:
        k = int(n[0]); f = [d for d in range(1, int(sqrt(k)) + 1) if k % d == 0]; f += [k // d for d in f[::-1] if d * d != k]
        return "Factors of %d: %s" % (k, ", ".join([str(d) for d in f]))
    if "cube root" in m and len(n) == 1: v = abs(n[0]) ** (1 / 3); v = round(v) if abs(round(v) ** 3 - abs(n[0])) < 1e-9 else v; return "= %s" % g(-v if n[0] < 0 else v)
    if "area" in w or "volume" in w or "circumference" in w or "perimeter" in w: r = shape(m, n); return r
    if w and w[0] in ("factorise", "factorize", "factor") and len(w) == 2: r = dos(w[1]); return r
    if len(w) == 1 and "^" in s and "=" not in s and [c for c in s if c.isalpha()] and not [i for i in range(len(s) - 1) if s[i].isalpha() and s[i + 1].isalpha() or s[i] == "x" and i and s[i - 1].isdigit() and s[i + 1].isdigit()] and not [c for c in s if c not in "0123456789.+-*/^()abcdefghijklmnopqrstuvwxyz"]:
        return "%s is an expression. Try: expand %s, factorise %s, or solve %s=0" % (s, s, s, s)
    t, o = m.split(" "), []  # 1e5 -> 1x10^5; 3 1/2 -> (3+1/2)
    for i in range(len(t)):
        x = t[i]
        if "e" in x and x.count("e") == 1 and isn(x.split("e")[0]) and x.split("e")[1].lstrip("-+").isdigit() and x.split("e")[0]: x = "(%s*10^(%s))" % tuple(x.split("e"))
        if o and o[-1].isdigit() and "/" in x and isn(x.split("/")[0]) and isn(x.split("/")[1]): o[-1] = "(" + o[-1]; x = "+" + x + ")"
        o.append(x)
    o = " ".join(o)
    return o if o != m else None
