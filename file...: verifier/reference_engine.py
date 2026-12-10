from decimal import Decimal, ROUND_HALF_EVEN
from typing import Any


def exact_fee_settlement(trades: list[dict[str, Any]]) -> dict[str, Decimal]:
    if not isinstance(trades, list) or len(trades) == 0:
        raise ValueError("Trades list must be a non-empty list.")

    net_position = Decimal("0")
    realized_pnl = Decimal("0")
    total_fees = Decimal("0")
    required_keys = {"qty", "price", "fee_rate"}

    for idx, trade in enumerate(trades):
        if not required_keys.issubset(trade.keys()):
            raise ValueError(f"Trade at index {idx} is missing required keys.")

        qty = Decimal(str(trade["qty"]))
        price = Decimal(str(trade["price"]))
        fee_rate = Decimal(str(trade["fee_rate"]))

        if qty == Decimal("0"):
            raise ValueError(f"Trade at index {idx} has zero quantity.")
        if price < Decimal("0") or fee_rate < Decimal("0"):
            raise ValueError(f"Trade at index {idx} has negative price or fee_rate.")

        notional = abs(qty) * price
        fee = (notional * fee_rate).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)

        net_position += qty
        realized_pnl -= qty * price
        total_fees += fee

    return {
        "net_position": net_position.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN),
        "realized_pnl": realized_pnl.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN),
        "total_fees": total_fees.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN),
    }