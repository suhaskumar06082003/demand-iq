export const ENDPOINTS = {
  // Auth
  LOGIN: '/auth/login',
  ME: '/auth/me',

  // Dashboard
  DASHBOARD_SUMMARY: '/dashboard/summary',

  // Demand
  DEMAND_REGION: (regionId: string) => `/demand/region/${regionId}`,

  // Gaps
  GAPS_OVERVIEW: '/gaps/',
  GAPS_FOR_REGION: (regionId: string) => `/gaps/region/${regionId}`,
  RESOLVE_GAP: (gapId: string) => `/gaps/${gapId}/resolve`,

  // Insights
  INSIGHTS: '/insights/',
  APPLY_INSIGHT: (insightId: string) => `/insights/${insightId}/apply`,

  // Actions
  ACTIONS: '/actions/',
  ACTION_DETAIL: (id: string) => `/actions/${id}`,
  ACTION_STATS: '/actions/stats',

  // Regions
  STATES: '/regions/states',
  REGIONS: '/regions/',
  REGION_DETAIL: (id: string) => `/regions/${id}`,

  // Competitors
  COMPETITOR_ANALYSIS: '/competitors/analysis',

  // AI Query
  QUERY: '/query/',

  // Maps
  MAPS_HEATMAP: '/maps/heatmap',
  MAPS_OUTLETS: '/maps/outlets',

  // Weather
  WEATHER_SYNC: '/weather/sync',
  WEATHER_CURRENT: (regionId: string) => `/weather/current/${regionId}`,
} as const
