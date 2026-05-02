import { Routes, Route, Navigate } from 'react-router-dom'
import AppLayout from '../layouts/app-layout'
import LoginPage from '../../features/auth/pages/login'
import DashboardPage from '../../features/dashboard/pages/dashboard'
import RegionsPage from '../../features/regions/pages/regions'
import GapsPage from '../../features/gaps/pages/gaps'
import InsightsPage from '../../features/insights/pages/insights'
import ActionsPage from '../../features/actions/pages/actions'
import CompetitorsPage from '../../features/competitors/pages/competitors'
import DemandPage from '../../features/demand/pages/demand'
import QueryPage from '../../features/query/pages/query'
import MapsPage from '../../features/maps/pages/maps'
import { useAuth } from '../store/auth.store'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

export default function AppRouter() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="query" element={<QueryPage />} />
        <Route path="maps" element={<MapsPage />} />
        <Route path="demand" element={<DemandPage />} />
        <Route path="regions" element={<RegionsPage />} />
        <Route path="gaps" element={<GapsPage />} />
        <Route path="insights" element={<InsightsPage />} />
        <Route path="actions" element={<ActionsPage />} />
        <Route path="competitors" element={<CompetitorsPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
