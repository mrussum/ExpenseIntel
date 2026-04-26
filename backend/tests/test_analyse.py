"""Integration tests for the /api/analyse endpoint — IT-01 through IT-07."""
import asyncio
from unittest.mock import MagicMock

import pytest
from anthropic import APITimeoutError

from app.models.expense import ExpenseCategory, ExpenseExtraction, LineItem, PolicyFlag
from app.services.claude_service import ClaudeService, ClaudeServiceError


VALID_FIXTURE = ExpenseExtraction(
    vendor="Nobu London",
    date="2025-03-14",
    amount_total=198.00,
    amount_subtotal=165.00,
    vat_amount=33.00,
    vat_rate=20,
    currency="GBP",
    category=ExpenseCategory.meals,
    line_items=[LineItem(description="Black Cod Miso", amount=42.00)],
    payment_method="Visa **** 4521",
    flags=[PolicyFlag.MULTI_PERSON],  # AI-only flag
    confidence=0.96,
    summary="Dinner for 3 at Nobu London.",
)


# ---- IT-01: Valid receipt → AnalyseResponse(success=True) ----
def test_it01_valid_receipt(app_client):
    client, mock_svc = app_client
    mock_svc.extract.return_value = VALID_FIXTURE

    resp = client.post("/api/analyse", json={"text": "Some receipt text 12345"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["vendor"] == "Nobu London"
    assert "OVER_POLICY_LIMIT" in body["data"]["flags"]
    assert "MULTI_PERSON" in body["data"]["flags"]
    assert isinstance(body["latency_ms"], int)


# ---- IT-02: Markdown-fenced JSON parsed by service ----
def test_it02_markdown_wrapped_handled_by_parser():
    """The parser strategy must strip ```json fences. This tests the parser
    behaviour directly — the service's call to parse_claude_json wraps it."""
    from app.utils.json_parser import parse_claude_json
    raw = '```json\n{"vendor": "Test", "amount_total": 10.0, "category": "meals", "confidence": 0.5, "summary": "x"}\n```'
    parsed = parse_claude_json(raw)
    assert parsed["vendor"] == "Test"
    assert parsed["amount_total"] == 10.0


# ---- IT-03: Claude API timeout ----
def test_it03_claude_timeout(app_client):
    client, mock_svc = app_client
    mock_svc.extract.side_effect = ClaudeServiceError("Claude API timed out")

    resp = client.post("/api/analyse", json={"text": "Some receipt text 12345"})
    assert resp.status_code == 200  # envelope returned, not raised
    body = resp.json()
    assert body["success"] is False
    assert "timed out" in body["error"].lower()
    assert isinstance(body["latency_ms"], int)


# ---- IT-04: Claude returns malformed JSON / refusal ----
def test_it04_claude_malformed(app_client):
    client, mock_svc = app_client
    mock_svc.extract.side_effect = ClaudeServiceError("Could not parse Claude response")

    resp = client.post("/api/analyse", json={"text": "Some receipt text 12345"})
    body = resp.json()
    assert body["success"] is False
    assert body["data"] is None
    assert "parse" in body["error"].lower()


# ---- IT-05: Input too short ----
def test_it05_input_too_short(app_client):
    client, _ = app_client
    resp = client.post("/api/analyse", json={"text": "abc"})  # 3 chars < 10
    assert resp.status_code == 422


# ---- IT-06: Input too long ----
def test_it06_input_too_long(app_client):
    client, _ = app_client
    huge = "x" * 10001
    resp = client.post("/api/analyse", json={"text": huge})
    assert resp.status_code == 422


# ---- IT-07: Concurrent 10 requests ----
def test_it07_concurrent_requests(app_client):
    client, mock_svc = app_client
    mock_svc.extract.return_value = VALID_FIXTURE

    # TestClient is sync — fire 10 in rapid succession; they should all succeed
    # under the 30/min rate limit.
    payload = {"text": "Some receipt text 12345"}
    results = [client.post("/api/analyse", json=payload) for _ in range(10)]
    assert all(r.status_code == 200 for r in results)
    assert all(r.json()["success"] is True for r in results)


# ---- Health & policy endpoints ----
def test_health_ok(app_client):
    client, _ = app_client
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["version"]


def test_policy_returned(app_client):
    client, _ = app_client
    resp = client.get("/api/policy")
    assert resp.status_code == 200
    body = resp.json()
    assert "categories" in body
    assert body["categories"]["meals"]["limit_gbp"] == 50


# ---- Claude service: timeout exception mapping ----
def test_claude_service_timeout_mapped():
    """When the Anthropic client raises APITimeoutError, the service raises
    ClaudeServiceError with a recognisable message."""
    fake_client = MagicMock()
    fake_request = MagicMock()
    fake_client.messages.create.side_effect = APITimeoutError(request=fake_request)

    svc = ClaudeService(client=fake_client, model="m", max_tokens=64)
    with pytest.raises(ClaudeServiceError) as exc:
        svc.extract("some receipt text long enough")
    assert "timed out" in str(exc.value).lower()


def test_claude_service_parses_response():
    """When the Anthropic client returns clean JSON, the service returns an
    ExpenseExtraction."""
    payload = (
        '{"vendor":"Test","amount_total":12.0,"category":"other","'
        'currency":"GBP","line_items":[{"description":"x","amount":12.0}],'
        '"flags":[],"confidence":0.9,"summary":"x"}'
    )
    msg = MagicMock()
    msg.content = [MagicMock(text=payload)]

    fake_client = MagicMock()
    fake_client.messages.create.return_value = msg

    svc = ClaudeService(client=fake_client, model="m", max_tokens=64)
    result = svc.extract("a receipt long enough to pass length validation")
    assert result.vendor == "Test"
    assert result.amount_total == 12.0
    assert result.category == ExpenseCategory.other
