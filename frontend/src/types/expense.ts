export type ExpenseCategory =
  | 'meals'
  | 'travel'
  | 'accommodation'
  | 'equipment'
  | 'other';

export type PolicyFlag =
  | 'OVER_POLICY_LIMIT'
  | 'ALCOHOL_INCLUDED'
  | 'PERSONAL_ITEMS'
  | 'MISSING_VAT'
  | 'MULTI_PERSON'
  | 'REQUIRES_APPROVAL';

export interface LineItem {
  description: string;
  amount: number;
}

export interface ExpenseExtraction {
  vendor: string | null;
  date: string | null;
  amount_total: number;
  amount_subtotal: number | null;
  vat_amount: number | null;
  vat_rate: number | null;
  currency: string;
  category: ExpenseCategory;
  line_items: LineItem[];
  payment_method: string | null;
  reference: string | null;
  flags: PolicyFlag[];
  confidence: number;
  summary: string;
}

export interface AnalyseResponse {
  success: boolean;
  data: ExpenseExtraction | null;
  error: string | null;
  latency_ms: number;
}
