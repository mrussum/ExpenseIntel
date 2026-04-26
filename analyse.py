import React from 'react';

interface Props {
  text: string;
  onChange: (text: string) => void;
  onAnalyse: () => void;
  isLoading: boolean;
}

export const InputPanel: React.FC<Props> = ({ text, onChange, onAnalyse, isLoading }) => {
  const trimmed = text.trim();
  const tooShort = trimmed.length < 10;
  const disabled = tooShort || isLoading;

  return (
    <section className="input-panel" aria-label="Receipt input">
      <div className="section-label">Receipt or invoice text</div>
      <textarea
        className="input-panel__textarea"
        value={text}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Paste receipt text here, or click a sample above…"
        rows={14}
        spellCheck={false}
        aria-label="Receipt text"
      />
      <div className="input-panel__row">
        <span className="input-panel__count">
          {trimmed.length.toLocaleString()} chars{tooShort ? ' · need ≥ 10' : ''}
        </span>
        <button
          type="button"
          className="primary-button"
          onClick={onAnalyse}
          disabled={disabled}
          aria-label="Analyse receipt"
        >
          {isLoading ? 'Analysing…' : 'Analyse →'}
        </button>
      </div>
    </section>
  );
};

export default InputPanel;
