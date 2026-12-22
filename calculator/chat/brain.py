# CALC CHAT's brain (calculator and PC): put this file next to chat.py and know.py. Calc Chat still runs without it.
# search(): finds the know.py topic that best fits a question, by scoring the words they share (rare words count most).
# babble(): a tiny next-word guesser. It writes by picking, again and again, a word that followed the last two words
# somewhere in know.py. Large language models write one word at a time too, but learn from billions of words, not a few thousand.
from math import log
from random import randint
try: from know import KB, FACTS, STORIES
except Exception: KB, FACTS, STORIES = (), (), ()
STOP = ("a an the of in on to for and or but about me you i my your it its is are was were be been am do does did can could would should will "
        "what who how why when where which there their they them this that these those has have had with by from at as than then so if "
        "tell explain please know give some any thing things called name mean means meant like into out up just get got make made use used "
        "one also very really more most much many he she his her him we us our not no yes ok hey hi say said far away long old big often").split()
VERB = "discover invent build built write wrote paint cause happen live eat need start begin end die born work create fly swim grow".split()  # never what it's about
PRON = ("it", "its", "they", "them", "he", "she", "his", "her", "him", "that", "this")
def stem(w):  # bones -> bone, studies -> study, invented -> invent, orbiting -> orbit
    if len(w) > 4 and w.endswith("ies"): return w[:-3] + "y"
    if len(w) > 5 and w.endswith("ing"): return w[:-3]
    if len(w) > 5 and w.endswith("ed"): return w[:-2]
    if len(w) > 3 and w[-1] == "s" and w[-2] not in "su": return w[:-1]
    return w
def clean(s):  # lower case, with punctuation turned into spaces so words can be found by their starts
    s = " " + s.lower() + " "
    for c in "/=~().,:;!?'\"-": s = s.replace(c, " ")
    return s
SUF = ("", "s", "es", "d", "ed", "ing", "er", "ers", "or", "ors", "est", "y", "ies", "ly", "al", "ion", "ions", "ation")
SYN = {"biggest": "largest", "big": "large", "bigger": "larger", "found": "discovered", "kids": "children"}
def has(s, x):  # is the word x (or x with an ending like s, ed or ing) in s? Short words only take s: car isn't caring
    i = s.find(" " + x)
    while i >= 0:
        j = i + 1 + len(x); t = s[j:s.find(" ", j)]
        if t in SUF and (len(x) > 3 or t in ("", "s")): return True
        i = s.find(" " + x, j)
    return False
def gcse(w):  # the GCSE dictionary (idx.py, bio.py, chem.py...), loaded only when asked; None if missing or out of memory
    try: return __import__("idx").find(" ".join(w))
    except Exception: return None
def search(w, last=None):  # w: the message's words; last: the entry talked about last, for "how big is it"
    g = gcse(w)
    if g: return g
    q, T = [], " " + " ".join(w) + " "
    for x in [x for x in w if x not in STOP]:
        x = stem(SYN.get(x, x))
        if x not in STOP and len(x) > 1 and x not in q: q.append(x)
    if not q and len(w) == 1 and (len(w[0]) > 1 or w[0] == "x") and w[0] not in PRON: q = [w[0]]  # one word on its own, like "mean": look it up anyway
    if last and [x for x in w if x in PRON]:
        for x in clean(last[:last.index("=")]).split()[:1]:
            if x not in q: q.append(x)
    if not q or not KB: return None
    hits, df, Q = [], [0] * len(q), range(len(q))  # hits: (entry, how each query word matched: 0 no, 1 in the answer, 2 in its topic names, bonus)
    for e in KB:
        k = e.index("=")
        key, body = clean(e[:k]), clean(e[k + 1:])
        h = [2 if has(key, x) else 1 if has(body, x) else 0 for x in q]
        if max(h): hits.append((e, h, max([len(a.split()) for a in e[1:k].split("/") if a and " " + a + " " in T] + [0])))
        for i in Q: df[i] += 1 if h[i] else 0
    n, best, top, ok = len(KB) + 1.0, None, 0, 0
    W = [log(n / d) if d else 1.5 * log(n) for d in df]  # rare words matter more; words I've never seen most of all
    R = max([W[i] for i in Q if df[i] and q[i] not in VERB] + [0]) - 0.01  # the rarest word I know must be in the answer: it's usually what the question is about
    for e, h, b in hits:
        m = [i for i in Q if h[i]]
        if max([W[i] for i in m] + [0]) < R or len(m) < 2 and h[m[0]] < 2 and not b: continue  # (one word, not in a topic name: too weak)
        sc = sum([W[i] * (2 if h[i] == 2 else 1) for i in m])
        if sc + 3 * b > top: best, top, ok, H = e, sc + 3 * b, sc + (99 if b and min(df) else 0), h  # a topic named, and no unknown words: OK
    if not best or ok <= 0.55 * sum(W) or ok <= 4: return None
    k = best.index("="); a = best[k + 1:].split("~")
    Q = [i for i in Q if H[i] < 2]  # (words that aren't the topic's name: they say which part is wanted)
    if len(a) > 1 and sum([W[i] for i in Q if has(clean(a[1]), q[i])]) > sum([W[i] for i in Q if has(clean(a[0]), q[i])]):
        return best[:k + 1] + a[1] + "~" + a[0]  # the answer is in the "more" part: say that first
    return best
