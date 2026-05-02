import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { DemandEstimate, GeoRegion } from '../../../shared/types/api'

export default function DemandPage() {
  const [regionId, setRegionId] = useState('gr-ka-blr')
  const [search, setSearch] = useState('Bengaluru')

  const { data: regions } = useQuery({
    queryKey: QUERY_KEYS.regions(undefined, undefined, search),
    queryFn: () =>
      api
        .get<GeoRegion[]>(ENDPOINTS.REGIONS, { params: { search, limit: 10 } })
        .then(r => r.data),
    enabled: search.length >= 2,
  })

  const { data, isLoading, error } = useQuery({
    queryKey: QUERY_KEYS.demand(regionId),
    queryFn: () =>
      api.get<DemandEstimate>(ENDPOINTS.DEMAND_REGION(regionId)).then(r => r.data),
    enabled: !!regionId,
  })

  const factorColor = (v: number) =>
    v > 1.1 ? '#10b981' : v < 0.9 ? '#ef4444' : '#3b82f6'

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Demand Engine</div>
        <h1>Regional Demand Estimation</h1>
        <p>
          Estimate FMCG demand using population, consumption patterns, weather, and seasonality
        </p>
      </div>

      {/* Region search */}
      <div className="card mb-24">
        <div className="card-title mb-16">Select Region</div>
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Search region</label>
            <input
              className="form-input"
              value={search}
              onChange={e => setSearch(e.target.value)}
              placeholder="Type a city, district, or pincode…"
            />
          </div>
          <div className="form-group">
            <label className="form-label">Selected region ID</label>
            <input
              className="form-input"
              value={regionId}
              onChange={e => setRegionId(e.target.value)}
              placeholder="Region ID"
            />
          </div>
        </div>
        {regions && regions.length > 0 && (
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 8 }}>
            {regions.slice(0, 8).map(r => (
              <button
                key={r.id}
                className={`btn btn-sm ${regionId === r.id ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setRegionId(r.id)}
              >
                {r.name}
              </button>
            ))}
          </div>
        )}
      </div>

      {isLoading && (
        <div className="loading-center">
          <div className="spinner" />
          <p>Calculating demand…</p>
        </div>
      )}
      {error && (
        <div className="error-banner">
          Failed to estimate demand for this region. Check if the region exists in the database.
        </div>
      )}

      {data && (
        <div className="grid-2">
          {/* Main demand metrics */}
          <div className="card">
            <div className="card-header">
              <div>
                <div className="card-title">{data.region_name}</div>
                {data.product_name && (
                  <div className="card-subtitle">{data.product_name}</div>
                )}
              </div>
              <span className="badge badge-blue">{data.date}</span>
            </div>
            <div
              className="kpi-grid"
              style={{ gridTemplateColumns: '1fr 1fr', gap: 12 }}
            >
              <div className="kpi-card">
                <div className="kpi-label">Base Demand</div>
                <div className="kpi-value">{data.base_demand.toFixed(0)}</div>
                <div className="kpi-sub">units/day (before factors)</div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">Adjusted Demand</div>
                <div className="kpi-value kpi-blue">{data.adjusted_demand.toFixed(0)}</div>
                <div className="kpi-sub">units/day (after all factors)</div>
              </div>
              {data.actual_sales != null && (
                <>
                  <div className="kpi-card">
                    <div className="kpi-label">Actual Sales</div>
                    <div className="kpi-value kpi-green">{data.actual_sales.toFixed(0)}</div>
                    <div className="kpi-sub">units/day recorded</div>
                  </div>
                  <div className="kpi-card">
                    <div className="kpi-label">Gap</div>
                    <div
                      className={`kpi-value ${(data.gap ?? 0) > 0 ? 'kpi-red' : 'kpi-green'}`}
                    >
                      {data.gap_pct?.toFixed(1)}%
                    </div>
                    <div className="kpi-sub">
                      {(data.gap ?? 0) > 0 ? 'demand > actual' : 'exceeding demand'}
                    </div>
                  </div>
                </>
              )}
            </div>
            <div className="mt-16">
              <div className="kpi-label" style={{ marginBottom: 8 }}>
                Monthly Opportunity
              </div>
              <div className="kpi-value kpi-green" style={{ fontSize: '1.5rem' }}>
                ₹{(data.opportunity_value / 100000).toFixed(1)}L
              </div>
            </div>
          </div>

          {/* Demand factors */}
          <div className="card">
            <div className="card-title mb-16">Demand Factors</div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {(
                [
                  ['Weather Factor', data.factors.weather_factor],
                  ['Seasonal Factor', data.factors.season_factor],
                  ['Promotion Factor', data.factors.promo_factor],
                  ['Competitor Factor', data.factors.competitor_factor],
                ] as [string, number][]
              ).map(([label, value]) => (
                <div key={label}>
                  <div
                    className="flex-between"
                    style={{ marginBottom: 4 }}
                  >
                    <span className="text-sm font-bold">{label}</span>
                    <span style={{ fontWeight: 700, color: factorColor(value) }}>
                      {value.toFixed(3)}×
                    </span>
                  </div>
                  <div className="progress-bar">
                    <div
                      className="progress-fill"
                      style={{
                        width: `${Math.min(value * 50, 100)}%`,
                        background: factorColor(value),
                      }}
                    />
                  </div>
                </div>
              ))}
              <div className="mt-16">
                <div className="kpi-label">Coverage Score</div>
                <div
                  style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 6 }}
                >
                  <div className="progress-bar" style={{ flex: 1 }}>
                    <div
                      className={`progress-fill ${
                        data.factors.coverage_score < 0.5 ? 'progress-red' : 'progress-blue'
                      }`}
                      style={{ width: `${data.factors.coverage_score * 100}%` }}
                    />
                  </div>
                  <span className="font-bold">
                    {(data.factors.coverage_score * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
            <div
              className="mt-16"
              style={{ borderTop: '1px solid #f1f5f9', paddingTop: 12 }}
            >
              <div className="kpi-sub">
                Data quality score: {(data.data_quality_score * 100).toFixed(0)}%
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
