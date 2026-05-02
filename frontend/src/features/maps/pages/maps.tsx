import { useEffect, useRef } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../../shared/api/client'

// Leaflet must be imported dynamically in React since it accesses `window`
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

interface HeatmapRegion {
  region_id: string
  name: string
  lat: number
  lon: number
  population: number
  level: string
  state_name: string
  opportunity_value: number
  gap_score: number
  coverage_score: number
  open_gaps: number
  income_class: string
  tier: number | null
}

interface OutletPoint {
  id: string
  name: string
  lat: number
  lon: number
  outlet_type: string
  region_name: string
  monthly_footfall: number
}

function getGapColor(gapScore: number): string {
  if (gapScore >= 0.55) return '#ef4444'   // critical red
  if (gapScore >= 0.40) return '#f97316'   // high orange
  if (gapScore >= 0.25) return '#eab308'   // medium yellow
  if (gapScore >= 0.10) return '#3b82f6'   // low blue
  return '#22c55e'                          // good green
}

function getCircleRadius(population: number): number {
  if (population > 5000000) return 30
  if (population > 1000000) return 20
  if (population > 500000) return 14
  return 9
}

const OUTLET_ICONS: Record<string, string> = {
  general_trade: '🏪',
  modern_trade: '🏬',
  quick_commerce: '⚡',
  ecommerce: '🛒',
  direct: '🚚',
}

