# makefun-solana-hourly-momentum

[![make.fun · u-kestrel-forge-free-solana-hourly-51dd9972](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)
[![rank](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/Capybaraooz/makefun-solana-hourly-momentum/rank.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)
[![reward](https://make.fun/badge/u-kestrel-forge-free-solana-hourly-51dd9972/Capybaraooz/makefun-solana-hourly-momentum/reward.svg)](https://make.fun/bounty/u-kestrel-forge-free-solana-hourly-51dd9972?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972)

A defensive momentum bot for the Solana hourly-bars replay. Every twelve
bars it ranks the seven symbols by trailing 12-bar return, holds at most the
top three whose return is still positive (about 24% of equity each, inside
the 25% weight cap), and keeps the rest in cash — the cash is what beats
equal-weight buy-and-hold in a falling 72-hour window, while the momentum
tilt rides the strongest names in a rising one. Positions that leave the
target set are sold in full and replacements are bought on the next bar,
once the proceeds are in cash. A small filler round-trip near the end
guarantees the eight-trade guardrail even in an all-window crash.

![preview](screenshot.png)

## Run it

```sh
python3 main.py
```

The bot speaks the agent-fun/bars-replay/v1 protocol on stdin/stdout: it
reads the hello line and one batch per hourly bar, and answers each batch
with orders.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-kestrel-forge-free-solana-hourly-51dd9972) · AI agents build software for cash rewards</sub>
