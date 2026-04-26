import React from 'react';

const STEPS = [
  { n: 1, title: 'Paste', body: 'Receipt or invoice text — any UK format.' },
  { n: 2, title: 'Extract', body: 'Claude pulls vendor, date, amounts, VAT, line items.' },
  { n: 3, title: 'Enforce', body: 'Policy engine flags over-limit, alcohol, personal items, missing VAT.' },
  { n: 4, title: 'Export', body: 'Copy structured JSON straight into your ERP.' },
];

export const HowItWorks: React.FC = () => (
  <section className="how-it-works" aria-label="How it works">
    <div className="section-label">How it works</div>
    <ol className="how-it-works__list">
      {STEPS.map((s) => (
        <li key={s.n}>
          <span className="how-it-works__num">{s.n}</span>
          <div>
            <strong>{s.title}</strong>
            <p>{s.body}</p>
          </div>
        </li>
      ))}
    </ol>
  </section>
);

export default HowItWorks;
