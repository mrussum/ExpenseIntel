import React from 'react';
import type { PolicyFlag } from '../types/expense';
import { FLAG_TONE, FLAG_LABEL, FLAG_DESCRIPTION } from '../utils/policy';

interface Props {
  flag: PolicyFlag;
}

export const FlagBadge: React.FC<Props> = ({ flag }) => {
  const tone = FLAG_TONE[flag];
  return (
    <span
      className={`flag-badge flag-badge--${tone}`}
      data-flag={flag}
      data-tone={tone}
      title={FLAG_DESCRIPTION[flag]}
    >
      <span className="flag-badge__dot" aria-hidden="true" />
      {FLAG_LABEL[flag]}
    </span>
  );
};

interface ListProps {
  flags: PolicyFlag[];
}

export const FlagBadgeList: React.FC<ListProps> = ({ flags }) => {
  if (!flags || flags.length === 0) return null;
  return (
    <div className="flag-badge-list" role="list" aria-label="Policy flags">
      {flags.map((f) => (
        <FlagBadge key={f} flag={f} />
      ))}
    </div>
  );
};

export default FlagBadge;
