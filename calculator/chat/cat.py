# CALC CHAT's CATALOG, typing shortcuts and the door to the translator (calculator and PC). chat.py runs every message
# through pre() first. catalog (or cat menu) shows a menu of characters to pick; n~ a' e' i' o' u' u: ?? !! type accents.
ACC = "\xe1\xe9\xed\xf3\xfa\xfc\xf1\xbf\xa1\xc1\xc9\xcd\xd3\xda\xdc\xd1"  # a e i o u acute, u with dots, n with a tilde, upside-down ? !, then capitals
KEYS = ("a'", "e'", "i'", "o'", "u'", "u:", "n~", "??", "!!", "A'", "E'", "I'", "O'", "U'", "U:", "N~")
CAT = (("Accents", list(ACC)),
       ("Functions", "sqrt( cbrt( nroot( ^ logb( pi sin( cos( tan( asin( acos( atan( log( ln( exp( abs( ! nPr nCr gcd( lcm( Ans".split()),
       ("Symbols", "\xd7 \xf7 \xb1 \xb0 + - * / = < > ( ) [ ] % , : ; # & @ $ ~ |".split()))
S = [None, ""]  # the catalog section open (None: closed, 0: its menu), and the item picked for the next message
def keys(m):  # n~ -> n with a tilde, a' -> a with an accent, ??que -> upside-down ? que; not in English like you're or o'clock
    for k, c in zip(KEYS, ACC):
        i = m.find(k)
        while i >= 0:
            n = m[i + 2:i + 7].lower(); a = n[:1].isalpha()
            if (a if k[1] in "?!:" else not (n[:5] == "clock" or [x for x in ("re", "ll", "ve", "d", "s", "t", "m") if n.startswith(x) and not n[len(x):len(x) + 1].isalpha()])):
                m = m[:i] + c + m[i + 2:]
            i = m.find(k, i + 1)
    return m
def show(n):  # the menu, or the items of section n
    if not n: return "CATALOG: 1 Accents, 2 Functions, 3 Symbols. Type a number (0 to leave)."
    return CAT[n - 1][0] + ": " + " ".join(["%d:%s" % (i + 1, CAT[n - 1][1][i]) for i in range(len(CAT[n - 1][1]))]) + ". Type a number (0 back)."
TO = ((" in spanish", "es"), (" into spanish", "es"), (" to spanish", "es"), (" in english", "en"), (" into english", "en"), (" to english", "en"))
PRE = ("translate", "how do you say", "how do i say", "how would you say", "what is the spanish word for", "what is the english word for", "what is the spanish for",
       "what is the english for", "whats the spanish for", "whats the english for", "the spanish for", "the english for", "spanish word for", "english word for",
       "spanish for", "english for", "what is", "whats", "say", "the word", "please")
SP = "quiero vamos voy tengo tienes tiene soy eres estoy esta es son el la los las que mi mis y en por para con una un me gusta hay muy pero del al yo tu ella hace no donde".split()
HI = "hola adios gracias buenos dias buenas noches buenas tardes hasta luego por favor de nada lo siento perdon vale claro".split()
EN = "the is i you to and of what how it my are on for with this that do was be can have".split()
def es(t): w = t.split(); return (len(w) > 1 and len([x for x in w if x in SP]) > len(w) // 3 or t in HI) and not [x for x in w if x in EN]  # Spanish typed without "translate"
def ask(m):  # a translation, if m asks for one
    t = " ".join("".join([c if c.isalpha() or c.isdigit() or c in " ?!" + ACC else " " if c in ".,;:-" else "" for c in m.lower()]).split()).strip("?!")
    to = "es" if "spanish for " in t else "en" if "english for " in t else ""
    t = t.replace(" from spanish", "").replace(" from english", "")
    for a, b in TO:
        if t.endswith(a): t, to = t[:-len(a)], b
    if t.startswith("what does ") and t.endswith(" mean") and not to: t, to = t[10:-5], "?"
    elif not (to or t.startswith("translate ")) and not es(t): return None
    to = to or ("en" if es(t) and not t.startswith("translate ") else "")
    for a in PRE:
        if t.startswith(a + " "): t = t[len(a) + 1:]
    try: return __import__("tr").ask(t, to)
    except (ImportError, MemoryError): return "I need tr.py and es1.py to es4.py to translate (or more free memory)."
def pre(m):  # (the message with shortcuts and any catalog pick put in, a reply if the catalog or translator answered)
    m = keys(m); s = m.strip()
    if S[0] is not None:
        if s in ("", "0"): S[0] = None if not S[0] else 0; return m, show(0) if S[0] == 0 else "Catalog closed."
        if s.isdigit() and not S[0] and int(s) <= len(CAT): S[0] = int(s); return m, show(S[0])
        if s.isdigit() and S[0] and 0 < int(s) <= len(CAT[S[0] - 1][1]):
            S[1] = CAT[S[0] - 1][1][int(s) - 1]; S[0] = None; return m, "Picked %s. Type _ where it goes." % S[1]
        S[0] = None
    if s.lower() in ("catalog", "catalogue", "cat menu", "catalog menu"): S[0] = 0; return m, show(0)
    if S[1]: m = m.replace("_", S[1], 1) if "_" in m else m.rstrip() + ("" if len(S[1]) == 1 else " ") + S[1]; S[1] = ""; m += ")" * (m.count("(") - m.count(")"))
    return m, ask(m)
