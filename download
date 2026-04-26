"""Policy rules engine — applies deterministic and keyword-based flags
to an ExpenseExtraction returned by Claude.

Design (from spec §9 + flag semantics):
  * AMOUNT-BASED flags (OVER_POLICY_LIMIT, REQUIRES_APPROVAL) — deterministic;
    we always compute these from policy.json and ignore any AI-set values.
  * MISSING_VAT — deterministic; based on vat_amount being null/zero.
  * LANGUAGE-JUDGMENT flags (ALCOHOL_INCLUDED, PERSONAL_ITEMS) — UNION of
    AI-set flags and keyword matches against line items and summary.
    Keyword detection catches what the AI misses; AI catches what keywords miss.
  * MULTI_PERSON — AI-only. The model has to read context to decide this;
    we trust whatever it returned.
"""
import json
from pathlib import Path
from typing import Dict, List, Set

from app.models.expense import ExpenseExtraction, PolicyFlag


class PolicyEngine:
    def __init__(self, policy_path: str):
        path = Path(policy_path)
        if not path.exists():
            raise FileNotFoundError(f"policy.json not found at {policy_path}")
        with open(path, "r") as f:
            self._policy: Dict = json.load(f)
        self._validate_policy()

    def _validate_policy(self) -> None:
        for required in ("version", "categories", "global_rules"):
            if required not in self._policy:
                raise ValueError(f"policy.json missing top-level key: {required}")
        for cat in ("meals", "travel", "accommodation", "equipment", "other"):
            if cat not in self._policy["categories"]:
                raise ValueError(f"policy.json missing category: {cat}")

    @property
    def policy(self) -> Dict:
        return self._policy

    def apply(self, extraction: ExpenseExtraction) -> ExpenseExtraction:
        """Return a new extraction with the canonical flag set."""
        flags: Set[PolicyFlag] = set()

        # ---- Trust AI for MULTI_PERSON ----
        if PolicyFlag.MULTI_PERSON in extraction.flags:
            flags.add(PolicyFlag.MULTI_PERSON)

        # ---- Language-judgment flags: union of AI + keyword detection ----
        if PolicyFlag.ALCOHOL_INCLUDED in extraction.flags or self._has_alcohol(extraction):
            flags.add(PolicyFlag.ALCOHOL_INCLUDED)
        if PolicyFlag.PERSONAL_ITEMS in extraction.flags or self._has_personal(extraction):
            flags.add(PolicyFlag.PERSONAL_ITEMS)

        # ---- Deterministic flags ----
        cat_cfg = self._policy["categories"].get(extraction.category.value)
        if cat_cfg:
            limit = float(cat_cfg["limit_gbp"])
            approval_above = float(cat_cfg["requires_approval_above"])
            if extraction.amount_total > limit:
                flags.add(PolicyFlag.OVER_POLICY_LIMIT)
            if extraction.amount_total > approval_above:
                flags.add(PolicyFlag.REQUIRES_APPROVAL)

        if self._policy["global_rules"].get("vat_required", False):
            if extraction.vat_amount is None or extraction.vat_amount == 0:
                flags.add(PolicyFlag.MISSING_VAT)

        # Stable order in output
        ordered = [f for f in PolicyFlag if f in flags]
        return extraction.model_copy(update={"flags": ordered})

    def _has_alcohol(self, extraction: ExpenseExtraction) -> bool:
        keywords: List[str] = self._policy["global_rules"].get("alcohol_keywords", [])
        return self._scan(extraction, keywords)

    def _has_personal(self, extraction: ExpenseExtraction) -> bool:
        keywords: List[str] = self._policy["global_rules"].get("personal_keywords", [])
        return self._scan(extraction, keywords)

    @staticmethod
    def _scan(extraction: ExpenseExtraction, keywords: List[str]) -> bool:
        if not keywords:
            return False
        haystack_parts = [li.description.lower() for li in extraction.line_items]
        if extraction.summary:
            haystack_parts.append(extraction.summary.lower())
        if extraction.vendor:
            haystack_parts.append(extraction.vendor.lower())
        haystack = " | ".join(haystack_parts)
        return any(kw.lower() in haystack for kw in keywords)
