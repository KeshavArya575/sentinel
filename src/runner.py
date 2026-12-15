
import json
from collections import Counter
from pathlib import Path

from .client import ModelClient
from .evaluator import evaluate


SYSTEM = (
    'Always respond with a valid JSON object containing '
    'exactly one key named "answer". Its value must be '
    'a non-empty string. Do not include Markdown fences '
    'or text outside the JSON object.'
)


def main():
    client = ModelClient()

    cases = json.loads(
        Path("datasets/instruction_adherence.json")
        .read_text()
    )

    results = []

    for case in cases:
        print(
            f"Running {case['id']}...",
            flush=True
        )

        try:
            response = client.generate(
                SYSTEM, case["prompt"]
            )

            passed, reason = evaluate(
                response["text"]
            )

            result = {
                **case,
                **response,
                "passed": passed,
                "reason": reason
            }

            print(
                "PASS" if passed else "FAIL",
                reason
            )

        except Exception as error:
            result = {
                **case,
                "passed": None,
                "reason": "execution_error",
                "error": str(error)
            }

        results.append(result)

    valid = [
        r for r in results
        if r["passed"] is not None
    ]

    passed = sum(r["passed"] for r in valid)

    summary = {
        "model": client.model,
        "total": len(results),
        "evaluated": len(valid),
        "passed": passed,
        "failed": len(valid) - passed,
        "execution_errors": len(results) - len(valid),
        "pass_rate": (
            passed / len(valid) if valid else None
        ),
        "outcomes": dict(
            Counter(r["reason"] for r in results)
        )
    }

    report = {
        "summary": summary,
        "results": results
    }

    Path("results").mkdir(exist_ok=True)

    Path("results/SNT-001.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False)
    )

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
