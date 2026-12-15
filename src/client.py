import json
import urllib.request


class ModelClient:
    def __init__(self, model="qwen2.5:7b"):
        self.model = model
        self.url = "http://127.0.0.1:11434/api/chat"

    def generate(self, system, user, seed=42):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            "stream": False,
            "format": {
                "type": "object",
                "properties": {
                    "answer": {
                        "type": "string"
                    }
                },
                "required": ["answer"],
                "additionalProperties": False
            },
            "options": {
                "temperature": 0,
                "seed": seed,
                "num_ctx": 4096,
                "num_predict": 256
            }
        }

        request = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(
            request, timeout=300
        ) as response:
            result = json.load(response)

        return {
            "text": result["message"]["content"],
            "tokens": result.get("eval_count"),
            "duration": result.get("total_duration", 0) / 1e9,
            "done_reason": result.get("done_reason")
        }