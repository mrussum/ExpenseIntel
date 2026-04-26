import React from 'react';
import { SAMPLES } from '../utils/samples';
import { CATEGORY_LABEL } from '../utils/policy';

interface Props {
  onLoad: (text: string) => void;
  disabled?: boolean;
}

export const SampleLoader: React.FC<Props> = ({ onLoad, disabled }) => (
  <section className="sample-loader" aria-label="Sample receipts">
    <div className="section-label">Try a sample</div>
    <div className="sample-loader__grid">
      {SAMPLES.map((s) => (
        <button
          key={s.id}
          type="button"
          className="sample-button"
          onClick={() => onLoad(s.text)}
          disabled={disabled}
          data-sample-id={s.id}
        >
          <span className="sample-button__label">{s.label}</span>
          <span className="sample-button__cat">{CATEGORY_LABEL[s.category] ?? s.category}</span>
        </button>
      ))}
    </div>
  </section>
);

export default SampleLoader;
