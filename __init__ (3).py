import React from 'react';
import type { ExpenseExtraction } from '../types/expense';
import { CATEGORY_LABEL, formatGbp } from '../utils/policy';
import { FlagBadgeList } from './FlagBadge';
import { LineItemsTable } from './LineItemsTable';
import { JsonExport } from './JsonExport';

interface Props {
  data: ExpenseExtraction;
  latencyMs: number | null;
}

export const ResultsPanel: React.FC<Props> = ({ data, latencyMs }) => {
  const overLimit = data.flags.includes('OVER_POLICY_LIMIT');
  const status = overLimit ? 'Policy violation' : 'Within policy';
  const statusTone = overLimit ? 'red' : 'green';

  return (
    <section className="results-panel" aria-label="Analysis results">
      {/* Status card */}
      <div className={`status-card status-card--${statusTone}`} data-testid="status-card">
        <div className="status-card__amount">
          <span className="muted">Total</span>
          <strong>{formatGbp(data.amount_total)}</strong>
        </div>
        <div className="status-card__status">
          <span className="muted">Status</span>
          <strong>{status}</strong>
        </div>
        <div className="status-card__conf">
          <span className="muted">Confidence</span>
          <strong>{Math.round((data.confidence ?? 0) * 100)}%</strong>
        </div>
        {latencyMs !== null && (
          <div className="status-card__latency">
            <span className="muted">Latency</span>
            <strong>{latencyMs} ms</strong>
          </div>
        )}
      </div>

      {/* Extracted fields — 6 core fields per FT-03 */}
      <div className="section-label">Extracted fields</div>
      <dl className="fields-grid" data-testid="fields-grid">
        <div>
          <dt>Vendor</dt>
          <dd data-field="vendor">{data.vendor ?? '—'}</dd>
        </div>
        <div>
          <dt>Date</dt>
          <dd data-field="date">{data.date ?? '—'}</dd>
        </div>
        <div>
          <dt>Total</dt>
          <dd data-field="amount_total">{formatGbp(data.amount_total)}</dd>
        </div>
        <div>
          <dt>Subtotal</dt>
          <dd data-field="amount_subtotal">{formatGbp(data.amount_subtotal)}</dd>
        </div>
        <div>
          <dt>VAT amount</dt>
          <dd data-field="vat_amount">{formatGbp(data.vat_amount)}</dd>
        </div>
        <div>
          <dt>VAT rate</dt>
          <dd data-field="vat_rate">{data.vat_rate !== null && data.vat_rate !== undefined ? `${data.vat_rate}%` : '—'}</dd>
        </div>
        <div>
          <dt>Category</dt>
          <dd data-field="category">{CATEGORY_LABEL[data.category] ?? data.category}</dd>
        </div>
        <div>
          <dt>Payment</dt>
          <dd data-field="payment_method">{data.payment_method ?? '—'}</dd>
        </div>
      </dl>

      {/* Line items */}
      <div className="section-label">Line items</div>
      <LineItemsTable items={data.line_items} />

      {/* Flags */}
      {data.flags.length > 0 && (
        <>
          <div className="section-label">Policy flags</div>
          <FlagBadgeList flags={data.flags} />
        </>
      )}

      {/* AI summary */}
      <div className="section-label">AI summary</div>
      <p className="ai-summary" data-testid="ai-summary">{data.summary}</p>

      {/* JSON export */}
      <JsonExport data={data} />
    </section>
  );
};

export default ResultsPanel;
