import '@testing-library/jest-dom/vitest';
import { afterEach, vi } from 'vitest';
import { cleanup } from '@testing-library/react';

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

// Stub global fetch — individual tests overwrite this.
if (!('fetch' in globalThis) || !globalThis.fetch) {
  // @ts-ignore
  globalThis.fetch = vi.fn();
}
