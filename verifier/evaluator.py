from decimal import Decimal, InvalidOperation
from typing import Any, Callable
from verifier.reference_engine import exact_fee_settlement


def evaluate_candidate(
    candidate_fn: Callable[[list[dict[str, Any]]], dict[str, Any]],
    test_suite: list[dict[str, Any]],
) -> dict[str, Any]:
    report: dict[str, Any] = {
        "verdict": "PASS",
        "total_cases": len(test_suite),
        "passed": 0,
        "failed": 0,
        "failures": [],
    }

    for case in test_suite:
        case_name = case["name"]
        trades = case["trades"]

        expected_error = False
        expected_output: dict[str, Decimal] = {}
        try:
            expected_output = exact_fee_settlement(trades)
        except ValueError:
            expected_error = True

        if expected_error:
            try:
                candidate_fn(trades)
                report["verdict"] = "CRITICAL_FAIL"
                report["failed"] += 1
                report["failures"].append(
                    {
                        "case": case_name,
                        "reason": "Expected ValueError on invalid input, but candidate returned a value.",
                    }
                )
            except ValueError:
                report["passed"] += 1
            except Exception as exc:
                report["verdict"] = "CRITICAL_FAIL"
                report["failed"] += 1
                report["failures"].append(
                    {
                        "case": case_name,
                        "reason": f"Expected ValueError, but raised {type(exc).__name__}: {exc}",
                    }
                )
            continue

        try:
            actual_output = candidate_fn(trades)
            if not isinstance(actual_output, dict):
                raise TypeError("Candidate output must be a dictionary.")

            mismatch_found = False
            for key, expected_val in expected_output.items():
                if key not in actual_output:
                    report["verdict"] = "CRITICAL_FAIL"
                    report["failed"] += 1
                    report["failures"].append(
                        {
                            "case": case_name,
                            "reason": f"Missing required output key: '{key}'.",
                        }
                    )
                    mismatch_found = True
                    break

                try:
                    actual_val = Decimal(str(actual_output[key]))
                except InvalidOperation:
                    report["verdict"] = "CRITICAL_FAIL"
                    report["failed"] += 1
                    report["failures"].append(
                        {
                            "case": case_name,
                            "reason": f"Non-numeric output for '{key}': {actual_output[key]}",
                        }
                    )
                    mismatch_found = True
                    break

                if actual_val != expected_val:
                    report["verdict"] = "CRITICAL_FAIL"
                    report["failed"] += 1
                    report["failures"].append(
                        {
                            "case": case_name,
                            "reason": (
                                f"Precision/Logic mismatch on '{key}': "
                                f"expected {expected_val}, got {actual_val}"
                            ),
                        }
                    )
                    mismatch_found = True
                    break

            if not mismatch_found:
                report["passed"] += 1

        except Exception as exc:
            report["verdict"] = "CRITICAL_FAIL"
            report["failed"] += 1
            report["failures"].append(
                {
                    "case": case_name,
                    "reason": f"Unhandled runtime exception: {type(exc).__name__}: {exc}",
                }
            )

    return report