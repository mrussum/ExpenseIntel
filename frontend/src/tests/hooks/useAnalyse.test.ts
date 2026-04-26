import { describe, it, expect, vi, beforeEach } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { useAnalyse } from '../../hooks/useAnalyse';

function makeFetchOnce(response: any, ok = true, status = 200) {
  return vi.fn().mockResolvedValueOnce({
    ok,
    status,
    json: async () => response,
  });
}

describe('useAnalyse — FT-08', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('isLoading is true while a request is pending', async () => {
    let resolveFn: (v: any) => void = () => {};
    const pending = new Promise<any>((resolve) => {
      resolveFn = resolve;
    });
    // @ts-ignore
    globalThis.fetch = vi.fn().mockReturnValue(pending);

    const { result } = renderHook(() => useAnalyse());

    expect(result.current.isLoading).toBe(false);

    act(() => {
      result.current.analyse('A receipt long enough to pass validation');
    });

    // Loading flips to true synchronously after analyse() is invoked.
    await waitFor(() => expect(result.current.isLoading).toBe(true));

    // Resolve so React doesn't complain about pending state at teardown.
    await act(async () => {
      resolveFn({
        ok: true,
        status: 200,
        json: async () => ({
          success: true,
          data: {
            vendor: 'X',
            date: null,
            amount_total: 10,
            amount_subtotal: null,
            vat_amount: null,
            vat_rate: null,
            currency: 'GBP',
            category: 'other',
            line_items: [],
            payment_method: null,
            reference: null,
            flags: [],
            confidence: 0.5,
            summary: 'x',
          },
          error: null,
          latency_ms: 42,
        }),
      });
    });

    await waitFor(() => expect(result.current.isLoading).toBe(false));
    expect(result.current.result?.vendor).toBe('X');
  });
});

describe('useAnalyse — FT-09', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('error is populated when the API rejects with an error envelope', async () => {
    // @ts-ignore
    globalThis.fetch = makeFetchOnce(
      { success: false, data: null, error: 'Claude API timed out', latency_ms: 5023 },
    );

    const { result } = renderHook(() => useAnalyse());

    await act(async () => {
      await result.current.analyse('A receipt long enough to pass validation');
    });

    expect(result.current.isLoading).toBe(false);
    expect(result.current.result).toBeNull();
    expect(result.current.error).toBe('Claude API timed out');
  });

  it('error is populated when fetch itself rejects (network failure)', async () => {
    // @ts-ignore
    globalThis.fetch = vi.fn().mockRejectedValueOnce(new Error('Network down'));

    const { result } = renderHook(() => useAnalyse());

    await act(async () => {
      await result.current.analyse('A receipt long enough to pass validation');
    });

    expect(result.current.isLoading).toBe(false);
    expect(result.current.result).toBeNull();
    expect(result.current.error).toBe('Network down');
  });

  it('error is populated when HTTP non-OK is returned', async () => {
    // @ts-ignore
    globalThis.fetch = makeFetchOnce({ detail: 'rate limited' }, false, 429);

    const { result } = renderHook(() => useAnalyse());

    await act(async () => {
      await result.current.analyse('A receipt long enough to pass validation');
    });

    expect(result.current.error).toContain('rate limited');
  });
});
