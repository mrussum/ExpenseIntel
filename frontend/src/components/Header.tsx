import React from 'react';

export const Header: React.FC = () => (
  <header className="app-header">
    <div className="app-header__brand">
      <span className="app-header__mark" aria-hidden="true">EX</span>
      <div>
        <h1 className="app-header__title">ExpenseIntel</h1>
        <p className="app-header__sub">AI expense extraction · policy enforcement · ERP-ready JSON</p>
      </div>
    </div>
    <div className="app-header__meta">
      <span className="version-badge">v1.0 · Phase 1</span>
    </div>
  </header>
);

export default Header;