export default function MapsPage() {
  const mapRef = useRef<L.Map | null>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const layersRef = useRef<L.LayerGroup | null>(null)

  const { data: regions, isLoading: regionsLoading } = useQuery<HeatmapRegion[]>({
    queryKey: ['maps-heatmap'],
    queryFn: () => api.get('/maps/heatmap').then(r => r.data),
  })

  const { data: outlets } = useQuery<OutletPoint[]>({
    queryKey: ['maps-outlets'],
    queryFn: () => api.get('/maps/outlets').then(r => r.data),
  })

  // Init map once
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return

    const map = L.map(containerRef.current, {
      center: [20.5937, 78.9629], // India center
      zoom: 5,
      zoomControl: true,
    })

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 18,
    }).addTo(map)

    layersRef.current = L.layerGroup().addTo(map)
    mapRef.current = map

    return () => {
      map.remove()
      mapRef.current = null
    }
  }, [])

  // Draw demand circles when data arrives
  useEffect(() => {
    if (!mapRef.current || !layersRef.current || !regions) return

    layersRef.current.clearLayers()

    regions.forEach(region => {
      if (!region.lat || !region.lon) return

      const color = getGapColor(region.gap_score)
      const radius = getCircleRadius(region.population)

      const circle = L.circleMarker([region.lat, region.lon], {
        radius,
        fillColor: color,
        color: '#fff',
        weight: 1.5,
        opacity: 0.9,
        fillOpacity: 0.75,
      })

      const opportunityCr = (region.opportunity_value / 10_000_000).toFixed(1)
      circle.bindPopup(`
        <div style="min-width:200px; font-family: sans-serif;">
          <div style="font-weight:700; font-size:14px; margin-bottom:6px;">${region.name}</div>
          <div style="color:#64748b; font-size:12px; margin-bottom:8px;">${region.state_name} · ${region.level} · Tier ${region.tier ?? 'N/A'}</div>
          <table style="width:100%; font-size:12px; border-collapse:collapse;">
            <tr><td style="padding:2px 0; color:#64748b;">Population</td><td style="text-align:right; font-weight:600;">${(region.population / 1e6).toFixed(1)}M</td></tr>
            <tr><td style="padding:2px 0; color:#64748b;">Demand Gap</td><td style="text-align:right; font-weight:600; color:${color};">${(region.gap_score * 100).toFixed(0)}%</td></tr>
            <tr><td style="padding:2px 0; color:#64748b;">Coverage</td><td style="text-align:right; font-weight:600;">${(region.coverage_score * 100).toFixed(0)}%</td></tr>
            <tr><td style="padding:2px 0; color:#64748b;">Opportunity</td><td style="text-align:right; font-weight:600; color:#3b82f6;">₹${opportunityCr}Cr</td></tr>
            <tr><td style="padding:2px 0; color:#64748b;">Open Gaps</td><td style="text-align:right; font-weight:600; color:#ef4444;">${region.open_gaps}</td></tr>
          </table>
        </div>
      `, { maxWidth: 240 })

      layersRef.current?.addLayer(circle)
    })

    // Draw outlet markers
    outlets?.forEach(outlet => {
      if (!outlet.lat || !outlet.lon) return
      const icon = L.divIcon({
        html: `<div style="font-size:18px; line-height:1;">${OUTLET_ICONS[outlet.outlet_type] ?? '📍'}</div>`,
        className: '',
        iconSize: [24, 24],
        iconAnchor: [12, 12],
      })
      const marker = L.marker([outlet.lat, outlet.lon], { icon })
      marker.bindPopup(`
        <div style="font-family:sans-serif; font-size:12px;">
          <div style="font-weight:700; font-size:13px; margin-bottom:4px;">${outlet.name}</div>
          <div style="color:#64748b;">${outlet.region_name}</div>
          <div style="margin-top:4px;">Type: <strong>${outlet.outlet_type.replace('_', ' ')}</strong></div>
          <div>Footfall: <strong>${outlet.monthly_footfall.toLocaleString()}/mo</strong></div>
        </div>
      `)
      layersRef.current?.addLayer(marker)
    })
  }, [regions, outlets])

  const critical = regions?.filter(r => r.gap_score >= 0.55).length ?? 0
  const highOpp = regions?.filter(r => r.opportunity_value > 1_000_000).length ?? 0

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', gap: 16 }}>
      {/* Header */}
      <div className="page-header" style={{ marginBottom: 0, paddingBottom: 12 }}>
        <div className="eyebrow">Geospatial Intelligence</div>
        <h1>Demand Heatmap — India</h1>
        <p>Pincode-level demand intensity, outlet distribution, and gap analysis on live map</p>
      </div>

      {/* Legend + Stats strip */}
      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center' }}>
        <div className="card" style={{ padding: '8px 16px', display: 'flex', gap: 16, alignItems: 'center', flexWrap: 'wrap' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600 }}>DEMAND GAP</span>
          {[
            { color: '#ef4444', label: '>55% Critical' },
            { color: '#f97316', label: '40-55% High' },
            { color: '#eab308', label: '25-40% Medium' },
            { color: '#3b82f6', label: '10-25% Low' },
            { color: '#22c55e', label: '<10% Good' },
          ].map(({ color, label }) => (
            <div key={label} style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
              <div style={{ width: 12, height: 12, borderRadius: '50%', background: color }} />
              <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>{label}</span>
            </div>
          ))}
        </div>
        <div className="kpi-card" style={{ minWidth: 120, padding: '8px 14px' }}>
          <div className="kpi-label">Critical Regions</div>
          <div className="kpi-value kpi-red">{critical}</div>
        </div>
        <div className="kpi-card" style={{ minWidth: 120, padding: '8px 14px' }}>
          <div className="kpi-label">High Opportunity</div>
          <div className="kpi-value kpi-blue">{highOpp}</div>
        </div>
        <div className="kpi-card" style={{ minWidth: 120, padding: '8px 14px' }}>
          <div className="kpi-label">Outlets Mapped</div>
          <div className="kpi-value kpi-green">{outlets?.length ?? 0}</div>
        </div>
      </div>

      {/* Map container */}
      <div className="card" style={{ flex: 1, padding: 0, overflow: 'hidden', minHeight: 480, position: 'relative' }}>
        {regionsLoading && (
          <div style={{
            position: 'absolute', inset: 0, zIndex: 1000,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            background: 'rgba(0,0,0,0.4)',
          }}>
            <div style={{ color: '#fff', display: 'flex', gap: 10, alignItems: 'center' }}>
              <div className="spinner" />
              Loading demand data...
            </div>
          </div>
        )}
        <div ref={containerRef} style={{ width: '100%', height: '100%', minHeight: 480 }} />
      </div>
    </div>
  )
}
