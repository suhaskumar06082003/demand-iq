export interface UserInfo {
  id: string
  email: string
  username: string
  role: 'super_admin' | 'admin' | 'analyst' | 'field_agent' | 'viewer'
  tenant_id: string | null
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: UserInfo
}

export interface KPISummary {
  total_regions_tracked: number
  active_outlets: number
  open_gaps: number
  critical_gaps: number
  total_opportunity_value_cr: number
  avg_coverage_score: number
  top_state: string
}

export interface DemandVsActualPoint {
  label: string
  estimated_demand: number
  actual_sales: number
  gap: number
}

export interface OpportunityRegion {
  region_id: string
  region_name: string
  state_name: string | null
  opportunity_value: number
  gap_pct: number
  coverage_score: number
  action_count: number
}

export interface CoverageSummary {
  total_outlets: number
  active_outlets: number
  coverage_pct: number
  by_channel: Record<string, number>
}

export interface DashboardSummary {
  kpis: KPISummary
  demand_vs_actual: DemandVsActualPoint[]
  top_opportunities: OpportunityRegion[]
  recent_insights: Array<{
    id: string
    title: string
    summary: string
    insight_type: string
    confidence_score: number
    created_at: string
  }>
  coverage_summary: CoverageSummary
}

export interface DemandFactors {
  weather_factor: number
  season_factor: number
  promo_factor: number
  competitor_factor: number
  coverage_score: number
}

export interface DemandEstimate {
  region_id: string
  region_name: string
  product_id: string | null
  product_name: string | null
  date: string
  base_demand: number
  adjusted_demand: number
  actual_sales: number | null
  gap: number | null
  gap_pct: number | null
  opportunity_value: number
  factors: DemandFactors
  data_quality_score: number
}

export type GapType = 'demand_gap' | 'coverage_gap' | 'supply_gap' | 'market_share_gap'
export type AlertSeverity = 'low' | 'medium' | 'high' | 'critical'

export interface GapAlert {
  id: string
  region_id: string
  product_id: string | null
  gap_type: GapType
  severity: AlertSeverity
  title: string
  description: string | null
  expected_demand: number
  actual_value: number
  gap_pct: number
  opportunity_value: number
  is_resolved: boolean
  created_at: string
}

export interface RegionGap {
  region_id: string
  region_name: string
  state_name: string | null
  gap_count: number
  total_opportunity_value: number
  highest_severity: AlertSeverity
}

export interface ProductGap {
  product_id: string
  product_name: string
  brand: string
  gap_count: number
  total_opportunity_value: number
  avg_gap_pct: number
}

export interface GapOverview {
  total_gaps: number
  critical_gaps: number
  high_gaps: number
  total_opportunity_value: number
  top_regions: RegionGap[]
  top_products: ProductGap[]
  gap_type_breakdown: Record<string, number>
}

export type InsightType =
  | 'demand_gap'
  | 'coverage_issue'
  | 'competitor_threat'
  | 'opportunity'
  | 'supply_issue'
  | 'seasonality'
  | 'price_anomaly'

export interface InsightItem {
  id: string
  region_id: string
  region_name: string | null
  product_id: string | null
  product_name: string | null
  insight_type: InsightType
  title: string
  summary: string
  why_analysis: string | null
  action_recommended: string | null
  expected_impact_pct: number | null
  confidence_score: number
  is_applied: boolean
  created_at: string
}

export interface InsightResponse {
  items: InsightItem[]
  total: number
}

export type TaskStatus = 'pending' | 'in_progress' | 'completed' | 'cancelled'
export type TaskPriority = 'low' | 'medium' | 'high' | 'critical'

export interface ActionTask {
  id: string
  title: string
  description: string | null
  region_id: string | null
  product_id: string | null
  insight_id: string | null
  assignee_id: string | null
  status: TaskStatus
  priority: TaskPriority
  due_date: string | null
  completed_at: string | null
  result_notes: string | null
  created_at: string
  updated_at: string
}

export interface ActionStats {
  total: number
  pending: number
  in_progress: number
  completed: number
  overdue: number
}

export type RegionLevel = 'country' | 'state' | 'district' | 'taluk' | 'pincode'
export type IncomeClass = 'low' | 'lower_middle' | 'middle' | 'upper_middle' | 'high'

export interface GeoRegion {
  id: string
  name: string
  code: string
  level: RegionLevel
  population: number
  state_name: string | null
  district_name: string | null
  pincode: string | null
  income_class: IncomeClass | null
  tier: number | null
  area_sqkm?: number | null
  urban_population_pct?: number | null
  latitude?: number | null
  longitude?: number | null
  parent_id?: string | null
}

export type ProductCategory =
  | 'beverages'
  | 'snacks'
  | 'dairy'
  | 'personal_care'
  | 'home_care'
  | 'staples'
  | 'confectionery'
  | 'frozen'
  | 'bakery'
  | 'other'

export interface Competitor {
  id: string
  name: string
  brand: string
  category: ProductCategory
  region_id: string | null
  market_share_pct: number
  avg_price: number | null
  distribution_score: number
  ecommerce_rating: number | null
  ecommerce_reviews_count: number
  quick_commerce_available: boolean
  stock_availability_pct: number
  data_source: string
  scraped_at: string | null
}

export interface WhyCompetitorWinning {
  reason: string
  impact: 'high' | 'medium' | 'low'
  evidence: string
}

export interface CompetitorAnalysis {
  region_id: string | null
  category: ProductCategory
  our_market_share: number
  competitors: Competitor[]
  market_position: string
  why_competitors_winning: WhyCompetitorWinning[]
  quick_commerce_gap: boolean
  ecommerce_gap: boolean
  recommended_actions: string[]
  total_market_value_cr: number | null
}
