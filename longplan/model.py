"""A small football model for the "what if" films: 22 men, one ball, steps of 0.2 seconds. It is our own model with our own
assumptions, not a forecast. Two equal sides unless a strength is given. Results used in the films are written to
longplan/sim/*.json by `python3 longplan/model.py <name>`, so the films never need numba.

law: 1 = offside as today, 0 = no offside.  hang[t] = metres from the goal where the two strikers of side t wait (no offside only,
-1 = they play as usual).  mark[t] = defenders of side t who stay with the waiting strikers.  old = 1: the goalkeeper may pick up
a back-pass.  waste[t] = minute from which side t wastes time when it is in front.  fin, tac = finishing and defending strength."""
import json, os, sys
import numpy as np
from numba import njit

DT = 0.2
BX = np.array([-50.0, 0, 0, 0, 0, 14, 14, 14, 14, 30, 30])  # goalkeeper, 4 defenders, 4 midfielders, 2 strikers (numbers 1, 2 5 4 3, 7 6 8 11, 9 10)
BY = np.array([0.0, -21, -7, 7, 21, -23, -8, 8, 23, -8, 8])


@njit(cache=True)
def second(x, s, on):  # the line for the attack of side s: second last man of the other side
    a, b = -99.0, -99.0
    for i in range(11):
        k = (11 if s == 0 else 0) + i
        if not on[k]:
            continue
        v = x[k] if s == 0 else -x[k]
        if v > a:
            a, b = v, a
        elif v > b:
            b = v
    return b


