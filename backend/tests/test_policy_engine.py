"""Unit tests for the policy engine — UT-01 through UT-08 (spec §11.1)."""
import pytest

from app.models.expense import (
    ExpenseCategory,
    ExpenseExtraction,
    LineItem,
    PolicyFlag,
)


def make_extraction(
    category: ExpenseCategory,
    amount_total: float,
    *,
    vat_amount=20.0,
    line_items=None,
    ai_flags=None,
    summary="",
    vendor="Test Vendor",
) -> ExpenseExtraction:
    return ExpenseExtraction(
        vendor=vendor,
        date="2025-03-14",
        amount_total=amount_total,
        amount_subtotal=amount_total - (vat_amount or 0),
        vat_amount=vat_amount,
        vat_rate=20 if vat_amount else None,
        currency="GBP",
        category=category,
        line_items=line_items or [],
        flags=ai_flags or [],
        confidence=0.9,
        summary=summary or f"Test {category.value} expense.",
    )


# ---- UT-01: Meals £198, alcohol present, 3 covers ----
def test_ut01_meals_198_alcohol_multiperson(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.meals,
        198.00,
        line_items=[
            LineItem(description="Black Cod Miso", amount=42.00),
            LineItem(description="Bottle of Sake", amount=35.00),
            LineItem(description="2x Mojito", amount=24.00),
        ],
        ai_flags=[PolicyFlag.MULTI_PERSON],
        summary="Dinner for 3 covers at Nobu London.",
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.OVER_POLICY_LIMIT in result.flags
    assert PolicyFlag.ALCOHOL_INCLUDED in result.flags
    assert PolicyFlag.MULTI_PERSON in result.flags
    assert PolicyFlag.REQUIRES_APPROVAL in result.flags


# ---- UT-02: Train ticket £67.50 → no flags ----
def test_ut02_train_67_50_no_flags(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.travel,
        67.50,
        vat_amount=11.25,
        line_items=[LineItem(description="Adult Anytime Single", amount=67.50)],
        summary="Train ticket London → Edinburgh.",
    )
    result = policy_engine.apply(extraction)
    assert result.flags == []


# ---- UT-03: Hotel £411 with minibar ----
def test_ut03_hotel_411_minibar(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.accommodation,
        411.00,
        line_items=[
            LineItem(description="Room (2 nights)", amount=360.00),
            LineItem(description="Minibar — Drinks", amount=12.50),
            LineItem(description="Spa Treatment", amount=45.00),
        ],
        summary="2 nights at Premier Park Hotel Manchester.",
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.OVER_POLICY_LIMIT in result.flags
    assert PolicyFlag.PERSONAL_ITEMS in result.flags
    assert PolicyFlag.REQUIRES_APPROVAL in result.flags


# ---- UT-04: Equipment £450 → no flags ----
def test_ut04_equipment_450_no_flags(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.equipment,
        450.00,
        line_items=[LineItem(description="Bluetooth keyboard", amount=450.00)],
    )
    result = policy_engine.apply(extraction)
    assert result.flags == []


# ---- UT-05: Equipment £550 ----
def test_ut05_equipment_550(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.equipment,
        550.00,
        line_items=[LineItem(description="External monitor", amount=550.00)],
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.OVER_POLICY_LIMIT in result.flags
    assert PolicyFlag.REQUIRES_APPROVAL in result.flags


# ---- UT-06: Receipt with no VAT ----
def test_ut06_missing_vat(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.travel,
        50.00,
        vat_amount=None,
        line_items=[LineItem(description="Taxi fare", amount=50.00)],
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.MISSING_VAT in result.flags


# ---- UT-07: Meals exactly £50.00 → no flags (boundary) ----
def test_ut07_meals_exactly_50(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.meals,
        50.00,
        vat_amount=8.33,
        line_items=[LineItem(description="Lunch sandwich", amount=50.00)],
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.OVER_POLICY_LIMIT not in result.flags
    assert PolicyFlag.REQUIRES_APPROVAL not in result.flags


# ---- UT-08: Meals £50.01 → OVER_POLICY_LIMIT (boundary) ----
def test_ut08_meals_50_01(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.meals,
        50.01,
        vat_amount=8.34,
        line_items=[LineItem(description="Lunch sandwich", amount=50.01)],
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.OVER_POLICY_LIMIT in result.flags
    # 50.01 < 100 (requires_approval_above for meals), so REQUIRES_APPROVAL should NOT fire
    assert PolicyFlag.REQUIRES_APPROVAL not in result.flags


# ---- Bonus: keyword-based alcohol detection works without AI flag ----
def test_alcohol_detected_by_keyword_alone(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.meals,
        45.00,
        vat_amount=7.50,
        line_items=[
            LineItem(description="Sandwich", amount=20.00),
            LineItem(description="Glass of wine", amount=8.50),
        ],
        ai_flags=[],
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.ALCOHOL_INCLUDED in result.flags


# ---- Bonus: AI-only MULTI_PERSON pass-through ----
def test_multi_person_ai_only(policy_engine):
    extraction = make_extraction(
        ExpenseCategory.meals,
        45.00,
        vat_amount=7.50,
        line_items=[LineItem(description="Sandwich", amount=45.00)],
        ai_flags=[PolicyFlag.MULTI_PERSON],
    )
    result = policy_engine.apply(extraction)
    assert PolicyFlag.MULTI_PERSON in result.flags


# ---- JSON parser unit tests ----
class TestJsonParser:
    """Tests for the defensive 3-strategy parser."""

    def test_direct_parse(self):
        from app.utils.json_parser import parse_claude_json
        assert parse_claude_json('{"a": 1}') == {"a": 1}

    def test_strips_markdown_fences(self):
        from app.utils.json_parser import parse_claude_json
        raw = '```json\n{"a": 1}\n```'
        assert parse_claude_json(raw) == {"a": 1}

    def test_strips_plain_fences(self):
        from app.utils.json_parser import parse_claude_json
        raw = '```\n{"a": 1}\n```'
        assert parse_claude_json(raw) == {"a": 1}

    def test_extracts_first_object(self):
        from app.utils.json_parser import parse_claude_json
        raw = 'Sure, here you go: {"a": 1, "b": [1,2]} hope that helps!'
        assert parse_claude_json(raw) == {"a": 1, "b": [1, 2]}

    def test_handles_braces_in_strings(self):
        from app.utils.json_parser import parse_claude_json
        raw = '{"note": "uses { and } characters", "n": 2}'
        assert parse_claude_json(raw) == {"note": "uses { and } characters", "n": 2}

    def test_raises_on_garbage(self):
        from app.utils.json_parser import parse_claude_json, JsonParseError
        with pytest.raises(JsonParseError):
            parse_claude_json("Sorry, I cannot do that.")

    def test_raises_on_empty(self):
        from app.utils.json_parser import parse_claude_json, JsonParseError
        with pytest.raises(JsonParseError):
            parse_claude_json("")
