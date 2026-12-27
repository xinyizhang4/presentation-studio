"""Run the fictional classroom example. All inputs are teaching fixtures."""
import json
from pathlib import Path


def describe_space(capacity, occupied, age_seconds):
    """Demo rules: stale/invalid inputs never produce an available-seat count."""
    if (
        type(capacity) is not int
        or type(occupied) is not int
        or type(age_seconds) is not int
        or capacity <= 0
        or occupied < 0
        or occupied > capacity
        or age_seconds < 0
        or age_seconds > 180
    ):
        return {"status": "待更新", "free": None}
    free = capacity - occupied
    status = "已满" if free == 0 else "紧张" if free <= 5 else "可用"
    return {"status": status, "free": free}


def main():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    results = []
    for case in cases:
        actual = describe_space(
            case["capacity"], case["occupied"], case["age_seconds"]
        )
        expected = {
            "status": case["expected_status"],
            "free": case["expected_free"],
        }
        if actual != expected:
            raise AssertionError({"case": case["name"], "actual": actual, "expected": expected})
        results.append({**case, **actual, "passed": True})
    print(json.dumps({"data_kind": "fictional teaching fixtures", "passed": len(results), "total": len(cases), "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
