import React, { useCallback, useState } from 'react';
import type { ExpenseExtraction } from '../types/expense';

interface Props {
  data: ExpenseExtraction;
}

export const JsonExport: React.FC<Props> = ({ data }) => {
  const [status, setStatus] = useState<'idle' | 'copied' | 'failed'>('idle');
  const json = JSON.stringify(data, null, 2);

  const handleCopy = useCallback(async () => {
    try {
      if (navigator?.clipboard?.writeText) {
        await navigator.clipboard.writeText(json);
        setStatus('copied');
      } else {
        setStatus('failed');
      }
    } catch {
      setStatus('failed');
    }
    setTimeout(() => setStatus('idle'), 1800);
  }, [json]);

  return (
    <section className="json-export" aria-label="JSON export">
      <div className="json-export__head">
        <span className="section-label">JSON export</span>
        <button
          type="button"
          className="secondary-button"
          onClick={handleCopy}
          aria-label="Copy JSON to clipboard"
        >
          {status === 'copied' ? '✓ Copied' : status === 'failed' ? '✗ Failed' : 'Copy JSON'}
        </button>
      </div>
      <pre className="json-export__pre" data-testid="json-output">
        <code>{json}</code>
      </pre>
    </section>
  );
};

export default JsonExport;
