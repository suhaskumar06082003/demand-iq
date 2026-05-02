import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'
import { ENDPOINTS } from '../../../shared/api/endpoints'
import { QUERY_KEYS } from '../../../shared/api/query-keys'
import type { GeoRegion, RegionLevel } from '../../../shared/types/api'

const LEVELS: Array<{ value: RegionLevel | ''; label: string }> = [
  { value: '', label: 'All Levels' },
  { value: 'state', label: 'States' },
  { value: 'district', label: 'Districts' },
  { value: 'taluk', label: 'Taluks' },
  { value: 'pincode', label: 'Pincodes' },
]

const INCOME_BADGE: Record<string, string> = {
  low: 'badge-low',
  lower_middle: 'badge-medium',
  middle: 'badge-blue',
  upper_middle: 'badge-high',
  high: 'badge-critical',
}

export default function RegionsPage() {
  const [search, setSearch] = useState('')
  const [level, setLevel] = useState<RegionLevel | ''>('state')
  const [debouncedSearch, setDebouncedSearch] = useState('')

  function handleSearch(val: string) {
    setSearch(val)
    // Simple debounce
    const timeout = setTimeout(() => setDebouncedSearch(val), 300)
    return () => clearTimeout(timeout)
  }

  const { data: regions, isLoading } = useQuery({
    queryKey: QUERY_KEYS.regions(level || undefined, undefined, debouncedSearch || undefined),
    queryFn: () =>
      api
        .get<GeoRegion[]>(ENDPOINTS.REGIONS, {
          params: {
            level: level || undefined,
            search: debouncedSearch || undefined,
            limit: 100,
          },
        })
        .then(r => r.data),
  })

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Geographic Intelligence</div>
        <h1>Region Explorer</h1>
        <p>Browse India's geographic hierarchy from state to pincode level</p>
      </div>

      <div className="card mb-24">
        <div className="form-row">
          <div className="form-group">
            <label className="form-label">Search regions</label>
            <input
              className="form-input"
              placeholder="Search by name, pincode, or code…"
              value={search}
              onChange={e => handleSearch(e.target.value)}
            />
          </div>
          <div className="form-group" style={{ maxWidth: 200 }}>
            <label className="form-label">Level</label>
            <select
              className="form-input form-select"
              value={level}
              onChange={e => setLevel(e.target.value as RegionLevel | '')}
            >
              {LEVELS.map(l => (
                <option key={l.value} value={l.value}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div className="card-title">{regions?.length ?? 0} regions</div>
        </div>
        {isLoading && (
          <div className="loading-center">
            <div className="spinner" />
          </div>
        )}
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Level</th>
                <th>State</th>
                <th>Population</th>
                <th>Income Class</th>
                <th>Tier</th>
                <th>Urban %</th>
              </tr>
            </thead>
            <tbody>
              {(regions ?? []).map(r => (
                <tr key={r.id}>
                  <td>
                    <div className="td-bold">{r.name}</div>
                    <div className="td-subtle">{r.code}</div>
                  </td>
                  <td>
                    <span className="badge badge-gray">{r.level}</span>
                  </td>
                  <td>{r.state_name ?? '—'}</td>
                  <td>{r.population?.toLocaleString() ?? '—'}</td>
                  <td>
                    {r.income_class ? (
                      <span className={`badge ${INCOME_BADGE[r.income_class] ?? 'badge-gray'}`}>
                        {r.income_class.replace('_', ' ')}
                      </span>
                    ) : (
                      '—'
                    )}
                  </td>
                  <td>{r.tier ? `Tier ${r.tier}` : '—'}</td>
                  <td>
                    {r.urban_population_pct != null ? `${r.urban_population_pct}%` : '—'}
                  </td>
                </tr>
              ))}
              {!isLoading && !regions?.length && (
                <tr>
                  <td
                    colSpan={7}
                    style={{ textAlign: 'center', padding: 32, color: '#94a3b8' }}
                  >
                    No regions found. Load geo seed data first.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
