import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { DashboardSummary } from '../../../shared/types/api'
import KeyMetrics from '../components/kpi-cards/KeyMetrics'
import DemandChart from '../components/charts/DemandChart'

function formatCr(val: number) {
  if (val >= 1e7) return `₹${(val / 1e7).toFixed(1)}Cr`
  if (val >= 1e5) return `₹${(val / 1e5).toFixed(1)}L`
  return `₹${val.toFixed(0)}`
}

const TYPE_BADGE: Record<string, string> = {
  demand_gap: 'badge-critical',
  coverage_issue: 'badge-high',
  competitor_threat: 'badge-medium',
  opportunity: 'badge-blue',
  supply_issue: 'badge-critical',
  seasonality: 'badge-gray',
  price_anomaly: 'badge-medium',
}

export default function DashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: QUERY_KEYS.dashboard,
    queryFn: () => api.get<DashboardSummary>(ENDPOINTS.DASHBOARD_SUMMARY).then(r => r.data),
  })

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Executive Scorecard</div>
        <h1>Demand Intelligence Overview</h1>
        <p>Hyperlocal FMCG opportunity, gaps, and AI recommendations in one view</p>
      </div>

      <KeyMetrics />

      <div className="grid-2 mt-24">
        {/* Demand vs Actual Chart */}
        <div className="card col-span-2">
          <div className="card-header">
            <div>
              <div className="card-title">Demand vs Actual Sales — Last 7 Days</div>
              <div className="card-subtitle">Estimated demand from model vs actual recorded sales</div>
            </div>
            <Link to="/demand" className="btn btn-secondary btn-sm">Explore →</Link>
          </div>
          <DemandChart />
        </div>

        {/* Top Opportunities */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Top Opportunity Regions</div>
            <Link to="/gaps" className="btn btn-ghost btn-sm">View all</Link>
          </div>
          {isLoading ? (
            <div className="loading-center"><div className="spinner" /></div>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Region</th>
                    <th>Opportunity</th>
                    <th>Gap %</th>
                    <th>Coverage</th>
                  </tr>
                </thead>
                <tbody>
                  {(data?.top_opportunities ?? []).map(r => (
                    <tr key={r.region_id}>
                      <td>
                        <div className="td-bold">{r.region_name}</div>
                        <div className="td-subtle">{r.state_name}</div>
                      </td>
                      <td className="opp-value">{formatCr(r.opportunity_value)}</td>
                      <td>
                        <span className="badge badge-critical">{r.gap_pct.toFixed(0)}%</span>
                      </td>
                      <td>
                        <div className="progress-bar" style={{ width: 80 }}>
                          <div
                            className={`progress-fill ${r.coverage_score < 0.5 ? 'progress-red' : 'progress-blue'}`}
                            style={{ width: `${r.coverage_score * 100}%` }}
                          />
                        </div>
                        <div className="text-sm text-gray">{(r.coverage_score * 100).toFixed(0)}%</div>
                      </td>
                    </tr>
                  ))}
                  {!data?.top_opportunities?.length && (
                    <tr>
                      <td colSpan={4} className="text-gray" style={{ textAlign: 'center', padding: 24 }}>
                        No data yet
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Recent Insights */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Recent AI Insights</div>
            <Link to="/insights" className="btn btn-ghost btn-sm">View all</Link>
          </div>
          {isLoading ? (
            <div className="loading-center"><div className="spinner" /></div>
          ) : (
            <div>
              {(data?.recent_insights ?? []).map(i => (
                <div key={i.id} className="insight-item">
                  <div className="insight-meta">
                    <span className={`badge ${TYPE_BADGE[i.insight_type] ?? 'badge-gray'}`}>
                      {i.insight_type.replace('_', ' ')}
                    </span>
                    <span>{(i.confidence_score * 100).toFixed(0)}% confidence</span>
                  </div>
                  <div className="insight-title" style={{ marginTop: 6 }}>{i.title}</div>
                  <div className="insight-summary">
                    {i.summary.length > 120 ? `${i.summary.slice(0, 120)}…` : i.summary}
                  </div>
                </div>
              ))}
              {!data?.recent_insights?.length && (
                <div className="empty-state"><p>No insights generated yet</p></div>
              )}
            </div>
          )}
        </div>

        {/* Coverage Summary */}
        <div className="card col-span-2">
          <div className="card-header">
            <div className="card-title">Coverage by Channel</div>
            <div className="card-subtitle">
              {data?.coverage_summary?.active_outlets?.toLocaleString()} active outlets
            </div>
          </div>
          <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap' }}>
            {Object.entries(data?.coverage_summary?.by_channel ?? {}).map(([channel, count]) => (
              <div key={channel} className="kpi-card" style={{ minWidth: 140 }}>
                <div className="kpi-label">{channel.replace('_', ' ')}</div>
                <div className="kpi-value kpi-blue">{count}</div>
                <div className="kpi-sub">outlets</div>
              </div>
            ))}
            {!data?.coverage_summary?.by_channel && (
              <div className="text-gray">No outlet data</div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
