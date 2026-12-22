# CALC CHAT's Spanish <-> English translator (calculator and PC). cat.py loads it only when a message asks to translate.
# The words are in es1.py to es4.py ("english=spanish;..."), read one file at a time to save memory.
ACC, PLAIN = "\xe1\xe9\xed\xf3\xfa\xfc\xf1\xbf\xa1\xc1\xc9\xcd\xd3\xda\xdc\xd1", "aeiouun?!aeiouun"
def plain(s):  # lower case, accents off: Futbol and futbol match (same length, so places in the text still line up)
    s = s.lower()
    for a, b in zip(ACC, PLAIN): s = s.replace(a, b) if a in s else s
    return s
ART = ("", "el ", "la ", "los ", "las ", "un ", "una ", "to ")
def look(Q):  # {(phrase, True if English): (english, spanish)} for the phrases in Q found in the word files
    R = {}
    for n in range(1, 5):
        try: O = __import__("es%d" % n).D
        except (ImportError, MemoryError): continue
        P = plain(O)
        for q in [q for q in Q if (q, 0) not in R or (q, 1) not in R]:
            i = P.find(q)
            while i > 0 and ((q, 0) not in R or (q, 1) not in R):
                if P[i + len(q)] in "?;=/" and [a for a in ART if P[i - len(a) - 1] in "?;=/" and P[i - len(a):i] == a]:
                    s = P.rfind(";", 0, i) + 1; k, v = O[s:P.find(";", i)].split("=")
                    if (q, i < s + len(k)) not in R: R[q, i < s + len(k)] = (k, v)
                i = P.find(q, i + 1)
        try: del __import__("sys").modules["es%d" % n]
        except Exception: pass
        O = P = None
    return R
def get(R, q, es):  # dogs -> dog, then perro -> perros
    f = R.get((q, es)) or (R.get((q[:-1], es)) if q[-1:] == "s" and " " not in q else None) or (R.get((fo(q), es)) if not es and fo(q) != q else None)
    return f if not f or (q, es) in R else (pl(f[0].split("/")[0], 0) if q[-1:] == "s" and f[1].split()[0] in ("el", "la", "un", "una") else f[0], pl(f[1].split("/")[0], 1))
def fo(q): return q[:-2] + "o" if q[-2:] == "as" and len(q) > 3 else q[:-1] + "o" if q[-1:] == "a" and len(q) > 3 and " " not in q else q  # bonita(s) -> bonito
def pl(t, es):  # el perro -> los perros, the dog -> the dogs
    x = t.split(); x[-1] += "es" if es and x[-1][-1] not in "aeiou" else "s"
    if len(x) > 1 and x[0] in ("el", "la", "un", "una", "a", "an"): x[0] = {"el": "los", "la": "las", "un": "unos", "una": "unas"}.get(x[0], "")
    return " ".join(x).strip()
GO = ("ir", "voy", "vas", "va", "vamos", "van", "fui", "fue", "fuimos", "vengo", "viene", "vienen", "llegar", "llego", "volver", "vuelvo", "bienvenido", "bienvenidos")
EST = ("at", "in", "on", "here", "there", "home", "near", "next", "far", "ill", "sick", "tired", "happy", "sad", "bored", "angry", "ready", "well", "fine", "ok", "busy", "nervous", "worried", "excited", "hungry", "cold", "hot",
       "dead", "alive", "married", "late", "sitting")  # i am at...: estoy, not soy
