import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../store/auth.store'

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: '▦' },
  { to: '/query', label: 'AI Query', icon: '◈' },
  { to: '/maps', label: 'Demand Map', icon: '◉' },
  { to: '/demand', label: 'Demand Engine', icon: '≋' },
  { to: '/gaps', label: 'Gap Analysis', icon: '⚡' },
  { to: '/insights', label: 'AI Insights', icon: '✦' },
  { to: '/competitors', label: 'Competitors', icon: '⊕' },
  { to: '/regions', label: 'Regions', icon: '⊞' },
  { to: '/actions', label: 'Action Center', icon: '◀' },
]

export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="brand">
          <span className="brand-icon">◈</span>
          <span>DemandIQ</span>
        </div>
        <div className="sidebar-label">PLATFORM</div>
        <nav>
          {NAV_ITEMS.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => `nav-item${isActive ? ' nav-item--active' : ''}`}
            >
              <span className="nav-icon">{icon}</span>
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-pill">
            <div className="user-avatar">{user?.username?.charAt(0).toUpperCase() ?? 'U'}</div>
            <div className="user-info">
              <div className="user-name">{user?.username ?? 'User'}</div>
              <div className="user-role">{user?.role?.replace('_', ' ') ?? ''}</div>
            </div>
          </div>
          <button className="logout-btn" onClick={handleLogout}>Sign out</button>
        </div>
      </aside>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  )
}
