
import { useState } from 'react'
import { scanURL } from './services/api'
import './App.css'

// Restore the previous scan from this browser tab
function getSavedResult() {
  try {
    const saved = sessionStorage.getItem('phishguard_last_scan')
    return saved ? JSON.parse(saved) : null
  } catch {
    return null
  }
}

// Format dates returned by the domain registration service
function formatDate(date) {
  if (!date) return 'Unavailable'

  const parsedDate = new Date(date)

  if (Number.isNaN(parsedDate.getTime())) {
    return date
  }

  return parsedDate.toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

// Reusable information row
function InfoRow({ label, value }) {
  return (
    <div className="info-row">
      <span>{label}</span>
      <strong>{value ?? 'Unavailable'}</strong>
    </div>
  )
}

// Reusable metric card
function Metric({ label, value, description }) {
  return (
    <div className="metric-card">
      <span className="metric-label">{label}</span>
      <strong>{value}</strong>
      {description && <small>{description}</small>}
    </div>
  )
}

// Display a list of detected lookalike domains
function LookalikeList({ items, emptyMessage }) {
  if (!items || items.length === 0) {
    return <p className="empty-message">{emptyMessage}</p>
  }

  return (
    <div className="lookalike-list">
      {items.map((item, index) => {
        const domain =
          typeof item === 'string'
            ? item
            : item.domain || item.possible_brand || 'Unknown'

        const similarity =
          typeof item === 'object' && item.similarity != null
            ? `${(item.similarity * 100).toFixed(0)}% similarity`
            : null

        return (
          <div className="lookalike-item" key={`${domain}-${index}`}>
            <strong>{domain}</strong>
            {similarity && <span>{similarity}</span>}
          </div>
        )
      })}
    </div>
  )
}

// Display possible brand impersonation matches
function TyposquattingList({ items }) {
  if (!items || items.length === 0) {
    return (
      <p className="empty-message">
        No typosquatting candidates detected.
      </p>
    )
  }

  return (
    <div className="lookalike-list">
      {items.map((item, index) => (
        <div className="brand-alert" key={`${item.possible_brand}-${index}`}>
          <strong>
            Possible impersonated brand: {item.possible_brand || 'Unknown'}
          </strong>

          <p>
            Official domain: {item.official_domain || 'Unavailable'}
          </p>

          <p>
            Name similarity: {item.similarity != null
              ? `${(item.similarity * 100).toFixed(0)}%`
              : 'Unavailable'}
          </p>
        </div>
      ))}
    </div>
  )
}

function App() {
  const [result, setResult] = useState(getSavedResult)
  const [url, setUrl] = useState(() => getSavedResult()?.url || '')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleScan(event) {
    event.preventDefault()

    if (!url.trim()) {
      setError('Please enter a URL to scan.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    sessionStorage.removeItem('phishguard_last_scan')

    try {
      const data = await scanURL(url.trim())

      setResult(data)

      sessionStorage.setItem(
        'phishguard_last_scan',
        JSON.stringify(data)
      )
    } catch (err) {
      setError(err.message || 'Unable to analyse this URL.')
    } finally {
      setLoading(false)
    }
  }

  const riskLevel =
    result?.risk_assessment?.risk_level?.toLowerCase() || 'low'

  const indicators = result?.indicators || {}
  const domain = result?.domain_intelligence || {}
  const domainInfo = domain.domain_info || {}
  const dnsRecords = domain.dns_records || {}
  const lookalikes = domain.lookalike_analysis || {}

  const urlMetrics = [
    { label: 'URL Length', value: indicators.url_length },
    { label: 'Hostname Length', value: indicators.hostname_length },
    { label: 'Path Length', value: indicators.path_length },
    { label: 'Query Length', value: indicators.query_length },
    { label: 'Dot Count', value: indicators.dot_count },
    { label: 'Hyphen Count', value: indicators.hyphen_count },
    { label: 'Subdomains', value: indicators.subdomain_count },
  ]

  const securityIndicators = [
    { label: 'HTTPS Enabled', value: indicators.is_https },
    { label: 'IP Address Used', value: indicators.has_ip_address },
    { label: '@ Symbol Present', value: indicators.has_at_symbol },
  ]

  return (
    <div className="app">

      {/* Header */}
      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-icon">🛡️</span>
          <span>
            Phish<span className="brand-accent">Guard</span>
          </span>
        </a>

        <span className="topbar-label">
          URL THREAT INTELLIGENCE
        </span>
      </header>

      <main className="main-content">

        {/* Introduction */}
        <section className="intro">
          <div className="eyebrow">WEB SECURITY ANALYSIS</div>

          <h1>
            Know before<br />
            you <span>click.</span>
          </h1>

          <p>
            Analyse suspicious URLs with machine learning and domain
            intelligence. Understand the risks before visiting a website.
          </p>
        </section>

        {/* URL Scanner */}
        <form className="scanner" onSubmit={handleScan}>
          <label htmlFor="url-input">
            ENTER A URL TO ANALYSE
          </label>

          <div className="scan-controls">
            <input
              id="url-input"
              type="text"
              placeholder="https://example.com"
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              disabled={loading}
            />

            <button type="submit" disabled={loading}>
              {loading ? 'Scanning...' : 'Scan URL →'}
            </button>
          </div>

          <div className="scanner-hint">
            <span>ⓘ</span> Only analyse URLs. Do not visit suspicious links.
          </div>
        </form>

        {/* Loading */}
        {loading && (
          <section className="loading-card">
            <div className="loading-spinner" />

            <div>
              <strong>Analysing URL</strong>
              <p>
                Checking URL patterns and domain intelligence.
                This may take a moment.
              </p>
            </div>

            <div className="progress-track">
              <div className="progress-bar" />
            </div>
          </section>
        )}

        {/* Error */}
        {error && (
          <div className="error-card">
            {error}
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="dashboard">

            {/* Verdict and Risk */}
            <section className="result-card">
              <div className="section-topline">
                <div className="eyebrow">SCAN RESULT</div>
                <span className={`risk-badge ${riskLevel}`}>
                  {result.risk_assessment?.risk_level || 'Unknown'} Risk
                </span>
              </div>

              <div className="result-heading">
                <div>
                  <h2>{result.label}</h2>
                  <p className="scanned-url">{result.url}</p>
                </div>
              </div>

              <div className="risk-score">
                <div>
                  <span className="metric-label">HEURISTIC RISK SCORE</span>
                  <div className="score-value">
                    {result.risk_assessment?.risk_score ?? '—'}
                    <span>/100</span>
                  </div>
                </div>

                <div>
                  <span className="metric-label">MODEL CONFIDENCE</span>
                  <div className="score-value">
                    {result.confidence != null
                      ? `${(result.confidence * 100).toFixed(2)}`
                      : '—'}
                    <span>%</span>
                  </div>
                </div>
                <div>
                <span className="metric-label">PHISHING PROBABILITY</span>
                <div className="score-value">
                  {result.phishing_probability != null
                    ? `${(result.phishing_probability * 100).toFixed(2)}`
                    : '—'}
                  <span>%</span>
                </div>
              </div>
              </div>

              <div className="risk-track">
                <div
                  className={`risk-fill ${riskLevel}`}
                  style={{
                    width: `${Math.min(
                      100,
                      Math.max(0, result.risk_assessment?.risk_score || 0)
                    )}%`,
                  }}
                />
              </div>
              <p className="risk-explanation">
                Combines model phishing probability with domain-intelligence rules.
                This is a heuristic score, not a calibrated probability.
              </p>

              <div className="result-note">
                <h3>Risk assessment reasons</h3>

                {result.risk_assessment?.reasons?.length ? (
                  result.risk_assessment.reasons.map((reason, index) => (
                    <p key={index}>• {reason}</p>
                  ))
                ) : (
                  <p>No additional risk reasons returned.</p>
                )}
              </div>
            </section>

            {/* URL Analysis */}
            <section className="analysis-section">
              <div className="section-heading">
                <div className="section-icon">⌕</div>
                <div>
                  <h2>URL Analysis</h2>
                  <p>Structural characteristics of the submitted URL</p>
                </div>
              </div>

              <div className="metrics-grid">
                {urlMetrics.map((metric) => (
                  <Metric
                    key={metric.label}
                    label={metric.label}
                    value={metric.value ?? '—'}
                  />
                ))}
              </div>

              <div className="security-indicators">
                {securityIndicators.map((indicator) => (
                  <div className="security-item" key={indicator.label}>
                    <span>{indicator.label}</span>

                    <span
                      className={
                        indicator.value
                          ? 'indicator-positive'
                          : 'indicator-neutral'
                      }
                    >
                      {indicator.value === true
                        ? 'Yes'
                        : indicator.value === false
                          ? 'No'
                          : 'Unavailable'}
                    </span>
                  </div>
                ))}
              </div>
            </section>

            {/* Domain Intelligence */}
            <section className="analysis-section">
              <div className="section-heading">
                <div className="section-icon">◎</div>
                <div>
                  <h2>Domain Intelligence</h2>
                  <p>Registration information and DNS records</p>
                </div>
              </div>

              <div className="domain-summary">
                <InfoRow
                  label="Hostname"
                  value={domain.hostname}
                />

                <InfoRow
                  label="Registered Domain"
                  value={domain.registered_domain}
                />

                <InfoRow
                  label="Registrar"
                  value={domainInfo.registrar}
                />

                <InfoRow
                  label="Registration Date"
                  value={formatDate(domainInfo.registration_date)}
                />

                <InfoRow
                  label="Expiration Date"
                  value={formatDate(domainInfo.expiration_date)}
                />

                <InfoRow
                  label="Domain Age"
                  value={
                    domainInfo.domain_age_days != null
                      ? `${domainInfo.domain_age_days.toLocaleString()} days`
                      : 'Unavailable'
                  }
                />
              </div>
              <p className="section-description">
                Registration metadata does not verify website ownership or trustworthiness.
              </p>

              <div className="subsection-heading">
                <h3>DNS Records</h3>
                <p>Records returned by the DNS lookup</p>
              </div>

              <div className="dns-grid">
                {['A', 'AAAA', 'MX'].map((recordType) => {
                  const records = dnsRecords[recordType]

                  return (
                    <div className="dns-card" key={recordType}>
                      <span className="dns-type">{recordType}</span>

                      {Array.isArray(records) && records.length > 0 ? (
                        records.map((record, index) => (
                          <p key={index}>{record}</p>
                        ))
                      ) : (
                        <p className="muted">No records returned.</p>
                      )}
                    </div>
                  )
                })}
              </div>

              {['A', 'AAAA', 'MX'].some(
                type => !Array.isArray(dnsRecords[type]) || dnsRecords[type].length === 0
              ) && (
                <p className="section-description">
                  An empty response does not necessarily mean the domain has no DNS records.
                  The current API does not distinguish an empty response from a lookup failure.
                </p>
              )}

              {Array.isArray(domainInfo.status) &&
                domainInfo.status.length > 0 && (
                  <div className="status-container">
                    <h3>Domain Status</h3>
                    <div className="tag-list">
                      {domainInfo.status.map((status, index) => (
                        <span className="status-tag" key={index}>
                          {status}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
            </section>

            {/* Lookalike Analysis */}
            <section className="analysis-section">
              <div className="section-heading">
                <div className="section-icon">⌘</div>
                <div>
                  <h2>Lookalike Analysis</h2>
                  <p>Potential impersonation and similar-domain indicators</p>
                </div>
              </div>

              <div className="lookalike-section">
                <h3>Typosquatting Detection</h3>
                            
                <TyposquattingList
                  items={lookalikes.typosquatting}
                />
              </div>

              <div className="lookalike-section">
                <h3>Brand in Subdomain</h3>

                {lookalikes.brand_in_subdomain?.length ? (
                  lookalikes.brand_in_subdomain.map((item, index) => (
                    <div className="brand-alert" key={index}>
                      <strong>{item.possible_brand || 'Unknown brand'}</strong>

                      <p>
                        Official domain: {item.official_domain || 'Unavailable'}
                      </p>

                      <p>
                        Detected in: {item.detected_in || 'Unavailable'}
                      </p>
                    </div>
                  ))
                ) : (
                  <p className="empty-message">
                    No brand names detected in subdomains.
                  </p>
                )}
              </div>

              <div className="lookalike-section">
                <h3>Tranco Lookalike Domains</h3>
                <LookalikeList
                  items={lookalikes.tranco_lookalikes}
                  emptyMessage="No Tranco lookalike candidates found."
                />
              </div>
            </section>

            {/* Disclaimer */}
            <div className="disclaimer">
              <strong>Security notice</strong>
              <p>
                PhishGuard provides machine learning predictions and
                heuristic domain intelligence. A low risk score does not
                guarantee that a website is safe. Always verify unfamiliar
                websites before sharing sensitive information.
              </p>
            </div>

          </div>
        )}

        {/* Empty State */}
        {!result && !loading && !error && (
          <div className="empty-state">
            <span className="empty-icon">⌕</span>
            <p>Your scan results will appear here.</p>
          </div>
        )}

        <footer>
          PhishGuard · Machine learning assisted URL security analysis
        </footer>

      </main>
    </div>
  )
}

export default App