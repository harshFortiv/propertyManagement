import type { ReactNode } from 'react'
import { Navigate } from 'react-router-dom'
import useAuth from '../hooks/useAuth'

export default function RoleGuard({ role, children }: { role: 'super_admin'; children: ReactNode }) {
  const { user } = useAuth()
  return user?.role === role ? <>{children}</> : <Navigate to="/dashboard" replace />
}
