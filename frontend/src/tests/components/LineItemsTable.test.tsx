import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { LineItemsTable } from '../../components/LineItemsTable';

const ITEMS = [
  { description: 'Black Cod Miso', amount: 42.0 },
  { description: 'Yellowtail Sashimi', amount: 28.0 },
  { description: 'Tempura Selection', amount: 24.0 },
];

describe('LineItemsTable — FT-06', () => {
  it('renders one row per line item', () => {
    const { container } = render(<LineItemsTable items={ITEMS} />);
    const rows = container.querySelectorAll('tbody tr');
    expect(rows.length).toBe(ITEMS.length);
  });

  it('renders descriptions and amounts', () => {
    render(<LineItemsTable items={ITEMS} />);
    expect(screen.getByText('Black Cod Miso')).toBeInTheDocument();
    expect(screen.getByText('Yellowtail Sashimi')).toBeInTheDocument();
    expect(screen.getByText(/£42\.00/)).toBeInTheDocument();
    expect(screen.getByText(/£28\.00/)).toBeInTheDocument();
  });

  it('renders empty state when no items', () => {
    const { container } = render(<LineItemsTable items={[]} />);
    expect(container.querySelector('table')).toBeNull();
    expect(screen.getByText(/no line items/i)).toBeInTheDocument();
  });
});
