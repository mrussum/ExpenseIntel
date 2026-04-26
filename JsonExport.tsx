/* ============ Layout ============ */
.app-shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: var(--bg-0);
}

.app-main {
  flex: 1;
  display: grid;
  grid-template-columns: minmax(320px, 1fr) minmax(360px, 1.2fr);
  gap: 24px;
  padding: 24px;
  max-width: 1440px;
  width: 100%;
  margin: 0 auto;
}

@media (max-width: 900px) {
  .app-main { grid-template-columns: 1fr; }
}

.app-pane {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* ============ Header ============ */
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 28px;
  border-bottom: 1px solid var(--line);
  background: var(--bg-1);
}

.app-header__brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.app-header__mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--accent), var(--accent-strong));
  color: #062019;
  font-family: var(--mono);
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 0.5px;
}

.app-header__title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.app-header__sub {
  margin: 2px 0 0;
  font-size: 12px;
  color: var(--fg-2);
}

.version-badge {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--fg-1);
  background: var(--bg-2);
  border: 1px solid var(--line);
  padding: 4px 8px;
  border-radius: var(--radius-sm);
}

/* ============ Footer ============ */
.app-footer {
  display: flex;
  justify-content: space-between;
  padding: 14px 28px;
  border-top: 1px solid var(--line);
  background: var(--bg-1);
  font-size: 12px;
  color: var(--fg-2);
  font-family: var(--mono);
}

.app-footer code {
  color: var(--accent);
}

/* ============ Section labels ============ */
.section-label {
  font-family: var(--mono);
  font-size: 11px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--fg-2);
  margin-bottom: 6px;
}

/* ============ Sample loader ============ */
.sample-loader__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 8px;
}

.sample-button {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 12px 14px;
  background: var(--bg-1);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  color: var(--fg-0);
  text-align: left;
  cursor: pointer;
  transition: border-color 120ms ease, background 120ms ease;
}

.sample-button:hover:not(:disabled) {
  border-color: var(--accent);
  background: var(--bg-2);
}

.sample-button:disabled { opacity: 0.5; cursor: not-allowed; }

.sample-button__label {
  font-size: 13px;
  font-weight: 500;
}

.sample-button__cat {
  font-size: 11px;
  color: var(--fg-2);
  font-family: var(--mono);
}

/* ============ Input panel ============ */
.input-panel__textarea {
  width: 100%;
  resize: vertical;
  min-height: 240px;
  padding: 14px;
  background: var(--bg-1);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  color: var(--fg-0);
  font-family: var(--mono);
  font-size: 13px;
  line-height: 1.55;
}

.input-panel__textarea:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(110, 231, 183, 0.1);
}

.input-panel__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 12px;
}

.input-panel__count {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--fg-2);
}

/* ============ Buttons ============ */
.primary-button {
  background: var(--accent);
  color: #062019;
  border: none;
  padding: 10px 18px;
  border-radius: var(--radius-md);
  font-weight: 600;
  font-size: 13px;
  cursor: pointer;
  transition: transform 80ms ease, background 120ms ease;
}

.primary-button:hover:not(:disabled) { background: var(--accent-strong); }
.primary-button:active:not(:disabled) { transform: translateY(1px); }
.primary-button:disabled { opacity: 0.4; cursor: not-allowed; }

.secondary-button {
  background: var(--bg-2);
  color: var(--fg-0);
  border: 1px solid var(--line);
  padding: 7px 12px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-family: var(--mono);
  cursor: pointer;
  transition: border-color 120ms ease, background 120ms ease;
}

.secondary-button:hover { border-color: var(--accent); }

/* ============ How it works ============ */
.how-it-works__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.how-it-works__list li {
  display: flex;
  gap: 12px;
  padding: 10px 14px;
  background: var(--bg-1);
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-md);
}

.how-it-works__num {
  display: inline-flex;
  width: 22px;
  height: 22px;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--bg-3);
  font-family: var(--mono);
  font-size: 11px;
  color: var(--accent);
}

