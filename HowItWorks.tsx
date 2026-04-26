import type { PolicyFlag } from '../types/expense';

export const FLAG_TONE: Record<PolicyFlag, 'red' | 'amber' | 'blue'> = {
  OVER_POLICY_LIMIT: 'red',
  REQUIRES_APPROVAL: 'red',
  ALCOHOL_INCLUDED: 'amber',
  PERSONAL_ITEMS: 'amber',
  MISSING_VAT: 'blue',
  MULTI_PERSON: 'blue',
};

export const FLAG_LABEL: Record<PolicyFlag, string> = {
  OVER_POLICY_LIMIT: 'Over policy limit',
  REQUIRES_APPROVAL: 'Requires approval',
  ALCOHOL_INCLUDED: 'Alcohol included',
  PERSONAL_ITEMS: 'Personal items',
  MISSING_VAT: 'Missing VAT',
  MULTI_PERSON: 'Multi-person',
};

export const FLAG_DESCRIPTION: Record<PolicyFlag, string> = {
  OVER_POLICY_LIMIT: 'Total amount exceeds the configured limit for this category.',
  REQUIRES_APPROVAL: 'Manager approval required before reimbursement.',
  ALCOHOL_INCLUDED: 'Receipt contains alcoholic items.',
  PERSONAL_ITEMS: 'Receipt contains items that appear to be personal, not business.',
  MISSING_VAT: 'No VAT amount detected on the receipt.',
  MULTI_PERSON: 'Receipt covers more than one person.',
};

export const CATEGORY_LABEL: Record<string, string> = {
  meals: 'Meals & Entertainment',
  travel: 'Travel',
  accommodation: 'Accommodation',
  equipment: 'Equipment & Tech',
  other: 'Other',
};

export function formatGbp(value: number | null | undefined): string {
  if (value === null || value === undefined) return '—';
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'GBP',
    minimumFractionDigits: 2,
  }).format(value);
}