# ---- the next-word guesser
def follows(ctx):  # every word that follows ctx (some words) in what I know, as {word: times seen}
    out = {}
    for k in (" " + ctx + " ", "=" + ctx + " "):  # (= : at the start of a topic's answer)
        for L in (KB, FACTS, STORIES):
            for e in L:
                i = e.find(k)
                while i >= 0:
                    j = i + len(k); m = e.find(" ", j); x = e[j:] if m < 0 else e[j:m]
                    if "~" in x: x = x[:x.index("~")]
                    if x: out[x] = out.get(x, 0) + 1
                    i = e.find(k, i + 1)
    return out
def choose(d):  # a random word from {word: times seen}, the more often seen the likelier
    r = randint(1, sum(d.values()))
    for x in d:
        r -= d[x]
        if r <= 0: return x
def guess(ws):  # what can follow these words: the last two if they were seen together, else just the last one
    for i in (2, 1):
        if len(ws) < i: continue
        c = ws[-i:]
        for t in (c, c[:1] + [x[:1].upper() + x[1:] for x in c[1:]], [x[:1].upper() + x[1:] for x in c]):  # the sun, the Sun, The Sun
            t = " ".join(t)
            d = follows(t)
            if d: return d, t
    return {}, ""
def write(ws, most=30):  # keep adding guessed words until a sentence ends
    ws = list(ws)
    while len(ws) < most:
        d, t = guess(ws)
        if len(d) < 2 and len(ws) > 1 and randint(0, 1):  # only one choice: sometimes look at just the last word, to mix things up
            d1 = follows(ws[-1])
            if d1: d = d1
        if not d: break
        x = choose(d); ws.append(x)
        if x[-1] in ".!?" and len(ws) > 6: break
    s = " ".join(ws)
    return s[:1].upper() + s[1:] + ("" if s[-1] in ".!?" else "...")
def babble(r, w):  # babble (about x), continue <words>, next word <words>; None for anything else
    T = " ".join(w)
    for a in ("babble about", "babble", "ramble about", "ramble", "make something up about", "make something up"):
        if T == a or T.startswith(a + " "):
            t = [x for x in T[len(a):].split() if x not in ("a", "an", "the")]
            if not t:
                e = KB[randint(0, len(KB) - 1)] if KB else "=The"
                t = e[e.index("=") + 1:].split()[:2]
            if not guess(t[-1:])[0]: return "I've never seen the word %s, so I can't babble about it. Try babble about space." % t[-1]
            return write(t[-1:] if len(t) > 1 and not guess(t)[0] else t) + "\n(Made up by guessing one word at a time, so it may be wrong!)"
    for a in ("continue", "finish", "next word after", "next word", "predict"):
        if T.startswith(a + " "):
            t = T[len(a) + 1:].split()
            d, c = guess(t)
            if not d: return "I've never seen %s, so I can't guess what comes next." % t[-1]
            if a in ("continue", "finish"): return write(t)
            D = {}
            for x in d: y = x.strip(".,;:()!?").lower() or x; D[y] = D.get(y, 0) + d[x]
            L = sorted(D.items(), key=lambda x: -x[1])[:5]; n = sum(D.values())
            return "After '%s' I've seen: " % c.lower() + ", ".join(["%s %d%%" % (x, round(100.0 * v / n)) for x, v in L]) + ". Say continue %s to write on." % " ".join(t)
    return None
