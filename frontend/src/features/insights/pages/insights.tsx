import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { InsightResponse, InsightType } from '../../../shared/types/api'

const TYPES: Array<{ value: InsightType | ''; label: string }> = [
  { value: '', label: 'All Types' },
  { value: 'demand_gap', label: 'Demand Gap' },
  { value: 'coverage_issue', label: 'Coverage Issue' },
  { value: 'competitor_threat', label: 'Competitor Threat' },
  { value: 'opportunity', label: 'Opportunity' },
  { value: 'supply_issue', label: 'Supply Issue' },
  { value: 'seasonality', label: 'Seasonality' },
]

const TYPE_BADGE: Record<string, string> = {
  demand_gap: 'badge-critical',
  coverage_issue: 'badge-high',
  competitor_threat: 'badge-medium',
  opportunity: 'badge-blue',
  supply_issue: 'badge-critical',
  seasonality: 'badge-gray',
  price_anomaly: 'badge-medium',
}

export default function InsightsPage() {
  const [selectedType, setSelectedType] = useState<string>('')
  const [expanded, setExpanded] = useState<string | null>(null)
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: QUERY_KEYS.insights(undefined, selectedType || undefined),
    queryFn: () =>
      api
        .get<InsightResponse>(ENDPOINTS.INSIGHTS, {
          params: { insight_type: selectedType || undefined, limit: 30 },
        })
        .then(r => r.data),
  })

  const applyMutation = useMutation({
    mutationFn: (id: string) => api.post(ENDPOINTS.APPLY_INSIGHT(id)),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['insights'] }),
  })

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">AI Intelligence</div>
        <h1>Demand Insights</h1>
        <p>AI-generated explanations of why gaps exist and what to do about them</p>
      </div>

      {/* Filter tabs */}
      <div className="tabs mb-24">
        {TYPES.map(t => (
          <button
            key={t.value}
            className={`tab-btn${selectedType === t.value ? ' active' : ''}`}
            onClick={() => setSelectedType(t.value)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {isLoading && (
        <div className="loading-center">
          <div className="spinner" />
        </div>
      )}

      <div className="card">
        {(data?.items ?? []).map(insight => (
          <div
            key={insight.id}
            className="insight-item"
            style={{ cursor: 'pointer' }}
            onClick={() => setExpanded(expanded === insight.id ? null : insight.id)}
          >
            <div className="flex-between">
              <div className="flex gap-8" style={{ flexWrap: 'wrap' }}>
                <span className={`badge ${TYPE_BADGE[insight.insight_type] ?? 'badge-gray'}`}>
                  {insight.insight_type.replace(/_/g, ' ')}
                </span>
                {insight.region_name && (
                  <span className="badge badge-gray">{insight.region_name}</span>
                )}
                {insight.product_name && (
                  <span className="badge badge-blue">{insight.product_name}</span>
                )}
                {insight.is_applied && (
                  <span className="badge" style={{ background: '#d1fae5', color: '#065f46' }}>
                    Applied
                  </span>
                )}
              </div>
              <div className="flex gap-8" style={{ alignItems: 'center' }}>
                <span className="text-sm text-gray">
                  {(insight.confidence_score * 100).toFixed(0)}% confidence
                </span>
                <span style={{ color: '#94a3b8' }}>
                  {expanded === insight.id ? '▲' : '▼'}
                </span>
              </div>
            </div>
            <div className="insight-title" style={{ marginTop: 8 }}>{insight.title}</div>
            <div className="insight-summary">{insight.summary}</div>

            {expanded === insight.id && (
              <div
                style={{ marginTop: 16, borderTop: '1px solid #f1f5f9', paddingTop: 16 }}
                onClick={e => e.stopPropagation()}
              >
                {insight.why_analysis && (
                  <div style={{ marginBottom: 12 }}>
                    <div
                      style={{
                        fontSize: '0.75rem',
                        fontWeight: 700,
                        textTransform: 'uppercase',
                        color: '#64748b',
                        marginBottom: 4,
                      }}
                    >
                      Why it happened
                    </div>
                    <div className="insight-summary">{insight.why_analysis}</div>
                  </div>
                )}
                {insight.action_recommended && (
                  <div style={{ marginBottom: 12 }}>
                    <div
                      style={{
                        fontSize: '0.75rem',
                        fontWeight: 700,
                        textTransform: 'uppercase',
                        color: '#64748b',
                        marginBottom: 4,
                      }}
                    >
                      Recommended action
                    </div>
                    <div className="insight-summary" style={{ color: '#1d4ed8' }}>
                      {insight.action_recommended}
                    </div>
                  </div>
                )}
                {insight.expected_impact_pct != null && (
                  <div className="kpi-sub">
                    Expected impact: +{insight.expected_impact_pct.toFixed(1)}% improvement
                  </div>
                )}
                {!insight.is_applied && (
                  <button
                    className="btn btn-primary btn-sm"
                    style={{ marginTop: 12 }}
                    disabled={applyMutation.isPending}
                    onClick={() => applyMutation.mutate(insight.id)}
                  >
                    {applyMutation.isPending ? 'Applying…' : 'Mark as Applied'}
                  </button>
                )}
              </div>
            )}
          </div>
        ))}
        {!isLoading && !data?.items?.length && (
          <div className="empty-state">
            <h3>No insights yet</h3>
            <p>
              Insights are generated automatically from gap analysis. Seed the database to see
              examples.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
