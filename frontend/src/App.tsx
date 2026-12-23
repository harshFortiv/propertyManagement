import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout'
import Dashboard from './pages/Dashboard'
import Properties from './pages/Properties'
import PropertyDetails from './pages/PropertyDetails'
import Recommendations from './pages/Recommendations'
import Leads from './pages/Leads'
import Login from './pages/Login'
import Register from './pages/Register'
import ProtectedRoute from './components/ProtectedRoute'
import RoleGuard from './components/RoleGuard'
import UserManagement from './pages/UserManagement'
import Profile from './pages/Profile'
import Inbox from './pages/Inbox'
import LeadAnalytics from './pages/LeadAnalytics'
import IntegrationSettings from './pages/IntegrationSettings'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/recommendations" element={<Recommendations />} />
          <Route path="/properties" element={<Properties />} />
          <Route path="/my-properties" element={<Properties mine />} />
          <Route path="/properties/:id" element={<PropertyDetails />} />
          <Route path="/leads" element={<RoleGuard role="super_admin"><Leads /></RoleGuard>} />
          <Route path="/inbox" element={<RoleGuard role="super_admin"><Inbox /></RoleGuard>} />
          <Route path="/lead-analytics" element={<RoleGuard role="super_admin"><LeadAnalytics /></RoleGuard>} />
          <Route path="/integrations" element={<RoleGuard role="super_admin"><IntegrationSettings /></RoleGuard>} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/users" element={<RoleGuard role="super_admin"><UserManagement /></RoleGuard>} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}
