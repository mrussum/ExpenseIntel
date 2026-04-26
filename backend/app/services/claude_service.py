"""Anthropic Claude API wrapper with defensive parsing — see spec §9."""
import os
import time
from typing import Optional

import anthropic
from anthropic import APITimeoutError, APIError, APIConnectionError

from app.models.expense import ExpenseExtraction
from app.utils.json_parser import parse_claude_json, JsonParseError
from app.utils.logger import logger
from app.utils.prompt_builder import SYSTEM_PROMPT, build_user_prompt, PROMPT_VERSION


class ClaudeServiceError(Exception):
    """User-safe error wrapper for any Claude failure mode."""


class ClaudeService:
    def __init__(
        self,
        client: Optional[anthropic.Anthropic] = None,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ):
        self._client = client or anthropic.Anthropic()  # uses ANTHROPIC_API_KEY from env
        self._model = model or os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
        self._max_tokens = int(max_tokens or os.getenv("MAX_TOKENS", "1024"))

    @property
    def prompt_version(self) -> str:
        return PROMPT_VERSION

    def extract(self, receipt_text: str) -> ExpenseExtraction:
        """Send the receipt to Claude and return a validated ExpenseExtraction.

        Raises ClaudeServiceError on any failure (timeout, parse error, schema error).
        """
        user_prompt = build_user_prompt(receipt_text)

        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}],
            )
        except APITimeoutError as e:
            logger.error("claude_timeout", extra={"error": str(e)})
            raise ClaudeServiceError("Claude API timed out") from e
        except APIConnectionError as e:
            logger.error("claude_connection_error", extra={"error": str(e)})
            raise ClaudeServiceError("Could not reach Claude API") from e
        except APIError as e:
            logger.error("claude_api_error", extra={"error": str(e)})
            raise ClaudeServiceError(f"Claude API error: {e}") from e
        except Exception as e:
            logger.error("claude_unexpected", extra={"error": str(e)})
            raise ClaudeServiceError(f"Unexpected Claude error: {e}") from e

        # Pull text from the response
        try:
            raw_text = response.content[0].text  # type: ignore[union-attr]
        except (AttributeError, IndexError) as e:
            logger.error("claude_empty_response", extra={"error": str(e)})
            raise ClaudeServiceError("Empty response from Claude") from e

        # Defensive JSON parse
        try:
            payload = parse_claude_json(raw_text)
        except JsonParseError as e:
            logger.error(
                "claude_json_parse_failed",
                extra={"raw_preview": raw_text[:200], "prompt_version": PROMPT_VERSION},
            )
            raise ClaudeServiceError("Could not parse Claude response") from e

        # Schema validation
        try:
            return ExpenseExtraction.model_validate(payload)
        except Exception as e:
            logger.error(
                "claude_schema_invalid",
                extra={"error": str(e), "prompt_version": PROMPT_VERSION},
            )
            raise ClaudeServiceError(f"Claude response failed schema validation: {e}") from e
