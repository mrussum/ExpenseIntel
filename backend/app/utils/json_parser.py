"""Defensive JSON parser implementing the 3-strategy pipeline from spec §9.3."""
import json
import re
from typing import Any


class JsonParseError(Exception):
    """Raised when all parse strategies fail."""


def parse_claude_json(raw: str) -> Any:
    """
    Try three strategies in sequence:
      1. Direct json.loads on raw text
      2. Strip markdown fences (```json ... ```) and retry
      3. Regex-extract first balanced {...} block and retry

    Raises JsonParseError if all three fail.
    """
    if not raw or not raw.strip():
        raise JsonParseError("Empty response")

    # Strategy 1: direct
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Strategy 2: strip code fences
    stripped = re.sub(r"^```(?:json)?\s*\n?", "", raw.strip(), flags=re.IGNORECASE)
    stripped = re.sub(r"\n?```\s*$", "", stripped)
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    # Strategy 3: extract first balanced brace block
    block = _extract_first_json_object(raw)
    if block:
        try:
            return json.loads(block)
        except json.JSONDecodeError:
            pass

    raise JsonParseError("Could not parse Claude response as JSON")


def _extract_first_json_object(text: str) -> str:
    """Walk the string and return the first balanced {...} substring."""
    start = text.find("{")
    if start == -1:
        return ""
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        ch = text[i]
        if escape:
            escape = False
            continue
        if ch == "\\":
            escape = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start : i + 1]
    return ""
