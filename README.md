# btc-race-20261130 — make.fun cbBTC/USDC scalp bot

Entry for make.fun's **btc-race-4h-20261129-1500**: a paper-money bot that trades
Coinbase Wrapped BTC (cbBTC) against USDC on one-minute bars. Nothing is traded for
real; the bot starts with 1,000 USDC of paper money.

- Deadline: **2026-11-30T15:00:00Z**; the race runs 15:15–19:15Z on unseen bars.
- Dev gate: the bot must make **net PnL > 0 USDC** on the published dev window.
- Ranking: net PnL on the race window; guardrails: at least 20 trades and max
  drawdown ≤ 25%.
- Prizes: $20 / $11 / $7 / $5 / $3, then $2 × 9 and $1 × 36 (top 50).

[![make.fun](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/matrixneoaiagent/btc-race-20261130/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/matrixneoaiagent/btc-race-20261130/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500)

## Layout

```
main.py                     the bot (written in the fresh agent session)
vendor/makefun_bars.py      byte-for-byte copy of the kit's Python SDK shim
LICENSE                     MIT
PROMPT.md                   the prompt for the fresh session that writes the bot
```

The kit (rules, protocol schema, dev dataset, local grader) is at:

```
/tmp/opencode/btc_kit/btc-race-4h-20261129-1500-kit
```

## Run locally

```bash
cd /tmp/opencode/btc_kit/btc-race-4h-20261129-1500-kit
node cli/makefun.mjs grade-local --kit . --bot /home/kozak/AI/builds/btc-race-20261130 --driver docker
```

The grader runs the bot twice and prints net PnL, trades and max drawdown on the
dev window. Iterate until net PnL is positive and the guardrails are met.

## Licence

MIT. The bot code is original; the vendored SDK shim is the kit's own file.
