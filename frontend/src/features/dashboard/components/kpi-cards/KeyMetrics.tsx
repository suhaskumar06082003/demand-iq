import { useQuery } from '@tanstack/react-query'
import { api } from '../../../../shared/api/client'
import { ENDPOINTS } from '../../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../../shared/api/query-keys'
import type { DashboardSummary } from '../../../../shared/types/api'

export default function KeyMetrics() {
  const { data, isLoading } = useQuery({
    queryKey: QUERY_KEYS.dashboard,
    queryFn: () => api.get<DashboardSummary>(ENDPOINTS.DASHBOARD_SUMMARY).then(r => r.data),
  })

  if (isLoading) {
    return (
      <div className="kpi-grid">
        {[1, 2, 3, 4, 5].map(i => (
          <div key={i} className="kpi-card" style={{ opacity: 0.5 }}>
            <div className="kpi-label">Loading…</div>
            <div className="kpi-value">—</div>
          </div>
        ))}
      </div>
    )
  }

  const kpi = data?.kpis

  const cards = [
    {
      label: 'Regions Tracked',
      value: kpi?.total_regions_tracked?.toLocaleString() ?? '—',
      sub: 'Across India',
      color: '',
    },
    {
      label: 'Active Outlets',
      value: kpi?.active_outlets?.toLocaleString() ?? '—',
      sub: 'Coverage points',
      color: 'kpi-blue',
    },
    {
      label: 'Open Gaps',
      value: kpi?.open_gaps?.toLocaleString() ?? '—',
      sub: `${kpi?.critical_gaps ?? 0} critical`,
      color: 'kpi-orange',
    },
    {
      label: 'Opportunity Value',
      value: kpi ? `₹${kpi.total_opportunity_value_cr.toFixed(1)}Cr` : '—',
      sub: 'Uncaptured potential',
      color: 'kpi-green',
    },
    {
      label: 'Top State',
      value: kpi?.top_state ?? '—',
      sub: 'Highest opportunity',
      color: '',
    },
  ]

  return (
    <div className="kpi-grid">
      {cards.map(c => (
        <div key={c.label} className="kpi-card">
          <div className="kpi-label">{c.label}</div>
          <div className={`kpi-value ${c.color}`}>{c.value}</div>
          <div className="kpi-sub">{c.sub}</div>
        </div>
      ))}
    </div>
  )
}
