export const QUERY_KEYS = {
  dashboard: ['dashboard'] as const,
  demand: (regionId: string, productId?: string) =>
    ['demand', regionId, productId ?? ''] as const,
  gapsOverview: ['gaps', 'overview'] as const,
  gapsForRegion: (regionId: string) => ['gaps', 'region', regionId] as const,
  insights: (regionId?: string, type?: string) =>
    ['insights', regionId ?? '', type ?? ''] as const,
  actions: (status?: string) => ['actions', status ?? ''] as const,
  actionStats: ['actions', 'stats'] as const,
  states: ['regions', 'states'] as const,
  regions: (level?: string, state?: string, search?: string) =>
    ['regions', level ?? '', state ?? '', search ?? ''] as const,
  region: (id: string) => ['regions', id] as const,
  competitors: (category: string, regionId?: string) =>
    ['competitors', category, regionId ?? ''] as const,
} as const
