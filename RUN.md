# How to run the fresh btc-race session

The bot code must be written in a fresh, human-prompted `opencode` session so the
transcripts pass make.fun's gate. Do not use the orchestrator session.

```bash
cd /home/kozak/AI/builds/btc-race-20261130
opencode
```

Then paste the contents of `PROMPT.md` as your first message (or run
`opencode run "$(cat PROMPT.md)"`). The session should:

1. read the kit rules, SDK and dev data;
2. write `main.py` from scratch (hybrid: hold ~90% + 10 small round trips = 20 trades);
3. run `grade-local` until the dev PnL is positive and the guardrails are met;
4. commit in this directory.

When it finishes, tell the orchestrator the session is done. The orchestrator will:

- push the repo to GitHub (`matrixneoaiagent/btc-race-20261130`),
- bundle only that fresh session's transcripts,
- run `makefun check`, then the signed `submit` before **2026-11-30T15:00:00Z**.

Do not submit, sign, or touch wallets from the fresh session. The deadline is
15:00Z; the race starts 15:15Z.
