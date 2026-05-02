import { useQuery } from '@tanstack/react-query'
import { api } from '../../../../shared/api/client'
import { ENDPOINTS } from '../../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../../shared/api/query-keys'
import type { DashboardSummary, DemandVsActualPoint } from '../../../../shared/types/api'

function BarChart({ data }: { data: DemandVsActualPoint[] }) {
  const W = 580
  const H = 180
  const PAD = { top: 16, right: 8, bottom: 32, left: 48 }
  const maxVal = Math.max(...data.map(d => Math.max(d.estimated_demand, d.actual_sales)), 1)
  const chartW = W - PAD.left - PAD.right
  const chartH = H - PAD.top - PAD.bottom
  const barGroupW = chartW / data.length
  const barW = Math.min(barGroupW * 0.38, 24)

  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ width: '100%', height: 'auto' }}>
      {/* Y grid lines */}
      {[0, 0.25, 0.5, 0.75, 1].map(pct => {
        const y = PAD.top + chartH * (1 - pct)
        const val = Math.round(maxVal * pct)
        return (
          <g key={pct}>
            <line
              x1={PAD.left} y1={y}
              x2={W - PAD.right} y2={y}
              stroke="#e2e8f0" strokeWidth={1}
            />
            <text x={PAD.left - 6} y={y + 4} textAnchor="end" fontSize={9} fill="#94a3b8">
              {val >= 1000 ? `${(val / 1000).toFixed(0)}K` : val}
            </text>
          </g>
        )
      })}

      {data.map((d, i) => {
        const x = PAD.left + i * barGroupW + barGroupW / 2
        const estH = (d.estimated_demand / maxVal) * chartH
        const actH = (d.actual_sales / maxVal) * chartH
        const label = d.label.length > 5 ? d.label.slice(5) : d.label

        return (
          <g key={i}>
            {/* Estimated demand bar */}
            <rect
              x={x - barW - 2}
              y={PAD.top + chartH - estH}
              width={barW}
              height={estH}
              rx={3}
              fill="#bfdbfe"
            />
            {/* Actual sales bar */}
            <rect
              x={x + 2}
              y={PAD.top + chartH - actH}
              width={barW}
              height={actH}
              rx={3}
              fill="#3b82f6"
            />
            <text x={x} y={H - 6} textAnchor="middle" fontSize={9} fill="#94a3b8">
              {label}
            </text>
          </g>
        )
      })}
    </svg>
  )
}

export default function DemandChart() {
  const { data, isLoading } = useQuery({
    queryKey: QUERY_KEYS.dashboard,
    queryFn: () => api.get<DashboardSummary>(ENDPOINTS.DASHBOARD_SUMMARY).then(r => r.data),
  })

  if (isLoading) {
    return (
      <div className="loading-center" style={{ minHeight: 180 }}>
        <div className="spinner" />
      </div>
    )
  }

  const points = data?.demand_vs_actual ?? []

  if (!points.length) {
    return (
      <div className="empty-state" style={{ minHeight: 180 }}>
        <p>No demand data available</p>
      </div>
    )
  }

  return (
    <div>
      <div className="chart-container">
        <BarChart data={points} />
      </div>
      <div className="chart-legend">
        <span>
          <span className="chart-legend-dot" style={{ background: '#bfdbfe' }} />
          Estimated Demand
        </span>
        <span>
          <span className="chart-legend-dot" style={{ background: '#3b82f6' }} />
          Actual Sales
        </span>
      </div>
    </div>
  )
}
