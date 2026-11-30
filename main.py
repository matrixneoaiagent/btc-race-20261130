"""Deterministic cbBTC/USDC hybrid bot for make.fun btc-race-4h-20261129-1500."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
CORE_CASH_PCT = 85
TARGET_ROUND_TRIPS = 10
CHURN_NOTIONAL_QUOTE = 105_000_000  # 105 USDC in micro-USDC (keeps sell > 100 USDC min)
FLAT_BAR_BPS = 8
MAX_CHURN_BAR_BPS = 20
SLIPPAGE_BPS = 100


class HybridRaceBot:
    """Holds an 85% core position and executes 10 flat-bar 105 USDC churn round trips."""

    def __init__(self) -> None:
        self.symbol = SYMBOL
        self.min_notional = 100_000_000
        self.core_done = False
        self.core_pending_cid: str | None = None
        self.churn_qty = 0
        self.churn_side: str | None = None
        self.churn_pending_cid: str | None = None
        self.round_trips_done = 0
        self.tradable_bars = 0

    def on_hello(self, state: makefun_bars.BarsState) -> None:
        self.min_notional = int(state.hello["fees"]["min_notional_quote_units"])
        if SYMBOL not in state.symbols and state.hello["symbols"]:
            self.symbol = state.hello["symbols"][0]["symbol"]

    def _process_fills(self, fills: list[dict]) -> None:
        for fill in fills:
            cid = fill["client_id"]
            status = fill["status"]
            if cid == self.core_pending_cid:
                self.core_pending_cid = None
                if status == "filled":
                    self.core_done = True
            elif cid == self.churn_pending_cid:
                side = self.churn_side
                self.churn_pending_cid = None
                self.churn_side = None
                if status == "filled":
                    qty = int(fill["qty"])
                    if side == "buy":
                        self.churn_qty += qty
                    elif side == "sell":
                        self.churn_qty = max(0, self.churn_qty - qty)
                        if self.churn_qty == 0:
                            self.round_trips_done += 1

    def _bar_for_symbol(self, batch: dict) -> dict | None:
        for bar in batch["bars"]:
            if bar["symbol"] == self.symbol:
                return bar
        return None

    def _is_churn_bar_eligible(self, bar: dict) -> bool:
        o_price = int(bar["o"])
        h_price = int(bar["h"])
        l_price = int(bar["l"])
        c_price = int(bar["c"])
        if o_price <= 0:
            return False
        body_num = abs(c_price - o_price) * makefun_bars.BPS
        if body_num <= FLAT_BAR_BPS * o_price:
            return True
        if self.tradable_bars >= 160:
            range_num = (h_price - l_price) * makefun_bars.BPS
            return body_num <= MAX_CHURN_BAR_BPS * o_price and range_num <= MAX_CHURN_BAR_BPS * o_price
        return False

    def _sell_qty_for_churn(self, state: makefun_bars.BarsState) -> int:
        held = state.positions.get(self.symbol)
        if held is None or held.qty <= 0:
            return 0
        qty = min(self.churn_qty, held.qty)
        if state.value(self.symbol, qty) >= self.min_notional:
            return qty
        if qty == held.qty:
            return qty
        if self.tradable_bars >= 200:
            close_price = state.close(self.symbol)
            if close_price and close_price > 0:
                min_qty = state.value(self.symbol, held.qty)
                if min_qty >= self.min_notional:
                    extra = (self.min_notional * held.qty + min_qty - 1) // min_qty
                    return min(held.qty, max(qty, extra))
        return 0

    def on_batch(self, state: makefun_bars.BarsState, batch: dict) -> list[dict]:
        self._process_fills(batch["fills"])

        if state.warming_up:
            return []

        bar = self._bar_for_symbol(batch)
        if bar is None:
            return []

        self.tradable_bars += 1

        # Wait for any in-flight order before placing the next one.
        if self.core_pending_cid is not None or self.churn_pending_cid is not None:
            return []

        # Step 1: Acquire the 85% core cbBTC position on the first tradable bar.
        if not self.core_done:
            room = state.weight_room(self.symbol)
            target_notional = state.cash * CORE_CASH_PCT // 100
            notional = min(target_notional, state.cash, room)
            if notional < self.min_notional:
                return []
            cid = state.client_id()
            self.core_pending_cid = cid
            return [
                {
                    "side": "buy",
                    "client_id": cid,
                    "symbol": self.symbol,
                    "notional_quote_units": notional,
                    "max_slippage_bps": SLIPPAGE_BPS,
                }
            ]

        # Step 2: Execute 10 flat-bar churn round trips using the remaining cash.
        if self.churn_qty > 0:
            if not self._is_churn_bar_eligible(bar):
                return []
            sell_qty = self._sell_qty_for_churn(state)
            if sell_qty <= 0:
                return []
            cid = state.client_id()
            self.churn_pending_cid = cid
            self.churn_side = "sell"
            return [
                {
                    "side": "sell",
                    "client_id": cid,
                    "symbol": self.symbol,
                    "qty": sell_qty,
                    "max_slippage_bps": SLIPPAGE_BPS,
                }
            ]

        if self.round_trips_done >= TARGET_ROUND_TRIPS:
            return []

        if not self._is_churn_bar_eligible(bar):
            return []

        room = state.weight_room(self.symbol)
        notional = min(CHURN_NOTIONAL_QUOTE, state.cash, room)
        if notional < self.min_notional:
            return []

        cid = state.client_id()
        self.churn_pending_cid = cid
        self.churn_side = "buy"
        return [
            {
                "side": "buy",
                "client_id": cid,
                "symbol": self.symbol,
                "notional_quote_units": notional,
                "max_slippage_bps": SLIPPAGE_BPS,
            }
        ]


def main() -> None:
    bot = HybridRaceBot()
    makefun_bars.run(bot.on_batch, on_hello=bot.on_hello)


if __name__ == "__main__":
    main()
