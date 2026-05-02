import { useQuery } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { GapOverview, AlertSeverity } from '../../../shared/types/api'

const SEV_BADGE: Record<AlertSeverity, string> = {
  critical: 'badge-critical',
  high: 'badge-high',
  medium: 'badge-medium',
  low: 'badge-low',
}

function formatVal(v: number) {
  if (v >= 1e7) return `₹${(v / 1e7).toFixed(1)}Cr`
  if (v >= 1e5) return `₹${(v / 1e5).toFixed(1)}L`
  return `₹${v.toFixed(0)}`
}

export default function GapsPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: QUERY_KEYS.gapsOverview,
    queryFn: () => api.get<GapOverview>(ENDPOINTS.GAPS_OVERVIEW).then(r => r.data),
  })

  if (isLoading) {
    return <div className="loading-center"><div className="spinner" /><p>Loading gaps…</p></div>
  }
  if (error) {
    return <div className="error-banner">Failed to load gap data</div>
  }

  const typeBreakdown = data?.gap_type_breakdown ?? {}

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Gap Analysis</div>
        <h1>Demand &amp; Coverage Gaps</h1>
        <p>Identifies where estimated demand exceeds actual sales and coverage is below minimum threshold</p>
      </div>

      {/* KPIs */}
      <div className="kpi-grid mb-24">
        <div className="kpi-card">
          <div className="kpi-label">Total Open Gaps</div>
          <div className="kpi-value">{data?.total_gaps ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Critical Gaps</div>
          <div className="kpi-value kpi-red">{data?.critical_gaps ?? 0}</div>
          <div className="kpi-sub">Require immediate action</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">High Priority</div>
          <div className="kpi-value kpi-orange">{data?.high_gaps ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Total Opportunity</div>
          <div className="kpi-value kpi-green">
            {data ? formatVal(data.total_opportunity_value) : '—'}
          </div>
          <div className="kpi-sub">Monthly uncaptured revenue</div>
        </div>
      </div>

      <div className="grid-2">
        {/* Top Regions */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Top Regions by Opportunity</div>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Region</th>
                  <th>Gaps</th>
                  <th>Opportunity</th>
                  <th>Severity</th>
                </tr>
              </thead>
              <tbody>
                {(data?.top_regions ?? []).map(r => (
                  <tr key={r.region_id}>
                    <td>
                      <div className="td-bold">{r.region_name}</div>
                      <div className="td-subtle">{r.state_name}</div>
                    </td>
                    <td>{r.gap_count}</td>
                    <td className="opp-value">{formatVal(r.total_opportunity_value)}</td>
                    <td>
                      <span className={`badge ${SEV_BADGE[r.highest_severity]}`}>
                        {r.highest_severity}
                      </span>
                    </td>
                  </tr>
                ))}
                {!data?.top_regions?.length && (
                  <tr>
                    <td colSpan={4} className="text-gray" style={{ textAlign: 'center', padding: 24 }}>
                      No gap data available. Seed the database first.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Top Products */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Top Products by Gap</div>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Gaps</th>
                  <th>Opportunity</th>
                  <th>Avg Gap</th>
                </tr>
              </thead>
              <tbody>
                {(data?.top_products ?? []).map(p => (
                  <tr key={p.product_id}>
                    <td>
                      <div className="td-bold">{p.product_name}</div>
                      <div className="td-subtle">{p.brand}</div>
                    </td>
                    <td>{p.gap_count}</td>
                    <td className="opp-value">{formatVal(p.total_opportunity_value)}</td>
                    <td>
                      <span
                        className={`badge ${
                          p.avg_gap_pct > 40
                            ? 'badge-critical'
                            : p.avg_gap_pct > 20
                            ? 'badge-high'
                            : 'badge-medium'
                        }`}
                      >
                        {p.avg_gap_pct.toFixed(1)}%
                      </span>
                    </td>
                  </tr>
                ))}
                {!data?.top_products?.length && (
                  <tr>
                    <td colSpan={4} className="text-gray" style={{ textAlign: 'center', padding: 24 }}>
                      No product gap data
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Gap Type Breakdown */}
        <div className="card col-span-2">
          <div className="card-header">
            <div className="card-title">Gap Type Breakdown</div>
          </div>
          <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
            {Object.entries(typeBreakdown).map(([type, count]) => (
              <div key={type} className="kpi-card" style={{ minWidth: 150 }}>
                <div className="kpi-label">{type.replace(/_/g, ' ')}</div>
                <div className="kpi-value">{count as number}</div>
              </div>
            ))}
            {!Object.keys(typeBreakdown).length && (
              <div className="text-gray" style={{ padding: 16 }}>
                No breakdown data available
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
