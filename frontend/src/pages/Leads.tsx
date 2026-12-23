import { useEffect, useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { Plus, Search, X } from 'lucide-react'
import useAuth from '../hooks/useAuth'
import { api } from '../services/api'
import { leadService } from '../services/leadService'
import type {
  Lead,
  LeadActivity,
  LeadAnalyticsResponse,
} from '../types/api'

const channels = ['all', 'instagram', 'whatsapp', 'facebook', 'website', 'manual'] as const
type Channel = (typeof channels)[number]
const statuses = ['new', 'contacted', 'interested', 'converted'] as const

type AssignableUser = {
  id: number
  full_name: string
}

export default function Leads() {
  const { user } = useAuth()
  const [channel, setChannel] = useState<Channel>('all')
  const [leads, setLeads] = useState<Lead[]>([])
  const [analytics, setAnalytics] = useState<LeadAnalyticsResponse | null>(null)
  const [users, setUsers] = useState<AssignableUser[]>([])
  const [activities, setActivities] = useState<LeadActivity[]>([])
  const [selected, setSelected] = useState<Lead | null>(null)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [sort, setSort] = useState('created_at')
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showManual, setShowManual] = useState(false)
  const [manual, setManual] = useState({
    name: '',
    email: '',
    phone: '',
    source_campaign: '',
    message: '',
  })

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const [rows, stats] = await Promise.all([
        leadService.list(channel === 'all' ? undefined : channel),
        leadService.analytics(),
      ])
      setLeads(rows)
      setAnalytics(stats)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    setPage(1)
  }, [channel])

  useEffect(() => {
    if (user?.role === 'super_admin') {
      api.get<AssignableUser[]>('/users').then((r) => setUsers(r.data)).catch(() => {})
    }
  }, [user])

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase()
    return leads
      .filter((lead) => {
        if (status && lead.status !== status) return false
        if (!term) return true
        return [lead.name, lead.email, lead.phone, lead.source_campaign]
          .some((value) => value?.toLowerCase().includes(term))
      })
      .sort((a, b) => {
        if (sort === 'name') return a.name.localeCompare(b.name)
        if (sort === 'status') return a.status.localeCompare(b.status)
        return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      })
  }, [leads, search, status, sort])

  const pageSize = 10
  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize))
  const visible = filtered.slice((page - 1) * pageSize, page * pageSize)

  const openDetails = async (lead: Lead) => {
    setSelected(lead)
    setActivities([])
    try {
      setActivities(await leadService.activities(lead.id))
    } catch (err) {
      setError((err as Error).message)
    }
  }

  const updateStatus = async (lead: Lead, nextStatus: string) => {
    try {
      const updated = await leadService.updateStatus(lead.id, nextStatus)
      setLeads((rows) => rows.map((row) => (row.id === updated.id ? updated : row)))
      if (selected?.id === updated.id) setSelected(updated)
      await load()
    } catch (err) {
      setError((err as Error).message)
    }
  }

  const assign = async (lead: Lead, userId: number) => {
    try {
      const updated = await leadService.assign(lead.id, userId)
      setLeads((rows) => rows.map((row) => (row.id === updated.id ? updated : row)))
      if (selected?.id === updated.id) setSelected(updated)
    } catch (err) {
      setError((err as Error).message)
    }
  }

  const createManual = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    try {
      await leadService.createManual(manual)
      setManual({ name: '', email: '', phone: '', source_campaign: '', message: '' })
      setShowManual(false)
      await load()
    } catch (err) {
      setError((err as Error).message)
    }
  }

  const chartData = analytics?.channels.map((item) => ({
    channel: item.channel,
    total: item.total,
    converted: item.converted,
  })) ?? []
  const activeAnalytics =
    channel === 'all'
      ? analytics?.all
      : analytics?.channels.find((item) => item.channel === channel)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-teal-700">Buyer pipeline</p>
          <h1 className="text-2xl font-semibold text-[#10233f]">Lead management</h1>
        </div>
        <button className="btn-primary" onClick={() => setShowManual(true)}>
          <Plus size={16} /> Add manual lead
        </button>
      </div>

      {error && <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      {analytics && activeAnalytics && (
        <section className="grid gap-4 lg:grid-cols-[1fr_340px]">
          <div className="grid gap-3 sm:grid-cols-3 xl:grid-cols-6">
            {[
              ['Total', activeAnalytics.total],
              ['New', activeAnalytics.new],
              ['Contacted', activeAnalytics.contacted],
              ['Interested', activeAnalytics.interested],
              ['Converted', activeAnalytics.converted],
              ['Conversion', `${activeAnalytics.conversion_percentage}%`],
              [
                'Avg response',
                activeAnalytics.average_response_minutes === null
                  ? '—'
                  : `${activeAnalytics.average_response_minutes}m`,
              ],
            ].map(([label, value]) => (
              <div key={label} className="rounded-xl border border-slate-200 bg-white p-4">
                <p className="text-xs uppercase text-slate-500">{label}</p>
                <p className="mt-2 text-xl font-semibold text-[#10233f]">{value}</p>
              </div>
            ))}
          </div>
          <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-sm font-medium">Lead generation by channel</p>
            <div className="mt-3 h-44">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <XAxis dataKey="channel" tick={{ fontSize: 10 }} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="total" fill="#0f766e" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </section>
      )}

      <div className="flex flex-wrap gap-2">
        {channels.map((item) => (
          <button
            key={item}
            onClick={() => setChannel(item)}
            className={`rounded-lg px-4 py-2 text-sm ${channel === item ? 'bg-[#0f766e] text-white' : 'border bg-white text-slate-600'}`}
          >
            {item === 'all' ? 'All Leads' : item.charAt(0).toUpperCase() + item.slice(1)}
          </button>
        ))}
      </div>

      <section className="rounded-xl border border-slate-200 bg-white">
        <div className="flex flex-wrap gap-3 border-b p-4">
          <label className="relative flex-1">
            <Search size={16} className="absolute left-3 top-3 text-slate-400" />
            <input className="input-field pl-9" placeholder="Search name, email, phone or campaign" value={search} onChange={(e) => setSearch(e.target.value)} />
          </label>
          <select className="input-field w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            {statuses.map((item) => <option key={item} value={item}>{item}</option>)}
          </select>
          <select className="input-field w-auto" value={sort} onChange={(e) => setSort(e.target.value)}>
            <option value="created_at">Newest</option>
            <option value="name">Name</option>
            <option value="status">Status</option>
          </select>
        </div>
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">Loading leads…</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="p-4">Lead name</th>
                  <th className="p-4">Email</th>
                  <th className="p-4">Phone</th>
                  <th className="p-4">Source</th>
                  <th className="p-4">Campaign</th>
                  <th className="p-4">Date received</th>
                  <th className="p-4">Assigned user</th>
                  <th className="p-4">Status</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((lead) => (
                  <tr key={lead.id} className="cursor-pointer border-t hover:bg-slate-50" onClick={() => openDetails(lead)}>
                    <td className="p-4 font-medium">{lead.name}</td>
                    <td className="p-4">{lead.email || '—'}</td>
                    <td className="p-4">{lead.phone || '—'}</td>
                    <td className="p-4 capitalize">{lead.source_channel}</td>
                    <td className="p-4">{lead.source_campaign || '—'}</td>
                    <td className="p-4">{new Date(lead.created_at).toLocaleString()}</td>
                    <td className="p-4">{lead.assigned_user_name || 'Unassigned'}</td>
                    <td className="p-4"><span className="rounded-full bg-teal-50 px-2 py-1 text-xs capitalize">{lead.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!visible.length && <div className="p-12 text-center text-sm text-slate-500">No leads match this view.</div>}
          </div>
        )}
        <div className="flex items-center justify-between border-t p-4 text-sm">
          <span>{filtered.length} leads</span>
          <div className="flex gap-2">
            <button disabled={page <= 1} onClick={() => setPage((value) => value - 1)}>Previous</button>
            <span>Page {page} of {pageCount}</span>
            <button disabled={page >= pageCount} onClick={() => setPage((value) => value + 1)}>Next</button>
          </div>
        </div>
      </section>

      {showManual && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/40 p-4">
          <form onSubmit={createManual} className="w-full max-w-lg rounded-xl bg-white p-6">
            <div className="flex items-center justify-between"><h2 className="text-lg font-semibold">Add manual lead</h2><button type="button" onClick={() => setShowManual(false)}><X /></button></div>
            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              <input required className="input-field" placeholder="Lead name" value={manual.name} onChange={(e) => setManual({ ...manual, name: e.target.value })} />
              <input className="input-field" type="email" placeholder="Email" value={manual.email} onChange={(e) => setManual({ ...manual, email: e.target.value })} />
              <input className="input-field" placeholder="Phone" value={manual.phone} onChange={(e) => setManual({ ...manual, phone: e.target.value })} />
              <input className="input-field" placeholder="Campaign" value={manual.source_campaign} onChange={(e) => setManual({ ...manual, source_campaign: e.target.value })} />
              <textarea className="input-field sm:col-span-2" placeholder="Message" value={manual.message} onChange={(e) => setManual({ ...manual, message: e.target.value })} />
            </div>
            <button className="btn-primary mt-5" type="submit">Create lead</button>
          </form>
        </div>
      )}

      {selected && (
        <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/40 p-4">
          <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-xl bg-white p-6">
            <div className="flex items-start justify-between">
              <div><h2 className="text-xl font-semibold">{selected.name}</h2><p className="text-sm text-slate-500">{selected.source_channel} lead</p></div>
              <button onClick={() => setSelected(null)}><X /></button>
            </div>
            <dl className="mt-5 grid gap-3 sm:grid-cols-2 text-sm">
              <div><dt className="text-slate-500">Email</dt><dd>{selected.email || '—'}</dd></div>
              <div><dt className="text-slate-500">Phone</dt><dd>{selected.phone || '—'}</dd></div>
              <div><dt className="text-slate-500">Campaign</dt><dd>{selected.source_campaign || '—'}</dd></div>
              <div><dt className="text-slate-500">External ID</dt><dd>{selected.external_lead_id || '—'}</dd></div>
              <div className="sm:col-span-2"><dt className="text-slate-500">Message</dt><dd>{selected.message || '—'}</dd></div>
            </dl>
            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              <label className="text-sm">Status<select className="input-field mt-1" value={selected.status} onChange={(e) => updateStatus(selected, e.target.value)}>{statuses.map((item) => <option key={item}>{item}</option>)}</select></label>
              {user?.role === 'super_admin' && <label className="text-sm">Assigned user<select className="input-field mt-1" value={selected.assigned_user_id ?? ''} onChange={(e) => e.target.value && assign(selected, Number(e.target.value))}><option value="">Unassigned</option>{users.map((item) => <option key={item.id} value={item.id}>{item.full_name}</option>)}</select></label>}
            </div>
            <div className="mt-6"><h3 className="font-medium">Activity</h3><div className="mt-3 space-y-2">{activities.map((item) => <div key={item.id} className="rounded-lg border p-3 text-sm"><p className="font-medium">{item.activity_type.replace('_', ' ')}</p><p className="text-slate-500">{item.note || `${item.old_status ?? ''} → ${item.new_status ?? ''}`}</p><p className="mt-1 text-xs text-slate-400">{new Date(item.created_at).toLocaleString()}</p></div>)}</div></div>
          </div>
        </div>
      )}
    </div>
  )
}
