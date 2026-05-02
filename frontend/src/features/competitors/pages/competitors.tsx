import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { CompetitorAnalysis, ProductCategory } from '../../../shared/types/api'

const CATEGORIES: Array<{ value: ProductCategory; label: string }> = [
  { value: 'beverages', label: 'Beverages' },
  { value: 'snacks', label: 'Snacks' },
  { value: 'dairy', label: 'Dairy' },
  { value: 'personal_care', label: 'Personal Care' },
  { value: 'home_care', label: 'Home Care' },
  { value: 'staples', label: 'Staples' },
  { value: 'confectionery', label: 'Confectionery' },
]

const IMPACT_COLOR: Record<string, string> = {
  high: 'badge-critical',
  medium: 'badge-high',
  low: 'badge-medium',
}

export default function CompetitorsPage() {
  const [category, setCategory] = useState<ProductCategory>('beverages')
  const [ourShare, setOurShare] = useState(20)

  const { data, isLoading, error } = useQuery({
    queryKey: QUERY_KEYS.competitors(category),
    queryFn: () =>
      api
        .get<CompetitorAnalysis>(ENDPOINTS.COMPETITOR_ANALYSIS, {
          params: { category, our_market_share: ourShare },
        })
        .then(r => r.data),
  })

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Market Intelligence</div>
        <h1>Competitor Analysis</h1>
        <p>
          Understand why competitors are outperforming you — ecommerce, quick commerce,
          distribution, and pricing
        </p>
      </div>

      {/* Controls */}
      <div className="card mb-24">
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Category</label>
            <select
              className="form-input form-select"
              value={category}
              onChange={e => setCategory(e.target.value as ProductCategory)}
            >
              {CATEGORIES.map(c => (
                <option key={c.value} value={c.value}>
                  {c.label}
                </option>
              ))}
            </select>
          </div>
          <div className="form-group" style={{ maxWidth: 200 }}>
            <label className="form-label">Our Market Share (%)</label>
            <input
              className="form-input"
              type="number"
              min={0}
              max={100}
              value={ourShare}
              onChange={e => setOurShare(Number(e.target.value))}
            />
          </div>
        </div>
      </div>

      {isLoading && (
        <div className="loading-center">
          <div className="spinner" />
        </div>
      )}
      {error && <div className="error-banner">Failed to load competitor data</div>}

      {data && (
        <div className="grid-2">
          {/* Market Position */}
          <div className="card">
            <div className="card-title mb-16">Market Position</div>
            <div className="kpi-card" style={{ marginBottom: 16 }}>
              <div className="kpi-label">Our Position</div>
              <div className="kpi-value kpi-blue">{data.our_market_share}%</div>
              <div className="kpi-sub">{data.market_position}</div>
            </div>

            {/* Gap flags */}
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
              {data.quick_commerce_gap && (
                <span className="badge badge-critical">Quick Commerce Gap</span>
              )}
              {data.ecommerce_gap && (
                <span className="badge badge-high">Ecommerce Gap</span>
              )}
            </div>

            {/* Recommended Actions */}
            <div>
              <div className="card-title" style={{ marginBottom: 10 }}>
                Recommended Actions
              </div>
              {data.recommended_actions.length === 0 ? (
                <div className="text-gray text-sm">No actions recommended</div>
              ) : (
                data.recommended_actions.map((action, i) => (
                  <div
                    key={i}
                    style={{
                      display: 'flex',
                      gap: 10,
                      padding: '10px 0',
                      borderBottom:
                        i < data.recommended_actions.length - 1
                          ? '1px solid #f1f5f9'
                          : 'none',
                    }}
                  >
                    <span style={{ color: '#3b82f6', fontWeight: 700, flexShrink: 0 }}>
                      {i + 1}.
                    </span>
                    <span className="text-sm">{action}</span>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Why Competitors Winning */}
          <div className="card">
            <div className="card-title mb-16">Why Competitors Are Winning</div>
            {data.why_competitors_winning.length === 0 ? (
              <div className="empty-state">
                <p>No competitive threats identified</p>
              </div>
            ) : (
              data.why_competitors_winning.map((w, i) => (
                <div
                  key={i}
                  style={{
                    padding: '12px 0',
                    borderBottom:
                      i < data.why_competitors_winning.length - 1
                        ? '1px solid #f1f5f9'
                        : 'none',
                  }}
                >
                  <div className="flex-between" style={{ marginBottom: 6 }}>
                    <span className="font-bold text-sm">{w.reason}</span>
                    <span className={`badge ${IMPACT_COLOR[w.impact] ?? 'badge-gray'}`}>
                      {w.impact} impact
                    </span>
                  </div>
                  <div className="insight-summary">{w.evidence}</div>
                </div>
              ))
            )}
          </div>

          {/* Competitor Cards */}
          <div className="card col-span-2">
            <div className="card-title mb-16">
              Competitors in {category.replace('_', ' ')} ({data.competitors.length})
            </div>
            {data.competitors.length === 0 ? (
              <div className="empty-state">
                <p>No competitor data for {category}. Seed the database.</p>
              </div>
            ) : (
              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
                  gap: 12,
                }}
              >
                {data.competitors.map(c => (
                  <div key={c.id} className="comp-card">
                    <div className="comp-header">
                      <div>
                        <div className="comp-brand">{c.brand}</div>
                        <div className="td-subtle">{c.name}</div>
                      </div>
                      <div className="comp-share">{c.market_share_pct.toFixed(1)}%</div>
                    </div>
                    <div className="comp-metrics">
                      <span className="comp-metric-label">Ecommerce rating</span>
                      <span className="comp-metric-value">
                        {c.ecommerce_rating?.toFixed(1) ?? '—'} &#9733;
                      </span>
                      <span className="comp-metric-label">Reviews</span>
                      <span className="comp-metric-value">
                        {c.ecommerce_reviews_count.toLocaleString()}
                      </span>
                      <span className="comp-metric-label">Distribution</span>
                      <span className="comp-metric-value">
                        {(c.distribution_score * 100).toFixed(0)}%
                      </span>
                      <span className="comp-metric-label">Quick commerce</span>
                      <span
                        className="comp-metric-value"
                        style={{
                          color: c.quick_commerce_available ? '#10b981' : '#ef4444',
                        }}
                      >
                        {c.quick_commerce_available ? '✓ Yes' : '✗ No'}
                      </span>
                      <span className="comp-metric-label">Avg price</span>
                      <span className="comp-metric-value">
                        ₹{c.avg_price?.toFixed(0) ?? '—'}
                      </span>
                      <span className="comp-metric-label">Stock avail.</span>
                      <span className="comp-metric-value">
                        {c.stock_availability_pct.toFixed(0)}%
                      </span>
                    </div>
                    <div style={{ marginTop: 8 }}>
                      <span className="badge badge-gray">{c.data_source}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
