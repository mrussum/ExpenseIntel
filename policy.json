import React from 'react';
import type { LineItem } from '../types/expense';
import { formatGbp } from '../utils/policy';

interface Props {
  items: LineItem[];
}

export const LineItemsTable: React.FC<Props> = ({ items }) => {
  if (!items || items.length === 0) {
    return <p className="muted">No line items extracted.</p>;
  }
  return (
    <table className="line-items-table" aria-label="Line items">
      <thead>
        <tr>
          <th scope="col">Description</th>
          <th scope="col" className="num">Amount</th>
        </tr>
      </thead>
      <tbody>
        {items.map((item, idx) => (
          <tr key={`${idx}-${item.description}`}>
            <td>{item.description}</td>
            <td className="num">{formatGbp(item.amount)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
};

export default LineItemsTable;
