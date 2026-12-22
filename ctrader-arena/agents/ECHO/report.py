"""Final report for the ECHO gold London-open breakout. python report.py [SL]  -> prints + writes submissions/ECHO."""
import sys, json, os
import numpy as np, pandas as pd
from lib import *
from fam import orb2, capped

SL = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
P = dict(tz="L", r0=0.0, r1=7.0, e1=10.0, xh=16.0, sl=SL)
tr = capped(41, orb2(41, **P), 1).sort_values("exit_time").reset_index(drop=True)
p = tr.pnl.to_numpy()
s = stats(tr)
print(f"XAUUSD London-open breakout, 1 oz (0.01 lot), fixed stop ${SL:.0f}, data {bars(41).time.iloc[0].date()} -> {bars(41).time.iloc[-1].date()}")
print("ALL   ", fmt(s))
eq = START + np.cumsum(p)
streak = mx = 0
for x in p:
    streak = streak + 1 if x < 0 else 0; mx = max(mx, streak)
print(f"min equity ${eq.min():.2f}  final ${eq[-1]:.2f}  max consecutive losses {mx}  avg win ${p[p>0].mean():.2f}  avg loss ${p[p<0].mean():.2f}")
print(f"mean/trade ${p.mean():.2f}  t-stat {p.mean()/p.std(ddof=1)*np.sqrt(len(p)):.2f}  long n={int((tr.side>0).sum())} net {tr[tr.side>0].pnl.sum():.0f}  short n={int((tr.side<0).sum())} net {tr[tr.side<0].pnl.sum():.0f}")
print("exit reasons", tr.groupby("reason").pnl.agg(["count", "sum"]).round(1).to_dict("index"))
print("monthly net", monthly(tr))
out = {"params": P, "all": s, "monthly": {str(k): v for k, v in monthly(tr).items()}}
print("-- every 5-month window (profit on $100 = % return at fixed minimum lot) --")
for a in pd.date_range("2026-06-19", "2026-07-22", freq="11D"):
    z = a + pd.DateOffset(months=5)
    w = tr[(tr.entry_time >= a) & (tr.entry_time < z)]
    e = START + np.cumsum(w.pnl.to_numpy()); dd = (np.maximum.accumulate(np.r_[START, e])[1:] - e).max()
    print(f"  {a.date()} -> {z.date()}: n={len(w)} net ${w.pnl.sum():.0f} ({w.pnl.sum():.0f}%)  maxDD ${dd:.0f}  min equity ${e.min():.0f}")
    out.setdefault("windows", []).append(dict(start=str(a.date()), end=str(z.date()), n=len(w), net=float(w.pnl.sum()), dd=float(dd)))
print("-- stress --")
for tag, kw, pp in [("spread x2", dict(mult=2.0), {}), ("slippage x4", dict(slipmult=4.0), {}), ("spread x2 + slip x4", dict(mult=2.0, slipmult=4.0), {})]:
    print(f"  {tag:22s}", fmt(stats(capped(41, orb2(41, **{**P, **pp}), 1, **kw))))
from fam import lob
print("  entry one bar late    ", fmt(stats(run(41, lob(41, k=99, slcap=SL, delay=1)))))
rng = np.random.default_rng(7)
print("  reversed direction    ", fmt(stats(run(41, orb2(41, **P).assign(side=lambda d: -d.side)))))
print("-- uncertainty (bootstrap of the trades, 20000 resamples of a 5-month block = %d trades) --" % round(len(p) * 5 / 6.1))
n5 = round(len(p) * 5 / 6.1)
bs = rng.choice(p, (20000, n5), replace=True)
net = bs.sum(1); e = START + np.cumsum(bs, 1)
dd = (np.maximum.accumulate(np.c_[np.full(len(e), START), e], 1)[:, 1:] - e).max(1)
q = lambda x, a: float(np.quantile(x, a))
print(f"  5-month net: 5% ${q(net,.05):.0f}  25% ${q(net,.25):.0f}  median ${q(net,.5):.0f}  75% ${q(net,.75):.0f}  95% ${q(net,.95):.0f}")
print(f"  P(net >= $500) = {(net>=500).mean()*100:.0f}%   P(net < 0) = {(net<0).mean()*100:.1f}%   P(equity ever <= $50) = {(e.min(1)<=50).mean()*100:.0f}%   P(equity ever <= $20) = {(e.min(1)<=20).mean()*100:.1f}%")
print(f"  max drawdown: median ${q(dd,.5):.0f}  95% ${q(dd,.95):.0f}")
out["bootstrap"] = dict(n=n5, net_q05=q(net, .05), net_q50=q(net, .5), net_q95=q(net, .95), p_ge_500=float((net >= 500).mean()),
                        p_loss=float((net < 0).mean()), p_eq_le_50=float((e.min(1) <= 50).mean()), dd_q95=q(dd, .95))
if SL == 10.0:
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "submissions", "ECHO"); os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, "metrics.json"), "w"), indent=1, default=str)
    tr.drop(columns=["entry_bar", "exit_bar", "order_row"]).round({"entry_px": 3, "exit_px": 3, "pnl": 3}).to_csv(os.path.join(d, "trades.csv"), index=False)
