import { createContext, useCallback, useEffect, useMemo, useState } from 'react'

export type AuthUser = { id: number; full_name: string; email: string; phone_number: string; role: 'super_admin' | 'user' }

type AuthContextValue = {
  user: AuthUser | null
  loading: boolean
  login: (identifier: string, password: string) => Promise<void>
  logout: () => void
  refreshUser: () => Promise<void>
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('fortiv_access_token')
    if (!token) { setUser(null); setLoading(false); return }
    try {
      const response = await fetch('/api/auth/me', { headers: { Authorization: `Bearer ${token}` } })
      if (!response.ok) throw new Error('Session expired')
      setUser(await response.json())
    } catch {
      localStorage.removeItem('fortiv_access_token')
      localStorage.removeItem('fortiv_refresh_token')
      setUser(null)
    } finally { setLoading(false) }
  }, [])

  useEffect(() => { refreshUser() }, [refreshUser])

  const login = async (identifier: string, password: string) => {
    const response = await fetch('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ identifier, password }) })
    const data = await response.json()
    if (!response.ok) throw new Error(data.detail || 'Login failed')
    localStorage.setItem('fortiv_access_token', data.access_token)
    localStorage.setItem('fortiv_refresh_token', data.refresh_token)
    setUser(data.user)
  }

  const logout = () => {
    localStorage.removeItem('fortiv_access_token')
    localStorage.removeItem('fortiv_refresh_token')
    setUser(null)
  }

  const value = useMemo(() => ({ user, loading, login, logout, refreshUser }), [user, loading, refreshUser])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
