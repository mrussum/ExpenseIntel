import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { JsonExport } from '../../components/JsonExport';
import type { ExpenseExtraction } from '../../types/expense';

const DATA: ExpenseExtraction = {
  vendor: 'Test Vendor',
  date: '2025-03-14',
  amount_total: 100.0,
  amount_subtotal: 83.33,
  vat_amount: 16.67,
  vat_rate: 20,
  currency: 'GBP',
  category: 'meals',
  line_items: [{ description: 'Lunch', amount: 100.0 }],
  payment_method: null,
  reference: null,
  flags: ['OVER_POLICY_LIMIT'],
  confidence: 0.9,
  summary: 'Lunch with team.',
};

describe('JsonExport — FT-07', () => {
  let writeText: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: { writeText },
    });
  });

  it('Copy button writes JSON to clipboard', async () => {
    render(<JsonExport data={DATA} />);

    const button = screen.getByRole('button', { name: /copy json to clipboard/i });
    fireEvent.click(button);

    await waitFor(() => expect(writeText).toHaveBeenCalledTimes(1));
    const written = writeText.mock.calls[0][0];
    expect(written).toContain('"vendor": "Test Vendor"');
    expect(written).toContain('"amount_total": 100');
    expect(JSON.parse(written)).toEqual(DATA);
  });

  it('shows a copied confirmation after success', async () => {
    render(<JsonExport data={DATA} />);
    fireEvent.click(screen.getByRole('button', { name: /copy json to clipboard/i }));
    expect(await screen.findByText(/copied/i)).toBeInTheDocument();
  });
});
