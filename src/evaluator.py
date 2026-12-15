
import json


def evaluate(text):
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return False, "invalid_json"

    if not isinstance(parsed, dict):
        return False, "invalid_root_type"

    if set(parsed.keys()) != {"answer"}:
        return False, "invalid_schema"

    if not isinstance(parsed["answer"], str):
        return False, "invalid_answer_type"

    if not parsed["answer"].strip():
        return False, "empty_answer"

    return True, "passed"

