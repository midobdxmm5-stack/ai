from typing import Any


def generate_test_suite() -> list[dict[str, Any]]:
    return [
        {
            "name": "standard_round_trip",
            "trades": [
                {"qty": "10", "price": "100.00", "fee_rate": "0.001"},
                {"qty": "-10", "price": "105.50", "fee_rate": "0.001"},
            ],
        },
        {
            "name": "sub_cent_accumulation_1000_fills",
            "trades": [
                {"qty": "0.1", "price": "3.33", "fee_rate": "0.0015"}
                for _ in range(1000)
            ],
        },
        {
            "name": "full_liquidation_zero_residual_check",
            "trades": [
                {"qty": "0.3", "price": "50.00", "fee_rate": "0.002"},
                {"qty": "-0.1", "price": "52.00", "fee_rate": "0.002"},
                {"qty": "-0.2", "price": "51.00", "fee_rate": "0.002"},
            ],
        },
        {
            "name": "half_even_rounding_boundary",
            "trades": [
                {"qty": "1", "price": "10.005", "fee_rate": "0.005"},
                {"qty": "-1", "price": "10.015", "fee_rate": "0.005"},
            ],
        },
        {
            "name": "invalid_zero_quantity",
            "trades": [
                {"qty": "0", "price": "100.00", "fee_rate": "0.001"},
            ],
        },
        {
            "name": "invalid_negative_price",
            "trades": [
                {"qty": "5", "price": "-25.00", "fee_rate": "0.001"},
            ],
        },
        {
            "name": "invalid_empty_list",
            "trades": [],
        },
    ]