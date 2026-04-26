import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ResultsPanel } from '../../components/ResultsPanel';
import type { ExpenseExtraction } from '../../types/expense';

const SAMPLE: ExpenseExtraction = {
  vendor: 'Nobu London',
  date: '2025-03-14',
  amount_total: 198.0,
  amount_subtotal: 165.0,
  vat_amount: 33.0,
  vat_rate: 20,
  currency: 'GBP',
  category: 'meals',
  line_items: [
    { description: 'Black Cod Miso', amount: 42.0 },
    { description: 'Bottle of Sake', amount: 35.0 },
  ],
  payment_method: 'Visa **** 4521',
  reference: 'T-2839',
  flags: ['OVER_POLICY_LIMIT', 'ALCOHOL_INCLUDED'],
  confidence: 0.96,
  summary: 'Dinner for 3 at Nobu London.',
};

describe('ResultsPanel — FT-03', () => {
  it('renders all 6 core extracted fields', () => {
    render(<ResultsPanel data={SAMPLE} latencyMs={1234} />);

    // The 6 core fields per FR-02: vendor, date, amount_total,
    // amount_subtotal, vat_amount, vat_rate
    expect(screen.getByText('Nobu London')).toBeInTheDocument();
    expect(screen.getByText('2025-03-14')).toBeInTheDocument();

    // Amount fields are formatted as £
    const totals = screen.getAllByText(/£198\.00/);
    expect(totals.length).toBeGreaterThan(0);
    expect(screen.getByText(/£165\.00/)).toBeInTheDocument();
    expect(screen.getByText(/£33\.00/)).toBeInTheDocument();
    expect(screen.getByText('20%')).toBeInTheDocument();

    // data-field hooks present for each
    expect(screen.getByText('Nobu London').closest('[data-field="vendor"]')).not.toBeNull();
    expect(screen.getByText('2025-03-14').closest('[data-field="date"]')).not.toBeNull();
  });

  it('renders the AI summary', () => {
    render(<ResultsPanel data={SAMPLE} latencyMs={null} />);
    expect(screen.getByTestId('ai-summary')).toHaveTextContent('Dinner for 3 at Nobu London.');
  });

  it('renders status card with policy violation when over limit', () => {
    render(<ResultsPanel data={SAMPLE} latencyMs={null} />);
    const status = screen.getByTestId('status-card');
    expect(status.className).toContain('status-card--red');
    expect(screen.getByText(/policy violation/i)).toBeInTheDocument();
  });
});
