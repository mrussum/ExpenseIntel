import { useCallback, useState } from 'react';
import type { AnalyseResponse, ExpenseExtraction } from '../types/expense';

interface AnalyseState {
  result: ExpenseExtraction | null;
  isLoading: boolean;
  error: string | null;
  latencyMs: number | null;
}

const INITIAL: AnalyseState = {
  result: null,
  isLoading: false,
  error: null,
  latencyMs: null,
};

const API_BASE =
  (typeof import.meta !== 'undefined' && (import.meta as any).env?.VITE_API_URL) ||
  '';

export function useAnalyse() {
  const [state, setState] = useState<AnalyseState>(INITIAL);

  const analyse = useCallback(async (text: string) => {
    setState({ result: null, isLoading: true, error: null, latencyMs: null });

    try {
      const res = await fetch(`${API_BASE}/api/analyse`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });

      if (!res.ok && res.status !== 200) {
        // Try to surface a sensible error from the body
        let errMsg = `Request failed (${res.status})`;
        try {
          const body = await res.json();
          if (body?.error) errMsg = body.error;
          else if (body?.detail) errMsg = JSON.stringify(body.detail);
        } catch {
          /* ignore parse failure */
        }
        setState({ result: null, isLoading: false, error: errMsg, latencyMs: null });
        return;
      }

      const body: AnalyseResponse = await res.json();
      if (!body.success || !body.data) {
        setState({
          result: null,
          isLoading: false,
          error: body.error ?? 'Unknown error',
          latencyMs: body.latency_ms ?? null,
        });
        return;
      }

      setState({
        result: body.data,
        isLoading: false,
        error: null,
        latencyMs: body.latency_ms,
      });
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      setState({ result: null, isLoading: false, error: message, latencyMs: null });
    }
  }, []);

  const reset = useCallback(() => setState(INITIAL), []);

  return { ...state, analyse, reset };
}
