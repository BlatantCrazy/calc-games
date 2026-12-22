# CHESS rules and CPU, used by chess.py (calculator) and chess_pc.py (PC): keep it next to them
from random import randint
ST, DG, KN = ((1, 0), (-1, 0), (0, 1), (0, -1)), ((1, 1), (1, -1), (-1, 1), (-1, -1)), ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
VAL, NAME, BACKROW = (0, 100, 320, 330, 500, 900, 0), "  NBRQK", (4, 2, 3, 5, 6, 3, 2, 4)
CEN = [int((3.5 - max(abs(i // 8 - 3.5), abs(i % 8 - 3.5))) * 8) for i in range(64)]  # centre bonus
PS = [[(VAL[abs(p)] + CEN[i] * (abs(p) < 4) + (6 - i // 8 if p > 0 else i // 8 - 1) * 6 * (abs(p) == 1))
       * (1 if p > 0 else -1) for i in range(64)] for p in list(range(7)) + list(range(-6, 0))]  # worth where; PS[-1]: black pawn
KIL, LK = [None] * 9, {1: (0, 0, 9, ()), -1: (0, 0, 9, ())}  # moves that cut the search off last time, by depth and at depth 1 by side
# position: (board: 64 squares from top left, white 1-6 (pawn..king), black -1..-6; side 1/-1; en passant; castling bits)
def start(): return [-p for p in BACKROW] + [-1] * 8 + [0] * 32 + [1] * 8 + list(BACKROW), 1, -1, 15
RAY = [[[tuple(q + (i * 8 + j) * n for n in range(1, 8 if 2 < p < 6 else 2) if 0 <= q // 8 + i * n < 8 and 0 <= q % 8 + j * n < 8)
         for i, j in ((), (), KN, DG, ST, DG + ST, DG + ST)[p]] for q in range(64)] for p in range(7)]  # squares p on q reaches, by ray
CRM = [{60: 3, 56: 2, 63: 1, 4: 12, 0: 8, 7: 4}.get(q, 0) for q in range(64)]  # castling lost if q moves
def att(b, q, s):  # is square q attacked by side s?
    for p in (2, 3, 4):
        for r in RAY[p][q]:
            for t in r:
                x = b[t] * s
                if x:
                    if x == p or p > 2 and (x == 5 or x == 6 and t == r[0]): return True
                    break
    return 0 <= q + 8 * s < 64 and (q % 8 > 0 and b[q + 8 * s - 1] == s or q % 8 < 7 and b[q + 8 * s + 1] == s)
def gen(b, s, ep, cr, o=0, RAY=RAY):  # moves, some may leave the king in check; o: lists by the piece taken
    out = []; o = o or [out] * 7
    for f in range(64):
        p = b[f] * s
        if p == 1:
            t = f - 8 * s
            for u in [t] * (not b[t]) + [t + j for j in (-1, 1) if 0 <= f % 8 + j < 8 and (b[t + j] * s < 0 or t + j == ep)]:
                o[-b[u] * s] += [(f, u, 5), (f, u, 4), (f, u, 3), (f, u, 2)] if u < 8 or u > 55 else [(f, u, 7 * (u == ep))]
            if f // 8 == (6 if s > 0 else 1) and not b[t] and not b[t - 8 * s]: o[0].append((f, t - 8 * s, 0))
        elif p > 1:
            for r in RAY[p][f]:
                for t in r:
                    q = b[t] * s
                    if q <= 0: o[-q].append((f, t, 0))
                    if q: break
    o[0] += castles(b, s, cr); return out
def castles(b, s, cr):  # castling moves
    k, cr = 60 if s > 0 else 4, cr >> (0 if s > 0 else 2)
    return [(k, k + 2 * d, 8) for bit, d, n in ((1, 1, 3), (2, -1, 4)) if cr & bit and b[k] == 6 * s and b[k + n * d] == 4 * s
            and not any(b[k + i * d] for i in range(1, n)) and not any(att(b, k + i * d, -s) for i in range(3))]
def make(st, m):  # move: (from, to, flag 2-5: promote, 7: en passant, 8: castle)
    (b, s, ep, cr), (f, t, k) = st, m; b, p = b[:], b[f]; b[t], b[f] = k * s if 1 < k < 6 else p, 0
    if k == 7: b[t + 8 * s] = 0
    if k == 8: b[(f + t) // 2], b[t + 1 if t > f else t - 2] = b[t + 1 if t > f else t - 2], 0
    return b, -s, (f + t) // 2 if abs(p) == 1 and abs(t - f) == 16 else -1, cr & ~(CRM[f] + CRM[t])
def check(b, s): return att(b, b.index(6 * s), -s)
def legal(st): return [m for m in gen(*st) if not check(make(st, m)[0], st[1])]
def score(b): return sum(PS[b[i]][i] for i in range(64))  # for white
QM = max(max(D) - min(D) for D in [[s * (PS[s * p][i] - PS[0][i]) for i in range(64)] for p in range(1, 7) for s in (1, -1)])
def leaf(b, s, ep, cr, sc, al, be, PS=PS, RAY=RAY, LK=LK):  # depth 1: the best score one move reaches, found without move lists
    k = b.index(-6 * s) + 8 * s  # taking the king ends it: by a pawn here, by the others while looking at their moves
    if 0 <= k < 64 and (k % 8 > 0 and b[k - 1] == s or k % 8 < 7 and b[k + 1] == s): return 99999
    v0, Z = sc * s, PS[0]; q = v0 + QM > al  # q: can a move that takes nothing beat al? if not, look at captures only
    f, t, c, w = LK[s]  # first try the last cut: (from, to, piece, squares between)
    if b[f] == c and b[t] * s <= 0 and not [1 for x in w if b[x]] and v0 + s * (Z[f] - PS[c][f] + PS[c][t] - PS[b[t]][t]) >= be: return be
    for f in range(64):
        c = b[f]; p = c * s
        if p < 1: continue
        if p == 1:  # a pawn reaching the end does best as a queen
            t = f - 8 * s; e = t < 8 or t > 55; u = [t + j for j in (-1, 1) if 0 <= f % 8 + j < 8 and (b[t + j] * s < 0 or t + j == ep)]
            if (q or e) and not b[t]: u += [t] + [t - 8 * s] * (q and f // 8 == (6 if s > 0 else 1) and not b[t - 8 * s])
        else:
            u = []
            for r in RAY[p][f]:
                for t in r:
                    x = b[t] * s
                    if x > 0: break
                    if x == -6: return 99999
                    if x or q: u.append(t)
                    if x: break
        P, g = PS[5 * s] if p == 1 and e else PS[c], v0 + s * (Z[f] - PS[c][f])  # (empty squares have a value too)
        for t in u:
            v = g + s * (P[t] - PS[b[t]][t] + (Z[t + 8 * s] - PS[-s][t + 8 * s] if p == 1 and t == ep else 0))
            if v >= be: LK[s] = (f, t, c, [r[:r.index(t)] for r in RAY[p][f] if t in r][0]) if p > 1 else LK[s]; return v  # (al < be holds)
            if v > al: al = v
    return al if not cr & (3 if s > 0 else 12) else max([al] + [s * score(make((b, s, ep, cr), m)[0]) for m in castles(b, s, cr)])
def search(b, s, ep, cr, sc, d, al, be, PS=PS, LK=LK, CRM=CRM):  # negamax with alpha-beta; sc: score(b), kept up to date move by move
    if d < 2: return leaf(b, s, ep, cr, sc, al, be)
    o, z, live = [[], [], [], [], [], [], []], PS[0], 0; gen(b, s, ep, cr, o)  # live: a move that doesn't lose the king
    if o[6]: return 99999  # taking the king ends it
    if KIL[d] in o[0]: o[0].remove(KIL[d]); o[0].insert(0, KIL[d])  # killer: the quiet move that last cut off at this depth
    for i in (5, 4, 3, 2, 1, 0):  # take big pieces first
        for f, t, k in o[i]:
            if k > 6: n = make((b, s, ep, cr), (f, t, k)); v = -search(*n + (score(n[0]), d - 1, -be, -al))  # en passant, castling: rare, on a copy
            else:  # make the move on b, look further, take it back
                p, x = b[f], b[t]; n = k * s if 1 < k < 6 else p; v = sc + z[f] - PS[p][f] + PS[n][t] - PS[x][t]; b[f], b[t] = 0, n; F, T, C, w = LK[-s]
                v = al if d == 2 and b[F] == C and b[T] * s >= 0 and not [1 for q in w if b[q]] and s * (v + z[F] - PS[C][F] + PS[C][T] - PS[b[T]][T]) <= al else \
                    -search(b, -s, (f + t) // 2 if p == s and (t - f) * s == -16 else -1, cr & ~(CRM[f] + CRM[t]), v, d - 1, -be, -al); b[f], b[t] = p, x  # (al: leaf's first test, done here: a call costs)
            if v > -99999: live = 1
            if v > al: al = v
            if al >= be: KIL[d] = (f, t, k) if i == 0 else KIL[d]; return al
    return al if live or check(b, s) or legal((b, s, ep, cr)) else min(max(al, 0), be)  # no legal move and not in check: stalemate, a draw
def cpu(st, lvl):  # level 0-2: how far it looks ahead and how random it is
    L, noise, s = legal(st), (60, 15, 0)[lvl], st[1]; R, best, bi = [randint(0, noise) for m in L], -10 ** 6, 0  # R: each move's noise
    N = [(n + (score(n[0]),), i) for n, i in [(make(st, L[i]), i) for i in range(len(L))]]; N.sort(key=lambda a: -s * a[0][4] - R[a[1]])
    for n, i in N:  # likely best first; a move needs its exact value only if it could beat the best so far (ties: first in L wins)
        r = R[i]; v = -search(*n + (lvl + 1, -10 ** 6, r - best + (i < bi))) + r
        if v > best or v == best and i < bi: best, bi = v, i
    M = [m for m in L if best > 90000 and not legal(make(st, m)) and check(make(st, m)[0], -s)]  # a mate seen: mate now, not later
    return (M + [L[bi]])[0]