@njit(cache=True)
def play(seed, law, hang, mark, old, waste, fin, tac, men, mins, score0, sudden, tired, T0, T1, out, goals, st, t_start):
    np.random.seed(seed)
    n = int(mins * 60 / 0.2)
    x, y = np.zeros(22), np.zeros(22)
    on = np.ones(22, np.int64)
    for s in range(2):
        for j in range(11 - men[s]):
            on[s * 11 + 9 - j] = 0  # the first man to go is a striker
    for i in range(22):
        s = 1 if i < 11 else -1
        x[i], y[i] = s * (BX[i % 11] - 22 if i % 11 else -50), s * BY[i % 11]
    sc = [score0[0], score0[1]]
    kick = np.random.randint(0, 2)
    own, mode = (9 + 11 * kick if on[9 + 11 * kick] else 10 + 11 * kick), 2  # 0 held, 1 flight, 2 dead, 3 in the hands of the goalkeeper, 4 loose
    bx, by, bz = 0.0, 0.0, 0.2
    till, side, wait = 3.0, kick, 0.0
    fx0 = fy0 = fx1 = fy1 = ft0 = ft1 = 0.0
    fhigh, frec, fback = 0, -1, 0
    rec = 0
    ng = 0
    passes0 = 0
    for k in range(n):
        t = k * 0.2
        v6 = 6.6 * (1 - tired * min(1.0, t / 3600))
        line = np.array([max(second(x, 0, on), 0.0), max(second(x, 1, on), 0.0)])
        # ---- everybody runs
        near0 = near1 = -1
        d0 = d1 = 1e9
        tx, ty = (fx1, fy1) if mode == 1 else (bx, by)
        for i in range(22):
            if not on[i] or i % 11 == 0:
                continue
            d = (x[i] - tx) ** 2 + (y[i] - ty) ** 2
            if i < 11:
                if d < d0:
                    d0, near0 = d, i
            elif d < d1:
                d1, near1 = d, i
        sec = -1  # a second man to press in his own third
        ds = 1e9
        for i in range(22):
            if on[i] and i % 11 and (i // 11) != side and i != near0 and i != near1:
                d = (x[i] - tx) ** 2 + (y[i] - ty) ** 2
                if d < ds:
                    ds, sec = d, i
        nx, ny = x.copy(), y.copy()  # all move at the same moment
        for i in range(22):
            if not on[i]:
                continue
            sharp = False
            s = 1 if i < 11 else -1
            q, j = i // 11, i % 11
            Bx, By = s * bx, s * by
            att = q == side
            if j == 0:
                gx, gy = -50.0 + max(0.0, min(6.0, (Bx - 5) * 0.12)), By * 0.06
                v = 4.0
            else:
                L = Bx * 0.55 - 19 + (7 if att else -2)
                if not att:
                    L = min(L, Bx - 4) if Bx < 10 else L
                L = max(-41.0, min(6.0, L))
                gx = L + BX[j]
                w = 1.0 if att else 0.72
                gy = BY[j] * w + By * (0.25 if att else 0.42)
                if j >= 9:
                    if att:
                        gx = max(gx, min(L + 36, line[q] - 0.3 + 1.1 * np.sin(t * 0.7 + i)))
                        if law:
                            gx = min(gx, max(line[q], Bx, 0.0) - 0.1 + 0.9 * np.sin(t * 0.9 + 2 * i))
                        elif Bx > 20:
                            gx = max(gx, 41.0)
                    if not law and hang[q] >= 0:
                        gx = 52.5 - hang[q] + 1.5 * np.sin(t * 0.5 + i)
                        gy = (5.0 if j == 10 else -5.0) + 2.5 * np.sin(t * 0.4 + 2 * i) + By * 0.1
                        if att and mode == 1 and frec == i:
                            pass
                if not att and 1 <= j <= 4:  # marks the man nearest to him, from the side of his own goal
                    best, dm = -1, 64.0
                    for r in range(9 if (not law and hang[1 - q] >= 0) else 5, 11):
                        o = (1 - q) * 11 + r
                        if on[o]:
                            d = (x[o] - x[i]) ** 2 + (y[o] - y[i]) ** 2
                            if d < dm:
                                dm, best = d, o
                    if best >= 0 and (s * x[best] < gx + 7):
                        gx, gy = (gx + s * x[best] - 1.2) / 2, s * y[best] * 0.8 + gy * 0.2
                if not law and hang[1 - q] >= 0 and 1 <= j <= 4:
                    o = -1
                    if mark[q] >= 2 and j in (2, 3):
                        o = (1 - q) * 11 + (9 if j == 3 else 10)
                    if mark[q] >= 4 and j in (1, 4):
                        gx, gy = min(gx, s * x[(1 - q) * 11 + 9] + 4), BY[j] * 0.5
                    if o >= 0 and on[o]:
                        gx, gy = s * x[o] - 1.0, s * y[o]
                v = 5.2
                if att and i != own and mode != 2:
                    v = 5.8
            if mode in (1, 4) and (i == near0 or i == near1 or i == frec):
                gx, gy, v, sharp = s * tx, s * ty, v6, True
            elif mode == 0 and not att and (i == near0 or i == near1 or (i == sec and s * bx < -15)):
                gx, gy, v, sharp = s * (bx - s * 1.0), s * by, v6, True
            if mode == 0 and i == own:
                gx, gy, v = min(s * bx + 4, 49.0), s * by * 0.9, 4.6
                for o in range(22):
                    if on[o] and o // 11 != q and abs(x[o] - bx) < 3.5 and abs(y[o] - by) < 3 and s * (x[o] - bx) > -0.5:
                        v = 2.4
            if i == own and mode in (2, 3):
                gx, gy, v = s * bx, s * by, 9.0
            dx, dy = s * gx - x[i], s * gy - y[i]
            d = (dx * dx + dy * dy) ** 0.5
            if d > 0.05:
                m = min(d, (v if sharp else min(v, d * 1.4 + 0.4)) * 0.2)
                nx[i] += dx / d * m
                ny[i] += dy / d * m
        x[:], y[:] = nx, ny
        # ---- the ball
        sg = 1 if side == 0 else -1
        if mode == 0:
            bx, by, bz = x[own] + 0.5 * sg, y[own], 0.2
            st[2] += 1
            wait -= 0.2
            lost = -1
            for o in range(22):
                if on[o] and o // 11 != side and (x[o] - bx) ** 2 + (y[o] - by) ** 2 < 2.4 and np.random.random() < 0.060 * tac[1 - side]:
                    lost = o
            if lost >= 0:
                if np.random.random() < 0.20:
                    mode, till = 2, t + 20
                else:
                    own, side, wait = lost, 1 - side, 1.0
                continue
            if wait <= 0:
                wait = 0.6 if old and sc[side] > sc[1 - side] and t_start + t / 60 >= waste[side] else 1.3
                X, Y = sg * bx, sg * by
                D = ((52.5 - X) ** 2 + Y * Y) ** 0.5
                ang = (52.5 - X) / max(D, 0.5)
                near = 1e9
                for o in range(22):
                    if on[o] and o // 11 != side and o % 11:
                        near = min(near, ((x[o] - bx) ** 2 + (y[o] - by) ** 2) ** 0.5)
                xg = min(0.4, fin[side] * 2.5 * np.exp(-0.090 * D) * ang ** 1.5 * (0.13 if near < 2.2 else 1.0))
                if D < 28 and np.random.random() < min(0.92, 0.004 + 2.6 * xg):
                    st[0 + side * 20] += 1
                    r = np.random.random()
                    mode, fhigh, frec, fback = 1, 0, -1, 0
                    fx0, fy0, ft0 = bx, by, t
                    fx1, fy1 = 52.5 * sg, (np.random.random() * 2 - 1) * 3.2
                    ft1 = t + D / 23
                    if r < xg:
                        frec = -10
                    elif r < xg + 0.36:
                        frec = -11
                    elif r < xg + 0.56:
                        frec, fx1, fy1 = -12, bx + sg * 3, by + (np.random.random() - 0.5) * 8
                        ft1 = t + 0.4
                    else:
                        frec, fy1 = -13, np.sign(np.random.random() - 0.5) * (4 + 5 * np.random.random())
                    continue
                best, bs = -1, -1e9
                lead = sc[side] > sc[1 - side] and t_start + t / 60 >= waste[side]
                for i in range(side * 11, side * 11 + 11):
                    if i == own or not on[i]:
                        continue
                    px, py = sg * x[i], sg * y[i]
                    dist = ((x[i] - bx) ** 2 + (y[i] - by) ** 2) ** 0.5
                    if dist < 4 or dist > 68:
                        continue
                    if i % 11 == 0:
                        if old and lead and dist < 45:  # the old trick: back to the goalkeeper, when the way is free
                            lane = 9.0
                            for o in range(22):
                                if on[o] and o // 11 != side:
                                    u = ((x[o] - bx) * (x[i] - bx) + (y[o] - by) * (y[i] - by)) / (dist * dist)
                                    if 0.03 < u < 1:
                                        lane = min(lane, (((bx + u * (x[i] - bx) - x[o]) ** 2 + (by + u * (y[i] - by) - y[o]) ** 2) ** 0.5) - 0.3 * u * dist)
                            if lane > 0.6:
                                bs, best = 9.0, i
                            continue
                        if X > -18 or near > 3.5:
                            continue
                    if law and px > max(line[side], X, 0.0) + 0.05 and np.random.random() < 0.93:
                        continue
                    hi = dist > 31
                    op = 9.0
                    lane = 9.0
                    for o in range(22):
                        if on[o] and o // 11 != side:
                            op = min(op, ((x[o] - x[i]) ** 2 + (y[o] - y[i]) ** 2) ** 0.5)
                            u = ((x[o] - bx) * (x[i] - bx) + (y[o] - by) * (y[i] - by)) / (dist * dist)
                            if 0.05 < u < 0.95:
                                lane = min(lane, (((bx + u * (x[i] - bx) - x[o]) ** 2 + (by + u * (y[i] - by) - y[o]) ** 2) ** 0.5) - 0.18 * u * dist)
                    p = 0.93 - 0.004 * dist if not hi else 0.80 - 0.0065 * (dist - 31)
                    if not hi and lane < 1.2:
                        p -= 0.5
                    if op < 2.5:
                        p -= 0.10 if not hi else 0.20
                    th = lambda q: 0.30 * np.exp(-0.085 * (((52.5 - q[0]) ** 2 + q[1] * q[1]) ** 0.5))
                    val = p * (th((px, py)) + 0.0028 * (px + 50)) - (1 - p) * 0.0022 * (50 - px) + 0.05 * np.random.random() - (0.036 if hi else 0.0)
                    if lead and old == 0 and t_start + t / 60 >= waste[side]:
                        val = p * 0.4 - (1 - p) * 0.4 + 0.05 * np.random.random()
                    if val > bs:
                        bs, best = val, i
                hold = 0.42 + (0.25 if near > 4 else 0.0)
                if best < 0 or (np.random.random() < hold and near > 1.8 and not lead):
                    continue
                i = best
                dist = ((x[i] - bx) ** 2 + (y[i] - by) ** 2) ** 0.5
                st[3 + side * 20] += 1
                hi = 1 if dist > 31 else 0
                st[4 + side * 20] += hi
                px = sg * x[i]
                if law and px > max(line[side], X, 0.0) + 0.05:
                    st[5 + side * 20] += 1
                    mode, till, side = 2, t + 18, 1 - side
                    bx, by = x[i], y[i]
                    b0, own = 1e9, -1
                    for o in range(side * 11 + 1, side * 11 + 11):
                        if on[o]:
                            d = (x[o] - bx) ** 2 + (y[o] - by) ** 2
                            if d < b0:
                                b0, own = d, o
                    continue
                mode, fhigh, frec, fback = 1, hi, i, 1 if i % 11 == 0 else 0
                fx0, fy0, ft0 = bx, by, t
                sp = 21.0 if hi else 15.0
                e = (0.055 if hi else 0.028) * dist
                fx1 = x[i] + sg * (0.0 if i % 11 == 0 else 1.5 if not hi else 2.5) + np.random.normal() * e
                fy1 = y[i] + np.random.normal() * e * 0.7
                ft1 = t + dist / sp + 0.15
        elif mode == 1:
            st[2] += 1
            u = min(1.0, (t - ft0) / max(0.05, ft1 - ft0))
            bx, by = fx0 + u * (fx1 - fx0), fy0 + u * (fy1 - fy0)
            bz = 0.2 + (4 * u * (1 - u) * (6.0 if fhigh else 0.0)) + (u * 1.2 if frec <= -10 else 0)
            if not fhigh and frec >= 0 and 0.08 < u < 0.95:
                hit = -1
                for o in range(22):
                    if on[o] and o // 11 != side and (x[o] - bx) ** 2 + (y[o] - by) ** 2 < 0.9 and np.random.random() < 0.42:
                        hit = o
                if hit >= 0:
                    mode, own, side, wait = 0, hit, 1 - side, 1.0
                    continue
            if u >= 1:
                if frec == -10:
                    if ng < len(goals):
                        goals[ng, 0], goals[ng, 1] = t_start + t / 60, side
                    ng += 1
                    sc[side] += 1
                    if sudden:
                        break
                    mode, till, side, bx, by = 2, t + 50, 1 - side, 0.0, 0.0
                    own = side * 11 + (10 if on[side * 11 + 10] else 7)
                    for i in range(22):
                        s = 1 if i < 11 else -1
                        if i % 11:
                            x[i] = x[i] * 0.3 + 0.7 * s * (BX[i % 11] - 24)
                    continue
                if frec == -11:
                    st[1 + side * 20] += 1
                    side = 1 - side
                    own = side * 11
                    bx, by, bz = x[own], y[own], 1.1
                    mode, till = 3, t + 6
                    continue
                if frec == -13:
                    side = 1 - side
                    own, mode, till = side * 11, 2, t + 24
                    bx, by = -47.0 * (1 if side == 0 else -1), 4.0
                    continue
                if abs(fy1) > 34 or abs(fx1) > 52.5:
                    if abs(fx1) > 52.5 and sg * fx1 > 0:
                        side = 1 - side
                        own, mode, till = side * 11, 2, t + 24
                        bx, by = -47.0 * (1 if side == 0 else -1), 4.0
                        continue
                    side = 1 - side
                    bx, by = max(-50.0, min(50.0, fx1)), max(-33.5, min(33.5, fy1))
                    b0 = 1e9
                    for o in range(side * 11 + 1, side * 11 + 11):
                        if on[o]:
                            d = (x[o] - bx) ** 2 + (y[o] - by) ** 2
                            if d < b0:
                                b0, own = d, o
                    mode, till = 2, t + 13
                    continue
                if fback:
                    own = frec
                    if old:
                        mode, till = 3, t + (9 if sc[side] > sc[1 - side] and t_start + t / 60 >= waste[side] else 4)
                        st[7 + side * 20] += 1
                    else:
                        mode, wait = 0, 0.4
                    continue
                g = (1 - side) * 11
                if fhigh and (x[g] - fx1) ** 2 + (y[g] - fy1) ** 2 < 42 and np.random.random() < 0.72:
                    side, own, mode, till = 1 - side, g, 3, t + 6
                    bx, by = x[g], y[g]
                    continue
                a = b = 1e9
                ia = ib = -1
                for o in range(22):
                    if on[o]:
                        d = ((x[o] - fx1) ** 2 + (y[o] - fy1) ** 2) ** 0.5
                        if o // 11 == side:
                            if d < a:
                                a, ia = d, o
                        elif d < b:
                            b, ib = d, o
                if a > 2 and b > 2:
                    mode = 4
                    continue
                win = a < b
                if a <= 2 and b <= 2:
                    win = np.random.random() < (0.36 if fhigh else 0.62)
                own = ia if win else ib
                if not win:
                    side = 1 - side
                mode, wait = 0, 1.3
        elif mode == 4:
            st[2] += 1
            b0, i0 = 1e9, -1
            for o in range(22):
                if on[o]:
                    d = (x[o] - bx) ** 2 + (y[o] - by) ** 2
                    if d < b0:
                        b0, i0 = d, o
            if b0 < 1.2:
                own, side, mode, wait = i0, i0 // 11, 0, 1.0
        elif mode == 2:
            if t >= till:
                mode, wait = 0, 0.1
                x[own], y[own] = bx - 0.5 * sg, by
        elif mode == 3:
            st[2] += 1
            st[6 + side * 20] += 1
            bx, by, bz = x[own] + 0.35 * sg, y[own], 1.15
            if t >= till:
                lead = sc[side] > sc[1 - side] and t_start + t / 60 >= waste[side]
                mode, wait = 0, 0.0
                if old and lead:  # rolls it to a free defender, who comes back to him; nobody free: a long kick
                    b0, i0 = 8.0, -1
                    for i in range(side * 11 + 1, side * 11 + 5):
                        if on[i]:
                            op = 99.0
                            for o in range(22):
                                if on[o] and o // 11 != side:
                                    op = min(op, ((x[o] - x[i]) ** 2 + (y[o] - y[i]) ** 2) ** 0.5)
                            if op > b0 and (x[i] - bx) ** 2 + (y[i] - by) ** 2 > 36:
                                b0, i0 = op, i
                    if i0 < 0:
                        i0, fhigh, sp = side * 11 + 9 + np.random.randint(0, 2), 1, 21.0
                        if not on[i0]:
                            i0 = side * 11 + 10
                    else:
                        fhigh, sp = 0, 13.0
                    mode, frec, fback = 1, i0, 0
                    fx0, fy0, ft0, fx1, fy1 = bx, by, t, x[i0], y[i0]
                    ft1 = t + ((fx1 - bx) ** 2 + (fy1 - by) ** 2) ** 0.5 / sp + 0.1
        # ---- what we measure
        if k % 5 == 0 and mode != 2:
            st[40] += 1
            for q in range(2):
                s = 1 if q == 0 else -1
                lo, hi_ = 99.0, -99.0
                for i in range(q * 11 + 1, q * 11 + 11):
                    if on[i]:
                        lo, hi_ = min(lo, s * x[i]), max(hi_, s * x[i])
                st[41 + q] += hi_ - lo
                st[43 + q] += 52.5 - (s * x[q * 11 + 9] + s * x[q * 11 + 10]) / 2
                st[45 + q] += lo + 52.5
            lo, hi_ = 99.0, -99.0
            for i in range(22):
                if on[i] and i % 11:
                    lo, hi_ = min(lo, x[i]), max(hi_, x[i])
            st[47] += hi_ - lo
        if T0 <= t < T1 and rec < len(out):
            out[rec, 0] = t
            for i in range(22):
                out[rec, 1 + i], out[rec, 23 + i] = (x[i], y[i]) if on[i] else (0.0, 60.0)
            out[rec, 45], out[rec, 46], out[rec, 47], out[rec, 48], out[rec, 49] = bx, by, bz, second(x, 0, on), mode
            rec += 1
    st[50] = t / 60
    return ng


def match(seed, law=1, hang=(-1, -1), mark=(0, 0), old=0, waste=(999, 999), fin=(1, 1), tac=(1, 1), men=(11, 11), mins=90, score=(0, 0), sudden=0, tired=0.10, rec=None, t0=0.0):
    f = lambda v: np.array(v, float)
    out = np.zeros((int((rec[1] - rec[0]) / DT) + 2 if rec else 1, 50))
    goals, st = np.zeros((200, 2)), np.zeros(60)
    n = play(seed, law, f(hang), np.array(mark), old, f(waste), f(fin), f(tac), np.array(men), mins, np.array(score), sudden, tired, rec[0] if rec else 1e9, rec[1] if rec else 1e9, out, goals, st, t0)
    return [(float(a), int(b)) for a, b in goals[:n]], st, out


def many(n, seed=1, **k):
    R = [match(seed * 100000 + i, **k)[:2] for i in range(n)]
    S = np.array([r[1] for r in R])
    G = np.array([[sum(1 for g in r[0] if g[1] == q) for q in (0, 1)] for r in R])
    z = S[:, 40].mean()
    return dict(n=n, goals=round(float(G.sum(1).mean()), 2), side=[round(float(v), 2) for v in G.mean(0)], shots=round(float((S[:, 0] + S[:, 20]).mean()), 1), passes=round(float((S[:, 3] + S[:, 23]).mean())), long=round(float((S[:, 4] + S[:, 24]).mean()), 1), offside=round(float((S[:, 5] + S[:, 25]).mean()), 1),
                play=round(float(S[:, 2].mean() * DT / 60), 1), hands=[round(float(S[:, c].mean() * DT / 60), 1) for c in (6, 26)], length=round(float((S[:, 47] / S[:, 40]).mean()), 1), striker=[round(float((S[:, c] / S[:, 40]).mean()), 1) for c in (43, 44)], last=[round(float((S[:, c] / S[:, 40]).mean()), 1) for c in (45, 46)], most=int(G.sum(1).max()), G=G)


BASE = f"{os.path.dirname(os.path.abspath(__file__))}/sim"


def save(name, d):
    os.makedirs(BASE, exist_ok=True)
    json.dump(d, open(f"{BASE}/{name}.json", "w"), separators=(",", ":"))


def tape(name, seed, a, b, **k):
    "a passage for the pictures: where everybody is, ten times a second is not needed, five is enough"
    g, _, o = match(seed, rec=(a, b), **k)
    o = o[o[:, 0] > 0] if a else o[: int((b - a) / DT)]
    r1, r2 = lambda v: np.round(v, 1).tolist(), lambda v: np.round(v, 2).tolist()
    md = o[:, 49]
    save(name, dict(t=r1(o[:, 0] - a), x=r1(o[:, 1:23]), y=r1(o[:, 23:45]), b=r2(o[:, 45:48]), line=r1(o[:, 48]), mode=md.astype(int).tolist(), kicks=r1(o[1:, 0][(md[1:] == 1) & (md[:-1] != 1)] - a), goals=[(round(m * 60 - a, 1), q) for m, q in g if a / 60 <= m <= b / 60]))


def clean(r):
    return {k: v for k, v in r.items() if k != "G"}


def offside():
    R = dict(today=many(1000), asleep={str(h): clean(many(200, law=0, hang=(h, h))) for h in (4, 6, 8, 11, 14, 18, 22, 30)})
    R["today"] = clean(R["today"])
    R["nolaw"] = clean(many(1000, law=0))
    R["marked"] = {str(h): clean(many(200, law=0, hang=(h, h), mark=(2, 2))) for h in (4, 6, 8, 11, 14, 18, 22, 30)}
    return R


def honest():
    "one side leaves two strikers in front of the other goal, the other side plays as today (and marks them)"
    R = {}
    for h in (8, 14, 22):
        r = many(500, law=0, hang=(h, -1), mark=(0, 2))
        G = r["G"]
        R[str(h)] = {**clean(r), "won": int((G[:, 0] > G[:, 1]).sum()), "drawn": int((G[:, 0] == G[:, 1]).sum()), "lost": int((G[:, 0] < G[:, 1]).sum())}
    return R


def golden(n=1000):
    "level after 90 minutes, tired men, and play goes on until somebody scores"
    T, W = [], [0, 0]
    for i in range(n):
        g, st, _ = match(770000 + i, sudden=1, mins=900, tired=0.25, score=(1, 1))
        T.append(g[0][0]); W[g[0][1]] += 1
    T = np.array(T)
    b = [0, 15, 30, 60, 90, 120, 999]
    return dict(n=n, wins=W, median=round(float(np.median(T)), 1), mean=round(float(T.mean()), 1), longest=round(float(T.max()), 1), shortest=round(float(T.min() * 60), 0), within30=int((T <= 30).sum()), over60=int((T > 60).sum()), over120=int((T > 120).sum()), hist=[int(((T > b[i]) & (T <= b[i + 1])).sum()) for i in range(6)], first100=[round(float(v), 1) for v in T[:100]])


def backpass(n=1000):
    "the side that leads 1-0 with 30 minutes to go wastes time, with the old law and with the new one; and a third time without wasting"
    R = {}
    for nm, k in (("old", dict(old=1, waste=(0, 999))), ("new", dict(old=0, waste=(0, 999))), ("play", dict(old=0))):
        r = many(n, seed=5, mins=30, score=(1, 0), **k)
        G = r["G"]
        R[nm] = {**clean(r), "held": int((G[:, 1] == 0).sum()), "level": int((G[:, 1] > 0).sum()), "nothing": int((G.sum(1) == 0).sum())}
        S = np.array([match(5 * 100000 + i, mins=30, score=(1, 0), **k)[1] for i in range(200)])
        R[nm]["first100"] = [int(v) for v in (G[:100, 1] > 0)]  # 1 = the lead was lost
        R[nm]["backs"] = round(float(S[:, 7].mean()), 1)
        R[nm]["their_passes"] = round(float(S[:, 23].mean()), 1)
        R[nm]["their_shots"] = round(float(S[:, 20].mean()), 1)
    return R


def zidane(n=1000):
    "the last ten minutes of extra time in 2006: eleven against eleven (ours) and ten against eleven (as it was)"
    R = {}
    for nm, men in (("eleven", (11, 11)), ("ten", (10, 11))):
        W = [0, 0, 0]
        M = []
        for i in range(n):
            g, st, _ = match(880000 + i, mins=11, score=(1, 1), men=men, tired=0.3, t0=110.0)
            a, b = sum(1 for q in g if q[1] == 0), sum(1 for q in g if q[1] == 1)
            k = 0 if a > b else 1 if b > a else 2
            W[k] += 1
            M.append(k)
        R[nm] = dict(n=n, fra=W[0], ita=W[1], pens=W[2], first100=M[:100])
    return R


def rio(n=1000, fin=(1.22, 0.86), tac=(1.15, 0.92)):
    "Brazil v Uruguay, 1950. Strength is our assumption: Brazil better in front of goal and in the tackle"
    L = []
    for i in range(n):
        g, st, _ = match(1950000 + i, fin=fin, tac=tac)
        L.append((sum(1 for q in g if q[1] == 0), sum(1 for q in g if q[1] == 1)))
    f = lambda Q: dict(n=len(Q), bra=sum(a > b for a, b in Q), draw=sum(a == b for a, b in Q), uru=sum(a < b for a, b in Q), two_one=sum((a, b) == (1, 2) for a, b in Q), goals=[round(float(np.mean([q[j] for q in Q])), 2) for j in (0, 1)], big=max(Q, key=lambda q: q[0] - q[1]), worst=max(Q, key=lambda q: q[1] - q[0]), most=max(Q, key=sum))
    return dict(hundred=f(L[:100]), thousand=f(L), scores=L[:100])


def rio_steps(n=1000, fin=(1.22, 0.86), tac=(1.15, 0.92)):
    "film 25: the same match from four moments of the real one, and with two other guesses of the strength. [Brazil win, draw, Uruguay win]"
    def run(seed, mins=90, score=(0, 0), fin=fin, tac=tac):
        W = [0, 0, 0]
        for i in range(n):
            g, _, _ = match(seed + i, fin=fin, tac=tac, mins=mins, score=score)
            a, b = (score[j] + sum(1 for q in g if q[1] == j) for j in (0, 1))
            W[0 if a > b else 1 if a == b else 2] += 1
        return W
    return dict(equal=run(2950000, fin=(1, 1), tac=(1, 1)), giants=run(3950000, fin=(1.45, 0.72), tac=(1.3, 0.84)), m47=run(4950000, 43, (1, 0)), m66=run(5950000, 24, (1, 1)), m79=run(6950000, 11, (1, 2)))


def tapes():
    "passages for the pictures, found by looking for something that shows the point"
    K = dict(today=dict(), asleep=dict(law=0, hang=(14, 14)), marked=dict(law=0, hang=(8, 8), mark=(2, 2)), old=dict(old=1, waste=(0, 999), mins=30, score=(1, 0)), new=dict(waste=(0, 999), mins=30, score=(1, 0)), last=dict(mins=11, score=(1, 1), tired=0.3, t0=110.0), rioplay=dict(fin=(1.22, 0.86), tac=(1.15, 0.92)))
    R = {}
    for nm, k in K.items():
        for seed in range(100, 400):
            g, _, _ = match(seed, **k)
            T = [m * 60 - k.get("t0", 0) * 60 for m, q in g if q == 0]
            if nm in ("old", "new"):
                T = [200.0] if not g else []
            if nm == "asleep":
                T = T[3:4]
            T = [v for v in T if 70 < v < k.get("mins", 90) * 60 - 20]
            if T:
                a = T[0] - (60 if nm in ("old", "new") else 42)
                tape(nm, seed, a, a + 100, **k)
                R[nm] = dict(seed=seed, start=round(a, 1), goals=json.load(open(f"{BASE}/{nm}.json"))["goals"])
                break
    return R


if __name__ == "__main__":
    import time
    t = time.time()
    for nm in sys.argv[1:]:
        R = globals()[nm]()
        save(nm, R)
        for a, r in R.items():
            print(nm, a, str(r)[:1400])
    print(round(time.time() - t), "s")
