import json
import math
from typing import Any


def estimated_tokens(value: Any) -> int:
    """Explicit byte-based estimate, not a claim about any vendor tokenizer."""
    return math.ceil(
        len(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        )
        / 4
    )
