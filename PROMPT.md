Write `main.py` from scratch: a deterministic Python 3.13 bot for make.fun's
`btc-race-4h-20261129-1500` (paper trading cbBTC/USDC, 1-minute bars, 1,000 USDC
start, deadline 2026-11-30T15:00Z).

Read first, in this order:
1. `/tmp/opencode/btc_kit/btc-race-4h-20261129-1500-kit/RULES.txt` — protocol,
   fees (4 bps + 0.04% pool + 2 bps slippage + price impact), caps, dev gate
   (net PnL > 0), guardrails (at least 20 trades, max drawdown ≤ 25%), prizes.
2. `/tmp/opencode/btc_kit/btc-race-4h-20261129-1500-kit/sdk/makefun_bars.py` — the
   Python shim; use it from `vendor/makefun_bars.py` (already copied).
3. `/tmp/opencode/btc_kit/btc-race-4h-20261129-1500-kit/protocol.schema.json` and
   `dataset/` — the message schema and the dev window (1,440 one-minute bars).

Measured dev-window facts (from the kit's own baselines, so trust them):
- buy-and-hold: **+6.39 USDC**, 1 trade — passes the dev gate, fails the 20-trade guardrail.
- momentum: +6.06 USDC, 1 trade — same.
- ema-cross: −91.37 USDC, 55 trades — fails the dev gate.
- adx-momentum: −43.26 USDC, 31 trades — fails.
- rsi-bollinger: −41.12 USDC, 20 trades — fails.
The dev window trends up (+1.05%) and every frequent-trading baseline loses its
edge to the ~26 bps round trip. So use a hybrid that keeps the trend and still
meets the 20-trade guardrail.

Strategy to implement (write your own code; do not copy the kit's baselines):
- On the first tradable batch, buy cbBTC with ~90% of the cash (notional
  `cash * 9 // 10`, at least 100 USDC), `max_slippage_bps` 100. Hold it.
- Keep ~10% of the cash for **10 round trips of at least 100 USDC** (20 filled
  orders: 10 buys + 10 sells) spread through the window. Do a round trip only
  when the last bar is flat (open == close == high == low) or nearly flat
  (|close/open − 1| < 5 bps), so the churn costs fees but almost no impact.
  Buy 100 USDC, then sell the whole 100-USDC position on the next eligible flat
  bar; repeat until 10 round trips are done. Never sell the core 90% holding.
- If flat bars are scarce, use the quietest bars (smallest high−low range) for
  the churn; never churn on a bar with a >20 bps move.
- At the end the harness flattens everything at the last close; the core holding
  is sold automatically.
- Deterministic only: no clock, no environment, no unseeded random. Run twice and
  the action logs must match byte for byte.
- Guardrails: at least 20 own filled orders on the race window (the final flatten
  does not count), max drawdown ≤ 25%.

Backtest on the dev window with the kit's local grader:

```
cd /tmp/opencode/btc_kit/btc-race-4h-20261129-1500-kit
node cli/makefun.mjs grade-local --kit . --bot /home/kozak/AI/builds/btc-race-20261130 --driver docker
```

Iterate until the dev grade is `dev_profitable` (net PnL > 0) **and** the
guardrails are met (trades ≥ 20, drawdown ≤ 25%). Print the final net PnL,
trades and max drawdown. If the hybrid is not profitable, adjust the churn
fraction (5–15%), the number of round trips (10–12) and the flat-bar threshold;
do not switch to a high-frequency strategy that the baselines show losing.

Then:
- `python3 -m py_compile main.py`
- commit the result in `/home/kozak/AI/builds/btc-race-20261130` (do not push; the
  orchestrator handles the public repo and the signed submit).
- Do not submit, sign, or touch wallets. Do not upload any other session.
