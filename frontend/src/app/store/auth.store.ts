import { createContext, useContext } from 'react'
import type { UserInfo } from '../../shared/types/api'

export interface AuthState {
  user: UserInfo | null
  token: string | null
  isAuthenticated: boolean
  login: (token: string, user: UserInfo) => void
  logout: () => void
}

export const AuthContext = createContext<AuthState>({
  user: null,
  token: null,
  isAuthenticated: false,
  login: () => {},
  logout: () => {},
})

export function useAuth(): AuthState {
  return useContext(AuthContext)
}

export function loadAuthFromStorage(): { token: string | null; user: UserInfo | null } {
  try {
    const token = localStorage.getItem('demandiq_token')
    const userRaw = localStorage.getItem('demandiq_user')
    const user: UserInfo | null = userRaw ? JSON.parse(userRaw) : null
    return { token, user }
  } catch {
    return { token: null, user: null }
  }
}
