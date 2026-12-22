"""ECHO research helpers: M15 bars from cTrader (Deriv demo), $100 account, minimum lot everywhere."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from arena.ingest import load
from arena.engine import simulate

START = 100.0
OOS_FROM = pd.Timestamp("2026-10-16")          # in-sample: 2026-06-19 .. 10-15, out-of-sample: 10-16 .. 12-22
# spread = widest seen in live samples (+ margin); slip = allowance for 500 ms execution delay on stops/markets
SPEC = {
    1:    dict(name="EURUSD",      spread=0.00015, slip=0.00002, units=1000, usd=1.0, pip=0.0001),
    2:    dict(name="GBPUSD",      spread=0.00018, slip=0.00002, units=1000, usd=1.0, pip=0.0001),
    41:   dict(name="XAUUSD",      spread=0.30,    slip=0.05,    units=1,    usd=1.0, pip=1.0),
    2517: dict(name="US SP 500",   spread=0.50,    slip=0.10,    units=0.1,  usd=1.0, pip=1.0),
    2518: dict(name="US Tech 100", spread=1.80,    slip=0.50,    units=0.1,  usd=1.0, pip=1.0),
}
_cache = {}


def bars(sid, period="M_15"):
    if (sid, period) not in _cache:
        b = load(sid, period)
        for tz in ("Europe/London", "America/New_York"):
            lt = b.time.dt.tz_localize("UTC").dt.tz_convert(tz)
            k = "L" if tz.startswith("Eu") else "N"
            b["h" + k] = (lt.dt.hour + lt.dt.minute / 60.0).to_numpy()
            b["d" + k] = lt.dt.strftime("%Y-%m-%d").to_numpy()
            b["wd" + k] = lt.dt.dayofweek.to_numpy()
        tr = np.maximum(b.high - b.low, np.maximum((b.high - b.close.shift()).abs(), (b.low - b.close.shift()).abs()))
        b["atr"] = tr.rolling(96).mean()          # one-day ATR of M15 bars
        _cache[(sid, period)] = b
    return _cache[(sid, period)]


def run(sid, od, mult=1.0, slipmult=1.0, max_open=1, period="M_15"):
    s = SPEC[sid]
    od = od.copy()
    if "volume" not in od:
        od["volume"] = float(s["units"])
    tr = simulate(bars(sid, period), od, spread=s["spread"] * mult, slip=s["slip"] * slipmult, max_open=max_open,
                  usd_per_quote=s["usd"])
    tr["symbol"] = s["name"]
    return tr


def stats(tr):
    if len(tr) == 0:
        return dict(n=0, net=0.0, pf=0.0, win=0.0, dd=0.0, worst=0.0, n_is=0, net_is=0.0, pf_is=0.0, n_oos=0,
                    net_oos=0.0, pf_oos=0.0)
    tr = tr.sort_values("exit_time")
    p = tr.pnl.to_numpy()
    pf = lambda x: float(x[x > 0].sum() / max(1e-9, -x[x < 0].sum())) if len(x) else 0.0
    eq = START + np.cumsum(p)
    dd = (np.maximum.accumulate(np.concatenate([[START], eq]))[1:] - eq).max()
    i = tr[tr.entry_time < OOS_FROM].pnl.to_numpy(); o = tr[tr.entry_time >= OOS_FROM].pnl.to_numpy()
    return dict(n=len(p), net=float(p.sum()), pf=pf(p), win=float((p > 0).mean() * 100), dd=float(dd), worst=float(p.min()),
                n_is=len(i), net_is=float(i.sum()), pf_is=pf(i), n_oos=len(o), net_oos=float(o.sum()), pf_oos=pf(o))


def fmt(s):
    return (f"n={s['n']:4d} net={s['net']:8.2f} PF={s['pf']:.2f} win={s['win']:.0f}% DD={s['dd']:.1f} worst={s['worst']:.1f} | "
            f"IS n={s['n_is']:3d} {s['net_is']:8.2f} PF {s['pf_is']:.2f} | OOS n={s['n_oos']:3d} {s['net_oos']:8.2f} PF {s['pf_oos']:.2f}")


def monthly(tr):
    return tr.groupby(pd.to_datetime(tr.exit_time).dt.to_period("M")).pnl.sum().round(1).to_dict()
