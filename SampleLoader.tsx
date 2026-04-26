import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { FlagBadge, FlagBadgeList } from '../../components/FlagBadge';

describe('FlagBadge — FT-04', () => {
  it('OVER_POLICY_LIMIT renders a red colour class', () => {
    const { container } = render(<FlagBadge flag="OVER_POLICY_LIMIT" />);
    const badge = container.querySelector('.flag-badge');
    expect(badge).not.toBeNull();
    expect(badge!.className).toContain('flag-badge--red');
    expect(badge!.getAttribute('data-tone')).toBe('red');
  });

  it('REQUIRES_APPROVAL also renders red', () => {
    const { container } = render(<FlagBadge flag="REQUIRES_APPROVAL" />);
    expect(container.querySelector('.flag-badge--red')).not.toBeNull();
  });

  it('PERSONAL_ITEMS renders amber, not red', () => {
    const { container } = render(<FlagBadge flag="PERSONAL_ITEMS" />);
    expect(container.querySelector('.flag-badge--amber')).not.toBeNull();
    expect(container.querySelector('.flag-badge--red')).toBeNull();
  });

  it('badge label is human-readable', () => {
    render(<FlagBadge flag="OVER_POLICY_LIMIT" />);
    expect(screen.getByText('Over policy limit')).toBeInTheDocument();
  });
});

describe('FlagBadgeList — FT-05', () => {
  it('renders no badge elements when flags array is empty', () => {
    const { container } = render(<FlagBadgeList flags={[]} />);
    expect(container.querySelectorAll('.flag-badge').length).toBe(0);
    expect(container.querySelector('.flag-badge-list')).toBeNull();
  });

  it('renders one badge per flag', () => {
    const { container } = render(
      <FlagBadgeList flags={['OVER_POLICY_LIMIT', 'ALCOHOL_INCLUDED', 'MULTI_PERSON']} />,
    );
    expect(container.querySelectorAll('.flag-badge').length).toBe(3);
  });
});
