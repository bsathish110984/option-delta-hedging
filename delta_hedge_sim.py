"""Simulated case: you have sold call options. What does delta tell you, and does hedging help?
All data is synthetic."""
from math import erf, sqrt
import numpy as np
import matplotlib.pyplot as plt

S0, K, SIGMA, DAYS = 100.0, 100.0, 0.20, 21   # stock, strike, annual volatility, days to expiry
N_OPT = 1000                                  # 10 contracts x 100 shares, sold
COST = 0.0002                                 # 2 bps of traded stock value
PATHS, SEED = 50_000, 42
DT = 1 / 252
Phi = np.vectorize(lambda x: 0.5 * (1 + erf(x / sqrt(2))), otypes=[float])

def call(S, T):
    """Black-Scholes call price and delta (zero rate, no dividends)."""
    d1 = (np.log(S / K) + 0.5 * SIGMA**2 * T) / (SIGMA * np.sqrt(T))
    return S * Phi(d1) - K * Phi(d1 - SIGMA * np.sqrt(T)), Phi(d1)

T0 = DAYS * DT
price, delta = call(S0, T0)
print(f"Call price ${price:.2f} | delta {delta:.3f}")
for move in (1, 5, -5):
    actual = call(S0 + move, T0)[0] - price
    print(f"Stock {move:+d}: delta estimate {delta*move:+.2f} | repriced {actual:+.2f}")

rng = np.random.default_rng(SEED)
z = rng.standard_normal((PATHS, DAYS))
S = S0 * np.exp(np.cumsum(-0.5 * SIGMA**2 * DT + SIGMA * sqrt(DT) * z, axis=1))
S = np.hstack([np.full((PATHS, 1), S0), S])
payoff = np.maximum(S[:, -1] - K, 0)

def pnl(every):
    """P&L per path for the call seller. every=None: no hedge; 0: hedge once; n: every n days."""
    cash = np.full(PATHS, price * N_OPT)
    shares = np.zeros(PATHS)
    costs = np.zeros(PATHS)
    if every is not None:
        for t in range(DAYS):
            if t == 0 or (every and t % every == 0):
                target = call(S[:, t], (DAYS - t) * DT)[1] * N_OPT
                trade = target - shares
                fee = COST * np.abs(trade) * S[:, t]
                cash -= trade * S[:, t] + fee
                costs += fee
                shares = target
    fee = COST * np.abs(shares) * S[:, -1]
    return cash + shares * S[:, -1] - fee - payoff * N_OPT, costs + fee

results = {}
print(f"\n{'Strategy':12}{'mean':>8}{'std':>8}{'5th pct':>9}{'worst':>9}{'cost':>7}")
for name, every in (("No hedge", None), ("Hedge once", 0), ("Weekly", 5), ("Daily", 1)):
    p, c = pnl(every)
    results[name] = p
    print(f"{name:12}{p.mean():8.0f}{p.std():8.0f}{np.percentile(p, 5):9.0f}{p.min():9.0f}{c.mean():7.0f}")

BG, INK, MUTED, BLUE, ORANGE, GREEN = "#0B1220", "#F4F6FB", "#A9B6CF", "#3987e5", "#d95926", "#199e70"
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#33415E",
    "axes.spines.top": False, "axes.spines.right": False, "font.size": 13})
fig, (a, b) = plt.subplots(2, 1, figsize=(8, 10), dpi=135)
fig.suptitle("Option delta: simulated case study", fontsize=20, fontweight="bold")
grid = np.linspace(85, 115, 200)
for days, colour, style in ((63, BLUE, "-"), (21, ORANGE, "--"), (2, GREEN, ":")):
    a.plot(grid, call(grid, days * DT)[1], color=colour, ls=style, lw=2.5, label=f"{days} days left")
a.set(title="Delta changes with price and time (strike $100)", xlabel="Stock price ($)", ylabel="Call delta")
a.legend(frameon=False)
bins = np.linspace(-8000, 3000, 111)
for name, colour in (("No hedge", ORANGE), ("Daily", BLUE)):
    w = np.full(PATHS, 100 / PATHS)
    b.hist(np.clip(results[name], bins[0], bins[-1]), bins=bins, weights=w, color=colour, alpha=0.8,
           label=f"{name} (std ${results[name].std():,.0f})")
b.set(title="Seller's P&L at expiry (lowest bar includes all worse)", xlabel="P&L ($)", ylabel="Share of paths (%)")
b.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig("option_delta.png")