POS = ("un", "una", "a", "an", "mi", "tu", "su", "mis", "tus", "sus", "my", "your", "his", "her", "our", "their", "this", "that", "este", "esta", "ese", "esa")
AR = ("el", "la", "los", "las")
LK = ("like", "likes", "love", "loves", "hate", "hates", "play", "plays")  # me gusta el futbol: i like football (no "the")
SM = {"mi": "my", "tu": "your", "su": "his/her", "mis": "my", "tus": "your", "sus": "his/her", "es": "is", "son": "are", "esta": "is", "estan": "are", "los": "the", "las": "the"}  # after a word
PLV = ("somos", "son", "sois", "estamos", "est\xe1n", "est\xe1is")  # we/they are: tired -> cansados
def ing(b): return [b, b + "e", b[:-1]] if len(b) > 2 else []  # eating -> eat, making -> make, running -> run
def ger(t): return t[:-2] + ("ando" if t[-2:] == "ar" else "iendo") if t[-2:] in ("ar", "er", "ir") else t  # comer -> comiendo
def put(w, R, es):  # word by word (longest phrases first), [x] for words it doesn't know, numbers as they are; also how many it knew
    out, i, ok, Q, F = [], 0, 0, [0], [0]  # F: a she, so Spanish words go feminine
    while i < len(w):
        if w[i].isdigit() or not es and w[i] in ("a", "al") and i and w[i - 1] in GO:  # 2 stays 2; ir a la playa: go to the beach
            out.append("to the" if w[i] == "al" else "to" if w[i] == "a" else w[i]); i += 1; continue
        if not es and w[i] == "yo" and i + 1 < len(w): i += 1; continue  # yo soy: i am (soy says i already)
        if not es and w[i:i + 2] == ["a", "las"]: out.append("at"); i += 2; continue  # a las ocho: at eight
        F[0] = 0 if es and w[i] in ("of", "with", "in", "at", "to", "from", "for", "and") else F[0]
        if not es and w[i] in SM and (out or w[i][0] in "mtsl") and i + 1 < len(w) and not get(R, " ".join(w[i:i + 2]), 0): out.append(SM[w[i]].split("/")[0]); i += 1; ok += 1; continue
        for j in range(min(len(w), i + 5), i, -1):
            f = get(R, " ".join(w[i:j]), es)
            if f:
                o = f[es].split("/"); t = o[1] if es and len(o) > 1 and o[1][:3] == "est" and j < len(w) and (w[j] in EST or w[j][-3:] == "ing") else o[0]
                if es and F[0] and len(o) > 1 and o[1][-1] == "a" and o[0][-1] != "a": t = o[1]  # la profesora
                elif es and F[0] and " " not in t and t[-1] == "o" and out and out[-1] in PLV + ("es", "soy", "eres", "est\xe1", "estoy", "est\xe1s"): t = t[:-1] + "a"  # alta
                if not es and j > i + 1 and w[i] in ("el", "la", "los", "las") and (not out or out[-1].split()[-1] not in LK) and t.split()[0] != "the": t = "the " + t
                if out and out[-1].isdigit() and " " in t and t.split()[0] in ("el", "la", "los", "las", "un", "una", "the", "a"): t = t.split(" ", 1)[1]  # 2 dogs: 2 perros
                J = out.pop() if es and len(out) > 1 and " " in t and t.split()[0] in AR and out[-2] in POS + AR and " " not in out[-1] and out[-1] not in POS + AR else ""  # a big dog: un perro grande
                if out and " " in t and t.split()[0] in ("el", "la", "los", "las", "the") and out[-1] in ("el", "la", "los", "las", "the") + POS:
                    if out[-1] in ("mi", "tu", "su") and t.split()[0] in ("los", "las"): out[-1] += "s"
                    if out[-1] == "un" and t.split()[0] in ("la", "las"): out[-1] = "una"
                    t = t.split(" ", 1)[1] if out[-1] in POS else t; out.pop() if t.split()[0] in ("el", "la", "los", "las", "the") else 0
                if es and out and out[-1][:3] == "est" and w[i][-3:] == "ing": t = ger(t)  # estoy comiendo
                F[0] |= es and (o[0].split()[0] in ("la", "las", "una") or w[i] in ("she", "girl", "woman"))
                if es and out and out[-1] in PLV and " " not in t and t[-1] in "oa" and w[i] not in EST[:9]: t += "s"
                if not es and out and out[-1] in ("is", "am", "are") and f[1].split()[0] in ("el", "la") and " " not in t: t = "a " + t  # es profesora: is a teacher
                out.append(t.replace("\xbf", "").replace("?", "")); i, ok = j, ok + 1; Q[0] |= "?" in t
                if J: out.append(J[:-1] + "a" if J[-1] == "o" and o[0].split()[0] in ("la", "las") else J)
                break
        else:
            f = [x for x in ing(w[i][:-3]) if w[i][-3:] == "ing" and es and get(R, "to " + x, 1)]  # eating: to eat
            if f: t = get(R, "to " + f[0], 1)[1].split("/")[0]; out.append(ger(t) if out and out[-1][:3] == "est" else t); ok += 1
            elif out and out[-1].split()[-1] in ("llamo", "llama", "llamas", "is", "called", "am"): out.append(w[i][0].upper() + w[i][1:])  # names: Tom
            else: out.append("[" + w[i] + "]")
            i += 1
    t = (" " + " ".join(out) + " ").replace(" a el ", " al ").replace(" de el ", " del ").strip() if es else " ".join(out)
    return ("\xbf%s?" if Q[0] and es else "%s?" if Q[0] else "%s") % t, ok
def ask(m, to):  # m: the words to translate; to: "es", "en", "" (whichever fits) or "?" (only if it's a Spanish word)
    w = plain(m).replace("?", " ").replace("!", " ").split()
    if not w: return None
    Q = [" ".join(w[i:j]) for i in range(len(w)) for j in range(i + 1, min(len(w), i + 5) + 1)]
    R = look(Q + [x[:-1] for x in w if x[-1:] == "s"] + ["to " + b for x in w if x[-3:] == "ing" for b in ing(x[:-3])] + [fo(x) for x in w]); q = " ".join(w)
    d = " ".join(m.lower().replace("\xbf", " ").replace("\xa1", " ").replace("?", " ").replace("!", " ").split())  # as typed, accents and all
    if to == "?":  # "what does X mean": leave English words to the dictionary
        f = get(R, q, False); return "%s -> %s" % (d, f[0].replace("/", " / ")) if f and not get(R, q, True) else None
    for es in ((True,) if to == "es" else (False,) if to == "en" else (False, True)):
        f = get(R, q, es)
        if f: return "%s -> %s" % (d, " / ".join([("the " if not es and q.split()[0] in AR and x[:4] != "the " else "") + x for x in f[es].split("/")]))
    a, b = put(w, R, True), put(w, R, False)
    t = a if to == "es" or (to != "en" and a[1] > b[1]) else b
    return "%s -> %s" % (d, t[0]) if t[1] and len(w) > 1 else "Sorry, I don't know %s %s yet." % (d, "in English" if to == "en" else "in Spanish")
