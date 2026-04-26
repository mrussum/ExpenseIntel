import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { InputPanel } from '../../components/InputPanel';
import { SampleLoader } from '../../components/SampleLoader';
import { SAMPLES } from '../../utils/samples';

describe('InputPanel — FT-01', () => {
  it('Analyse button is disabled on empty input', () => {
    const onAnalyse = vi.fn();
    render(
      <InputPanel
        text=""
        onChange={() => {}}
        onAnalyse={onAnalyse}
        isLoading={false}
      />,
    );
    const button = screen.getByRole('button', { name: /analyse receipt/i });
    expect(button).toBeDisabled();
    expect(button).toHaveAttribute('disabled');
  });

  it('Analyse button stays disabled below the 10-char minimum', () => {
    render(
      <InputPanel
        text="abc"
        onChange={() => {}}
        onAnalyse={() => {}}
        isLoading={false}
      />,
    );
    expect(screen.getByRole('button', { name: /analyse receipt/i })).toBeDisabled();
  });

  it('Analyse button enables once threshold met and fires onAnalyse', async () => {
    const onAnalyse = vi.fn();
    const user = userEvent.setup();
    render(
      <InputPanel
        text="A receipt long enough to pass"
        onChange={() => {}}
        onAnalyse={onAnalyse}
        isLoading={false}
      />,
    );
    const button = screen.getByRole('button', { name: /analyse receipt/i });
    expect(button).not.toBeDisabled();
    await user.click(button);
    expect(onAnalyse).toHaveBeenCalledTimes(1);
  });
});

describe('SampleLoader — FT-02', () => {
  it('clicking a sample button passes its text to onLoad', () => {
    const onLoad = vi.fn();
    render(<SampleLoader onLoad={onLoad} />);

    // Click the restaurant sample
    const restaurantBtn = screen.getByText(/Nobu London/i).closest('button');
    expect(restaurantBtn).not.toBeNull();
    fireEvent.click(restaurantBtn!);

    expect(onLoad).toHaveBeenCalledTimes(1);
    const passedText = onLoad.mock.calls[0][0];
    const expected = SAMPLES.find((s) => s.id === 'restaurant')!.text;
    expect(passedText).toBe(expected);
    expect(passedText).toContain('NOBU LONDON');
  });

  it('renders all three samples', () => {
    render(<SampleLoader onLoad={() => {}} />);
    SAMPLES.forEach((s) => {
      expect(screen.getByText(s.label)).toBeInTheDocument();
    });
  });
});