.how-it-works__list strong { font-size: 13px; }
.how-it-works__list p { margin: 2px 0 0; font-size: 12px; color: var(--fg-2); }

/* ============ Right pane states ============ */
.empty-state,
.loading-spinner,
.error-banner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 60px 24px;
  background: var(--bg-1);
  border: 1px dashed var(--line);
  border-radius: var(--radius-lg);
  text-align: center;
  min-height: 320px;
}

.empty-state__icon {
  font-size: 28px;
  color: var(--accent);
}

.empty-state p { color: var(--fg-2); margin: 0; }
.empty-state strong { color: var(--fg-0); }

.spinner {
  display: inline-block;
  width: 24px;
  height: 24px;
  border: 2px solid var(--line);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 700ms linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

.loading-spinner p { color: var(--fg-2); margin: 0; font-family: var(--mono); font-size: 12px; }

.error-banner {
  border: 1px solid var(--red-strong);
  background: var(--red-dark);
}

.error-banner strong { color: var(--red); }
.error-banner p { color: var(--fg-1); margin: 0; font-family: var(--mono); font-size: 12px; }

/* ============ Results panel ============ */
.results-panel {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.status-card {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(110px, 1fr));
  gap: 16px;
  padding: 16px 20px;
  background: var(--bg-1);
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  border-left-width: 3px;
}

.status-card--green { border-left-color: var(--green); }
.status-card--red { border-left-color: var(--red); }

.status-card .muted {
  display: block;
  font-family: var(--mono);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--fg-2);
  margin-bottom: 4px;
}

.status-card strong {
  font-size: 18px;
  font-weight: 600;
}

/* ============ Fields grid ============ */
.fields-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 1px;
  background: var(--line);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  margin: 0;
  overflow: hidden;
}

.fields-grid > div {
  background: var(--bg-1);
  padding: 12px 14px;
  margin: 0;
}

.fields-grid dt {
  font-family: var(--mono);
  font-size: 11px;
  text-transform: uppercase;
  color: var(--fg-2);
  letter-spacing: 0.05em;
  margin-bottom: 4px;
}

.fields-grid dd {
  margin: 0;
  font-size: 14px;
  color: var(--fg-0);
}

/* ============ Line items table ============ */
.line-items-table {
  width: 100%;
  border-collapse: collapse;
  background: var(--bg-1);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  overflow: hidden;
  font-size: 13px;
}

.line-items-table th {
  text-align: left;
  font-family: var(--mono);
  font-size: 11px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--fg-2);
  padding: 9px 14px;
  background: var(--bg-2);
  border-bottom: 1px solid var(--line);
}

.line-items-table td {
  padding: 9px 14px;
  border-bottom: 1px solid var(--line-soft);
}

.line-items-table tr:last-child td { border-bottom: none; }
.line-items-table .num { text-align: right; font-family: var(--mono); }

/* ============ Flag badges ============ */
.flag-badge-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.flag-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  border-radius: 999px;
  font-family: var(--mono);
  font-size: 11px;
  letter-spacing: 0.02em;
  border: 1px solid;
}

.flag-badge__dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.flag-badge--red {
  color: var(--red);
  background: var(--red-dark);
  border-color: var(--red-strong);
}

.flag-badge--amber {
  color: var(--amber);
  background: var(--amber-dark);
  border-color: var(--amber);
}

.flag-badge--blue {
  color: var(--blue);
  background: var(--blue-dark);
  border-color: var(--blue);
}

/* ============ AI summary ============ */
.ai-summary {
  margin: 0;
  padding: 14px 16px;
  background: var(--bg-1);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--fg-1);
  font-style: italic;
}

/* ============ JSON export ============ */
.json-export__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.json-export__pre {
  margin: 0;
  padding: 14px 16px;
  background: var(--bg-1);
  border: 1px solid var(--line);
  border-radius: var(--radius-md);
  font-size: 12px;
  line-height: 1.55;
  color: var(--fg-1);
  max-height: 320px;
  overflow: auto;
}

.muted { color: var(--fg-2); }
