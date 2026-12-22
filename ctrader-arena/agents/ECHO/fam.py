"""Signal families (all decisions on completed M15 bars, entry at next bar open -> no look-ahead)."""
import numpy as np, pandas as pd
from lib import bars, SPEC


def orb(sid, tz="L", r0=0.0, r1=8.0, e1=11.0, xh=16.0, slm=1.0, slmin=0.0, slmax=1e9, tpm=0.0, trail=0.0,
        buf=0.0, period="M_15", tf=15):
    """Break of the [r0,r1) local-time range; first close outside it between r1 and e1; flat at xh."""
    b = bars(sid, period)
    h, day = b["h" + tz].to_numpy(), b["d" + tz].to_numpy()
    hi_, lo_, c, atr = b.high.to_numpy(), b.low.to_numpy(), b.close.to_numpy(), b.atr.to_numpy()
    rows = []
    for _, ix in pd.Series(np.arange(len(b))).groupby(day, sort=True).indices.items():
        hh = h[ix]
        rm = (hh >= r0) & (hh < r1)
        if rm.sum() < (r1 - r0) * 60 / tf * 0.7:
            continue
        hi, lo = hi_[ix][rm].max(), lo_[ix][rm].min()
        sl = float(np.clip(slm * (hi - lo), slmin, slmax))
        for j in np.where((hh >= r1) & (hh < e1))[0]:
            k = ix[j]
            side = 1 if c[k] > hi + buf else (-1 if c[k] < lo - buf else 0)
            if side == 0:
                continue
            mb = int(round((xh - hh[j]) * 60 / tf)) - 2
            if mb >= 1:
                rows.append((k, side, sl, tpm * sl, mb, trail * sl))
            break
    return pd.DataFrame(rows, columns=["idx", "side", "sl", "tp", "max_bars", "trail"])


def donch(sid, tz="N", s0=8.0, s1=15.0, xh=16.0, n=20, k=2.0, tpm=0.0, trail=0.0, maxper=9, period="M_15", tf=15,
          longonly=False, shortonly=False):
    """Close beyond the prior n-bar high/low inside the [s0,s1) session -> market; SL k*ATR; flat at xh."""
    b = bars(sid, period)
    h, day = b["h" + tz].to_numpy(), b["d" + tz].to_numpy()
    c, atr = b.close.to_numpy(), b.atr.to_numpy()
    hh = b.high.rolling(n).max().shift(1).to_numpy(); ll = b.low.rolling(n).min().shift(1).to_numpy()
    rows = []; cnt = {}
    for i in range(len(b)):
        if not (s0 <= h[i] < s1) or np.isnan(atr[i]) or np.isnan(hh[i]):
            continue
        side = 1 if c[i] > hh[i] else (-1 if c[i] < ll[i] else 0)
        if side == 0 or (longonly and side < 0) or (shortonly and side > 0):
            continue
        if cnt.get(day[i], 0) >= maxper:
            continue
        mb = int(round((xh - h[i]) * 60 / tf)) - 2
        if mb < 1:
            continue
        cnt[day[i]] = cnt.get(day[i], 0) + 1
        rows.append((i, side, k * atr[i], tpm * k * atr[i], mb, trail * atr[i]))
    return pd.DataFrame(rows, columns=["idx", "side", "sl", "tp", "max_bars", "trail"])


def orb2(sid, tz="L", r0=0.0, r1=7.0, e1=10.0, xh=16.0, sl=8.0, tpm=0.0, trail=0.0, maxtr=1, rmin=0.0, rmax=1e9,
         period="M_15", tf=15):
    """Like orb() but with a FIXED stop distance `sl` (price units), optional re-entries (maxtr per day: every later
    bar that closes outside the range is a candidate; the engine only takes it when flat) and a range-size filter."""
    b = bars(sid, period)
    h, day = b["h" + tz].to_numpy(), b["d" + tz].to_numpy()
    hi_, lo_, c = b.high.to_numpy(), b.low.to_numpy(), b.close.to_numpy()
    rows = []
    for dname, ix in pd.Series(np.arange(len(b))).groupby(day, sort=True).indices.items():
        hh = h[ix]
        rm = (hh >= r0) & (hh < r1)
        if rm.sum() < (r1 - r0) * 60 / tf * 0.7:
            continue
        hi, lo = hi_[ix][rm].max(), lo_[ix][rm].min()
        if not (rmin <= hi - lo <= rmax):
            continue
        first = True
        for j in np.where((hh >= r1) & (hh < e1))[0]:
            k = ix[j]
            side = 1 if c[k] > hi else (-1 if c[k] < lo else 0)
            if side == 0:
                continue
            mb = int(round((xh - hh[j]) * 60 / tf)) - 2
            if mb >= 1:
                rows.append((k, side, sl, tpm * sl, mb, trail * sl, dname))
            if maxtr == 1:
                break
    return pd.DataFrame(rows, columns=["idx", "side", "sl", "tp", "max_bars", "trail", "day"])


def capped(sid, od, maxtr, **kw):
    """Simulate, then drop orders beyond `maxtr` FILLED trades per day and re-simulate until stable."""
    from lib import run
    od = od.reset_index(drop=True)
    while True:
        tr = run(sid, od, **kw)
        if maxtr <= 0 or len(tr) == 0:
            return tr
        d = od.day.to_numpy()[tr.order_row.astype(int).to_numpy()]
        t = tr.assign(day=d).sort_values("entry_time")
        rank = t.groupby("day").cumcount()
        over = t[rank >= maxtr]
        if len(over) == 0:
            return tr
        # drop, for each over-cap day, every order from the first excess fill onward
        first_bad = over.groupby("day").order_row.min()
        keep = np.ones(len(od), bool)
        for dd, r in first_bad.items():
            keep &= ~((od.day.to_numpy() == dd) & (np.arange(len(od)) >= int(r)))
        od = od[keep].reset_index(drop=True)


def lob(sid, r1=7.0, e1=10.0, xh=16.0, k=1.25, slcap=1e9, r0=0.0, delay=0, period="M_15", tf=15):
    """FINAL RULE - London-open breakout. Range = [r0,r1) London time; first M15 close outside it before e1 ->
    market order at the next bar open; stop = k x ATR(96 M15 bars) capped at slcap; no TP; flat at xh London.
    delay = extra bars of entry delay (robustness test only)."""
    b = bars(sid, period)
    h, day = b["hL"].to_numpy(), b["dL"].to_numpy()
    hi_, lo_, c, atr = b.high.to_numpy(), b.low.to_numpy(), b.close.to_numpy(), b.atr.to_numpy()
    rows = []
    for dname, ix in pd.Series(np.arange(len(b))).groupby(day, sort=True).indices.items():
        hh = h[ix]
        rm = (hh >= r0) & (hh < r1)
        if rm.sum() < (r1 - r0) * 60 / tf * 0.7:
            continue
        hi, lo = hi_[ix][rm].max(), lo_[ix][rm].min()
        for j in np.where((hh >= r1) & (hh < e1))[0]:
            kk = ix[j]
            side = 1 if c[kk] > hi else (-1 if c[kk] < lo else 0)
            if side == 0 or np.isnan(atr[kk]):
                continue
            mb = int(round((xh - hh[j]) * 60 / tf)) - 2 - delay
            if mb >= 1:
                rows.append((kk + delay, side, min(k * atr[kk], slcap), 0.0, mb, 0.0, dname))
            break
    return pd.DataFrame(rows, columns=["idx", "side", "sl", "tp", "max_bars", "trail", "day"])
