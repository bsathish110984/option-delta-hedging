# Option delta and hedging: a simulated case study

You have **sold 10 call contracts** (1,000 options). What does delta tell you, and how much risk does delta hedging remove? All data is synthetic.

![Delta curves and seller P&L](option_delta.png)

## Setup
Stock $100, strike $100, 21 trading days, 20% volatility, zero rate, no dividends. Black-Scholes price **$2.30**, delta **0.512**. Stock trading cost 2 bps. 50,000 paths, seed 42.

## Delta is a local estimate
| Stock move | Delta estimate per option | Repriced change |
|---|---|---|
| +$1 | +$0.51 | +$0.55 |
| +$5 | +$2.56 | +$3.35 |
| -$5 | -$2.56 | -$1.73 |

## Seller's P&L at expiry ($)
| Strategy | Mean | Std dev | 5th percentile | Worst | Avg cost |
|---|---|---|---|---|---|
| No hedge | 3 | 3,462 | -7,420 | -22,679 | 0 |
| Hedge once | -16 | 1,724 | -3,361 | -9,923 | 20 |
| Weekly | -39 | 887 | -1,558 | -8,133 | 34 |
| Daily | -50 | 431 | -771 | -2,834 | 49 |

## Run it
```bash
pip install -r requirements.txt
python delta_hedge_sim.py
```

## Limits
Constant and correctly known volatility, no price jumps, no bid-ask or impact beyond a flat cost, fractional shares allowed. Real hedging error is likely to be larger.

## Possible extensions
Realised volatility different from implied, price jumps, gamma and theta attribution.

*For learning purposes, not financial advice.*
