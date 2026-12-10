import json
from decimal import Decimal, ROUND_HALF_EVEN
from typing import Any

from verifier.edge_cases import generate_test_suite
from verifier.evaluator import evaluate_candidate


def buggy_float_candidate(trades: list[dict[str, Any]]) -> dict[str, float]:
    net_pos = 0.0
    pnl = 0.0
    fees = 0.0

    for t in trades:
        q = float(t["qty"])
        p = float(t["price"])
        r = float(t["fee_rate"])
        net_pos += q
        pnl -= q * p
        fees += abs(q) * p * r

    return {
        "net_position": round(net_pos, 4),
        "realized_pnl": round(pnl, 2),
        "total_fees": round(fees, 2),
    }


def compliant_decimal_candidate(trades: list[dict[str, Any]]) -> dict[str, Decimal]:
    if not trades:
        raise ValueError("Trades cannot be empty.")

    position = Decimal("0")
    pnl = Decimal("0")
    fees = Decimal("0")

    for t in trades:
        q = Decimal(str(t["qty"]))
        p = Decimal(str(t["price"]))
        r = Decimal(str(t["fee_rate"]))

        if q == 0 or p < 0 or r < 0:
            raise ValueError("Invalid trade values.")

        position += q
        pnl -= q * p
        fees += (abs(q) * p * r).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN)

    return {
        "net_position": position.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN),
        "realized_pnl": pnl.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN),
        "total_fees": fees.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN),
    }


def main() -> None:
    suite = generate_test_suite()

    print("=== Evaluating Buggy Float Candidate ===")
    print(json.dumps(evaluate_candidate(buggy_float_candidate, suite), indent=2))

    print("\n=== Evaluating Compliant Decimal Candidate ===")
    print(json.dumps(evaluate_candidate(compliant_decimal_candidate, suite), indent=2))


if __name__ == "__main__":
    main()