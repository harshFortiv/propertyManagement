import { useEffect, useMemo, useState } from 'react'
import { Building2, CircleCheckBig, Users, ArrowUpRight } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis, Cell } from 'recharts'
import { propertyService } from '../services/propertyService'
import { leadService } from '../services/leadService'
import type { Lead, Property } from '../types/api'
import useAuth from '../hooks/useAuth'

const formatCrores = (value: number) => value >= 10000000 ? `₹${(value / 10000000).toFixed(2)} Cr` : `₹${(value / 100000).toFixed(2)} L`

export default function Dashboard() {
  const { user } = useAuth()
  const [properties, setProperties] = useState<Property[]>([])
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  useEffect(() => {
    const leadRequest = user?.role === 'super_admin'
      ? leadService.list()
      : Promise.resolve([])
    Promise.all([propertyService.list(), leadRequest])
      .then(([p, l]) => { setProperties(p); setLeads(l) })
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false))
  }, [user?.role])
  const locations = useMemo(() => Object.entries(properties.reduce<Record<string, number>>((acc, p) => { acc[p.location] = (acc[p.location] || 0) + 1; return acc }, {})).map(([name, value]) => ({ name, value })).sort((a,b) => b.value-a.value).slice(0,6), [properties])
  const budgets = useMemo(() => {
    const bands = [{ name: '< 1 Cr', min: 0, max: 10000000 }, { name: '1–2 Cr', min: 10000000, max: 20000000 }, { name: '2–5 Cr', min: 20000000, max: 50000000 }, { name: '5 Cr+', min: 50000000, max: Infinity }]
    return bands.map(b => ({ name: b.name, value: properties.filter(p => p.price >= b.min && p.price < b.max).length }))
  }, [properties])
  if (loading) return <PageLoading />
  return (
    <div className="space-y-6">
      <div><p className="text-sm font-medium text-teal-700">Portfolio overview</p><h1 className="mt-1 text-2xl font-semibold text-[#10233f]">Good morning</h1><p className="mt-1 text-sm text-slate-500">Live inventory and buyer activity.</p></div>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      <div className="grid gap-4 sm:grid-cols-3">
        <Metric title="Total properties" value={properties.length} icon={Building2} />
        <Metric title="Active listings" value={properties.filter(p => p.status === 'active').length} icon={CircleCheckBig} />
        {user?.role === 'super_admin' && <Metric title="Registered leads" value={leads.length} icon={Users} />}
      </div>
      <div className="grid gap-5 xl:grid-cols-2">
        <ChartCard title="Property distribution" subtitle="Listings by location">
          {locations.length ? <ResponsiveContainer width="100%" height={260}><BarChart data={locations} layout="vertical" margin={{ left: 20 }}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis type="number" hide /><YAxis type="category" dataKey="name" width={90} tick={{ fontSize: 12 }} /><Tooltip /><Bar dataKey="value" fill="#0f766e" radius={[0,4,4,0]} /></BarChart></ResponsiveContainer> : <Empty>Location data is not available.</Empty>}
        </ChartCard>
        <ChartCard title="Budget distribution" subtitle="Inventory across price bands">
          {properties.length ? <ResponsiveContainer width="100%" height={260}><PieChart><Pie data={budgets} dataKey="value" nameKey="name" innerRadius={60} outerRadius={95} paddingAngle={3}>{budgets.map((_,i)=><Cell key={i} fill={['#0f766e','#14b8a6','#94a3b8','#cbd5e1'][i]} />)}</Pie><Tooltip /></PieChart></ResponsiveContainer> : <Empty>No inventory to chart.</Empty>}
        </ChartCard>
      </div>
      <ChartCard title="Recent property listings" subtitle="Latest active inventory">
        {properties.length ? <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="border-b text-xs uppercase tracking-wide text-slate-400"><tr><th className="pb-3">Property</th><th className="pb-3">Location</th><th className="pb-3">Configuration</th><th className="pb-3">Price</th></tr></thead><tbody>{properties.slice(0,6).map(p=><tr key={p.id} className="border-b last:border-0"><td className="py-4 font-medium text-slate-800">{p.title}</td><td className="py-4 text-slate-500">{p.location}</td><td className="py-4 text-slate-500">{p.bhk} BHK · {p.carpet_area} sq ft</td><td className="py-4 font-semibold">{formatCrores(p.price)}</td></tr>)}</tbody></table></div> : <Empty>No properties have been listed.</Empty>}
      </ChartCard>
      {user?.role === 'super_admin' && <ChartCard title="Recent recommendation activity" subtitle="Registered buyer requirements; detailed recommendation history is not exposed by the API">
        {leads.length ? <div className="space-y-3">{leads.slice(0,5).map(l=><div key={l.id} className="flex items-center rounded-lg border p-3"><div className="grid h-9 w-9 place-items-center rounded-full bg-teal-50 text-teal-700"><Users size={17}/></div><div className="ml-3"><p className="text-sm font-medium">{l.name}</p><p className="text-xs text-slate-500">{l.location || 'Location flexible'} · {l.bhk} BHK</p></div><ArrowUpRight className="ml-auto text-slate-400" size={18}/></div>)}</div> : <Empty>No registered buyer requirements.</Empty>}
      </ChartCard>}
    </div>
  )
}

function Metric({ title, value, icon: Icon }: { title:string; value:number; icon: typeof Building2 }) {
  return <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><div className="flex items-center justify-between"><p className="text-sm text-slate-500">{title}</p><div className="grid h-9 w-9 place-items-center rounded-lg bg-teal-50 text-teal-700"><Icon size={18}/></div></div><p className="mt-4 text-3xl font-semibold text-[#10233f]">{value}</p></div>
}
function ChartCard({ title, subtitle, children }: { title:string; subtitle:string; children: React.ReactNode }) {
  return <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><h2 className="font-semibold text-[#10233f]">{title}</h2><p className="mb-4 mt-1 text-xs text-slate-500">{subtitle}</p>{children}</section>
}
function Empty({ children }: { children: React.ReactNode }) { return <div className="grid h-40 place-items-center rounded-lg bg-slate-50 text-sm text-slate-500">{children}</div> }
function PageLoading() { return <div className="grid h-64 place-items-center text-sm text-slate-500">Loading intelligence data…</div> }
