# ECHO - $100 account, minimum lot, M15: can anything make 500% in 5 months?

**Verdict: no, not by the stated bar.** The one edge that survived is a London-open breakout on gold. At
minimum lot (1 oz) with a $10 stop it made **$419-$499 in every 5-month window of the data (419-499% of $100)**,
so it falls just short of 500%. It is also not low risk: the worst drawdown was $53 and every losing trade costs
about $10, i.e. 10% of the starting balance.

## Data and costs
* cTrader (Deriv demo) M15 bid bars, 2026-06-18 to 2026-12-22, for XAUUSD, EURUSD, GBPUSD, US SP 500, US Tech 100.
* Engine: `arena/engine.py` (stop is assumed hit before any profit inside the same bar). Costs: gold spread $0.30
  plus $0.05 slippage per fill as an allowance for the 500 ms delay. Live spread sampled 2026-12-22 01:02 UTC: $0.22.
* In-sample = to 2026-10-15, out-of-sample = from 2026-10-16. Swaps are not modelled (no overnight holds).
* Not done: tick-level simulation. cTrader exposes bars only, and MetaTrader 5 cannot run in this container.

## Why gold
The target is $500 at fixed minimum lot, about $4.70 a trading day. Median daily range at minimum lot: EURUSD $4.86,
GBPUSD $5.72, US SP 500 $7.41, US Tech 100 $48.64, XAUUSD $78.58. Only gold and the Nasdaq move enough.

## What was tried (about 890 parameter sets)
| family | symbols | sets | result |
|---|---|---|---|
| Session range breakouts, 10 windows x 4 exits (script not kept) | all 5 | 200 | gold London morning PF 1.7-2.8 in-sample; indices and GBPUSD about 1.0 or below |
| Tight-stop breakouts and intraday Donchian trend (`s2.py`) | gold, Nasdaq | 600 | gold London breakout: median PF 1.74 in-sample, 1.59 out-of-sample over 96 sets. Nasdaq: median PF 0.89, dead. Gold in New York hours: PF 0.67 in-sample, dead |
| Other gold windows (Asia, midday, New York open) | gold | 22 | PF 0.5-1.4, no edge |
| Same London rule on other symbols | EURUSD, GBPUSD, SP 500, Nasdaq | 12 | only EURUSD with a wide stop is positive (+$44 in 6 months); the rest lose |
| Neighbourhood of the final rule (`s3.py`) | gold | 43 (+13 volatility-scaled stops) | 42 of 43 are profitable in both halves (full-sample PF 1.4-3.3); a range ending 05:00 breaks even out-of-sample. Volatility-scaled stops were no better than a fixed stop |

## Final rule (`fam.orb2`, bots `EchoBot.cs` and `EchoGoldLondon.mq5`)
London time. Range = M15 bars starting 00:00-07:00. The first M15 bar closing outside the range between 07:00 and
10:00 triggers a market order at the next bar. Fixed stop $10, no target, flat at 16:00. One trade a day, 1 oz.

## Result, stop $10 (`python report.py 10`)
| | trades | net | PF | win | max DD | worst trade |
|---|---|---|---|---|---|---|
| all 6.1 months | 68 | $559 | 2.33 | 38% | $53 | -$10.1 |
| in-sample | 46 | $379 | 2.35 | | | |
| out-of-sample | 22 | $180 | 2.28 | | | |

* 5-month windows: $487, $419, $430, $499. Monthly: +28, +100, +157, +88, -23, +108, +102.
* 26 winners (average $37.75) pay for 42 stops (average -$10.05). Longest losing run: 5. t-statistic 2.35.
* Stress: spread x2 $552; slippage x4 $549; both together $406 (PF 1.93); entry one bar late $616; reversed
  direction -$157.
* Bootstrap of a 5-month block (56 trades): median $452, 5%-95% range $126-$829, chance of reaching $500 41%,
  chance of a losing 5 months 1%, chance equity touches $50 or less 19%, 95th-percentile drawdown $146.

Other stop sizes, whole sample: $7 -> $437 (DD $43), $8 -> $461 (DD $46), $12 -> $623 (DD $60). Only the $12
stop clears $500 in some 5-month windows ($544, $472, $462, $550).

## Weaknesses
1. One instrument, one 6-month regime in which gold swung 4000 -> 4450 -> 3600 with a $78 daily range. A quiet gold
   market would shrink both wins and trade count.
2. 68 trades. The profit comes from 26 winners; the combined stress test shows a few trades move the total by $150.
3. The window matters: ranges ending 06:00-09:00 London all work, but Asia, midday and New York windows do not.
4. The out-of-sample half was visible while exploring, so it is a confirmation, not a blind test.
5. Bars, not ticks. Run the MT5 "every tick based on real ticks" test before trusting any number here.

## MetaTrader 5 tester settings
Symbol XAUUSD, M15, last 5 months, "Every tick based on real ticks", delay 500 ms, deposit 100 USD, leverage as on
the account. Load `EchoGoldLondon_SL10.set`. Set `InpServerUtcOffset` (server time minus UTC in winter) and
`InpServerDst` (0 none, 1 US, 2 EU) for the broker, otherwise the London hours are wrong. Neither bot has been
compiled or run: there is no MetaEditor or cTrader in this container.
