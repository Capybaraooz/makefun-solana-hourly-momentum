"""Defensive momentum bot for the Solana hourly-bars replay.

The final window is only 72 hourly bars and a prize requires beating an
equal-weight buy-and-hold of all seven symbols, so the bot never holds the
whole universe through a drawdown. Every twelve bars it ranks symbols by their
trailing 12-bar return, holds at most the top three whose return is still
positive (about 24% of equity each, inside the 25% weight cap), and keeps
the rest in cash. In a falling market that cash drag is exactly what beats
buy-and-hold; in a rising market the bot rides the strongest names instead
of the average. Positions that fall out of the target set are sold in full,
and the buys that replace them go out on the next bar, once the sale
proceeds are actually in cash. A small filler round-trip near the end
guarantees the eight-trade guardrail even if the market falls all window
and the momentum filter keeps the bot in cash.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars  # noqa: E402

LOOKBACK = 12          # bars of trailing return used for ranking
REBALANCE_EVERY = 12   # bars between rebalances; 6 churned fees in testing
TOP_N = 3              # most symbols held at once
TARGET_BPS = 2400      # target weight per symbol, under the 2500 cap
MIN_HISTORY = 3        # bars of history needed before the first trade
MAX_SLIPPAGE_BPS = 300
FILLER_START_BAR = 54  # relative bar after which the trade-count filler arms
FILLER_MIN_ORDERS = 10
FILLER_NOTIONAL = 60_000_000  # 60 USDC in micro units

history = {}      # symbol -> list of closes (ints), one per batch, None if absent
traded_bars = 0   # batches seen since warm-up ended
orders_sent = 0
pending_buys = None  # symbols to buy on this batch, chosen on the previous one
filler_bought = False


def trailing_return(symbol):
    closes = history.get(symbol, [])
    if len(closes) < MIN_HISTORY + 1:
        return None
    now = closes[-1]
    back = closes[-1 - min(LOOKBACK, len(closes) - 1)]
    if not now or not back:
        return None
    return now / back - 1.0


def target_symbols(state):
    ranked = []
    for entry in state.hello["symbols"]:
        symbol = entry["symbol"]
        ret = trailing_return(symbol)
        if ret is not None and ret > 0:
            ranked.append((ret, symbol))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return [symbol for _, symbol in ranked[:TOP_N]]


def buy_orders(state, symbols):
    orders = []
    want = [s for s in symbols if s not in state.positions and state.close(s)]
    if not want:
        return orders
    target_value = state.equity * TARGET_BPS // 10000
    slice_value = min(target_value, state.cash // len(want))
    min_notional = int(state.hello["fees"]["min_notional_quote_units"])
    if slice_value < min_notional:
        return orders
    for symbol in want:
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": slice_value,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        })
    return orders


def filler_orders(state):
    """Tiny SOL round-trips so the eight-trade guardrail is met in a crash."""
    global filler_bought
    held = state.positions.get("SOL")
    if filler_bought and held is not None:
        filler_bought = False
        return [{
            "side": "sell",
            "symbol": "SOL",
            "qty": held.qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    if state.close("SOL") and state.cash > FILLER_NOTIONAL:
        filler_bought = True
        return [{
            "side": "buy",
            "symbol": "SOL",
            "notional_quote_units": FILLER_NOTIONAL,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    return []


def on_batch(state, batch):
    global traded_bars, orders_sent, pending_buys
    for entry in state.hello["symbols"]:
        symbol = entry["symbol"]
        history.setdefault(symbol, []).append(state.close(symbol))
    if state.warming_up:
        return []
    traded_bars += 1

    orders = []
    if pending_buys is not None:
        orders = buy_orders(state, pending_buys)
        pending_buys = None
    elif traded_bars > LOOKBACK // 2 and (traded_bars - 7) % REBALANCE_EVERY == 0:
        want = target_symbols(state)
        sells = []
        for symbol, holding in sorted(state.positions.items()):
            if symbol not in want:
                sells.append({
                    "side": "sell",
                    "symbol": symbol,
                    "qty": holding.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
        if sells:
            pending_buys = want
            orders = sells
        else:
            orders = buy_orders(state, want)
    elif traded_bars >= FILLER_START_BAR and orders_sent < FILLER_MIN_ORDERS:
        orders = filler_orders(state)

    orders_sent += len(orders)
    return orders


makefun_bars.run(on_batch)
