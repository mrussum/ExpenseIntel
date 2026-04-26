"""Pydantic data models for ExpenseIntel — see spec section 7."""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class ExpenseCategory(str, Enum):
    meals = "meals"
    travel = "travel"
    accommodation = "accommodation"
    equipment = "equipment"
    other = "other"


class PolicyFlag(str, Enum):
    OVER_POLICY_LIMIT = "OVER_POLICY_LIMIT"
    ALCOHOL_INCLUDED = "ALCOHOL_INCLUDED"
    PERSONAL_ITEMS = "PERSONAL_ITEMS"
    MISSING_VAT = "MISSING_VAT"
    MULTI_PERSON = "MULTI_PERSON"
    REQUIRES_APPROVAL = "REQUIRES_APPROVAL"


class LineItem(BaseModel):
    description: str
    amount: float


class ExpenseExtraction(BaseModel):
    vendor: Optional[str] = None
    date: Optional[str] = None  # ISO 8601
    amount_total: float
    amount_subtotal: Optional[float] = None
    vat_amount: Optional[float] = None
    vat_rate: Optional[float] = None
    currency: str = "GBP"
    category: ExpenseCategory
    line_items: List[LineItem] = []
    payment_method: Optional[str] = None
    reference: Optional[str] = None
    flags: List[PolicyFlag] = []
    confidence: float = Field(ge=0.0, le=1.0)
    summary: str


class AnalyseRequest(BaseModel):
    text: str = Field(min_length=10, max_length=10000)


class AnalyseResponse(BaseModel):
    success: bool
    data: Optional[ExpenseExtraction] = None
    error: Optional[str] = None
    latency_ms: int


class HealthResponse(BaseModel):
    status: str
    version: str
