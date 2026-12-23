import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import {
  BarChart3,
  Building2,
  Inbox,
  Menu,
  Settings,
  Sparkles,
  UserCircle,
  Users,
  X,
} from 'lucide-react'
import fortivLogo from '../../assets/fortiv-solutions-logo.png'
import useAuth from '../../hooks/useAuth'

const dashboardNav = [
  { to: '/dashboard', label: 'Overview', icon: BarChart3 },
  { to: '/recommendations', label: 'Recommendations', icon: Sparkles },
  { to: '/properties', label: 'Property inventory', icon: Building2 },
]

const managementNav = [
  { to: '/leads', label: 'Lead management', icon: Users },
  { to: '/inbox', label: 'Omnichannel inbox', icon: Inbox },
  { to: '/lead-analytics', label: 'Lead analytics', icon: BarChart3 },
]

const administrationNav = [
  { to: '/users', label: 'User management', icon: Users },
  { to: '/integrations', label: 'Integration settings', icon: Settings },
]

export default function AppLayout() {
  const [open, setOpen] = useState(false)
  const { user, logout } = useAuth()
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {open && <button aria-label="Close navigation" className="fixed inset-0 z-30 bg-slate-950/30 lg:hidden" onClick={() => setOpen(false)} />}
      <aside className={`fixed inset-y-0 left-0 z-40 w-72 bg-[#071b34] text-white transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="flex h-28 items-center justify-between px-7">
          <div className="min-w-0">
            <img src={fortivLogo} alt="Fortiv Solutions" className="h-14 w-auto max-w-[230px] object-contain object-left" />
            <p className="mt-1 pl-1 text-[10px] font-medium uppercase tracking-[0.18em] text-slate-400">Intelligent Property Platform</p>
          </div>
          <button className="lg:hidden" onClick={() => setOpen(false)}><X /></button>
        </div>
        <nav className="mt-5 space-y-1 px-4">
          <p className="px-4 pb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">Dashboard</p>
          {dashboardNav.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-lg px-4 py-3 text-sm transition ${isActive ? 'bg-teal-400/15 text-teal-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}>
              <Icon size={18} />{label}
            </NavLink>
          ))}
          {user?.role === 'super_admin' ? (
            <>
              <p className="px-4 pb-2 pt-5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">Management</p>
              {managementNav.map(({ to, label, icon: Icon }) => (
                <NavLink key={to} to={to} onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-lg px-4 py-3 text-sm ${isActive ? 'bg-teal-400/15 text-teal-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}>
                  <Icon size={18} />{label}
                </NavLink>
              ))}
              <p className="px-4 pb-2 pt-5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">Administration</p>
              {administrationNav.map(({ to, label, icon: Icon }) => (
                <NavLink key={to} to={to} onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-lg px-4 py-3 text-sm ${isActive ? 'bg-teal-400/15 text-teal-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}>
                  <Icon size={18} />{label}
                </NavLink>
              ))}
              <NavLink to="/profile" onClick={() => setOpen(false)} className={({ isActive }) => `mt-3 flex items-center gap-3 rounded-lg px-4 py-3 text-sm ${isActive ? 'bg-teal-400/15 text-teal-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}><UserCircle size={18}/>Profile</NavLink>
            </>
          ) : (
            <>
              <NavLink to="/my-properties" onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-lg px-4 py-3 text-sm ${isActive ? 'bg-teal-400/15 text-teal-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}><Building2 size={18}/>My properties</NavLink>
              <NavLink to="/profile" onClick={() => setOpen(false)} className={({ isActive }) => `flex items-center gap-3 rounded-lg px-4 py-3 text-sm ${isActive ? 'bg-teal-400/15 text-teal-300' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}><UserCircle size={18}/>Profile</NavLink>
            </>
          )}
        </nav>
        <div className="absolute bottom-6 left-4 right-4 rounded-xl border border-white/10 bg-white/5 p-4">
          <p className="text-xs text-slate-400">Workspace</p><p className="mt-1 text-sm font-medium">{user?.full_name}</p><p className="text-xs text-slate-400">{user?.role}</p><button onClick={logout} className="mt-3 text-xs text-teal-300">Logout</button>
        </div>
      </aside>
      <div className="lg:pl-72">
        <header className="sticky top-0 z-20 flex h-16 items-center border-b border-slate-200 bg-white/95 px-5 backdrop-blur lg:px-8">
          <button className="mr-3 lg:hidden" onClick={() => setOpen(true)}><Menu /></button>
          <p className="text-sm font-medium text-slate-500">Real Estate Intelligence</p>
          <div className="ml-auto flex h-9 w-9 items-center justify-center rounded-full bg-[#0f766e] text-xs font-semibold text-white">{user?.full_name?.split(' ').map(x=>x[0]).join('').slice(0,2).toUpperCase() || 'FS'}</div>
        </header>
        <main className="p-5 lg:p-8"><Outlet /></main>
      </div>
    </div>
  )
}
