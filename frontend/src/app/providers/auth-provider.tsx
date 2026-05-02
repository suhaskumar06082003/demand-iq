import { useState, type ReactNode } from 'react'
import { AuthContext, loadAuthFromStorage } from '../store/auth.store'
import type { UserInfo } from '../../shared/types/api'

export function AuthProvider({ children }: { children: ReactNode }) {
  const stored = loadAuthFromStorage()
  const [token, setToken] = useState<string | null>(stored.token)
  const [user, setUser] = useState<UserInfo | null>(stored.user)

  function login(newToken: string, newUser: UserInfo) {
    localStorage.setItem('demandiq_token', newToken)
    localStorage.setItem('demandiq_user', JSON.stringify(newUser))
    setToken(newToken)
    setUser(newUser)
  }

  function logout() {
    localStorage.removeItem('demandiq_token')
    localStorage.removeItem('demandiq_user')
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ token, user, isAuthenticated: !!token, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
