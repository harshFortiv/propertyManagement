import { useEffect, useState } from 'react'
import { leadService } from '../services/leadService'
import type { Lead } from '../types/api'

export default function Leads() {
 const [leads,setLeads]=useState<Lead[]>([]); const [loading,setLoading]=useState(true); const [error,setError]=useState('')
 useEffect(()=>{leadService.list().then(setLeads).catch((e:Error)=>setError(e.message)).finally(()=>setLoading(false))},[])
 return  <div className="space-y-5"><div><p className="text-sm font-medium text-teal-700">Buyer pipeline</p><h1 className="text-2xl font-semibold text-[#10233f]">Lead management</h1></div>{error&&<div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
 <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">{loading?<div className="p-10 text-center text-sm text-slate-500">Loading leads…</div>:leads.length?<div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="bg-slate-50 text-xs uppercase text-slate-500"><tr><th className="p-4">Buyer</th><th className="p-4">Contact</th><th className="p-4">Location</th><th className="p-4">Requirement</th><th className="p-4">Budget</th></tr></thead><tbody>{leads.map(l=><tr key={l.id} className="border-t"><td className="p-4"><p className="font-medium">{l.name}</p></td><td className="p-4 text-slate-500"><p>{l.email||'—'}</p><p>{l.phone||'—'}</p></td><td className="p-4 text-slate-500">{l.location||'Flexible'}</td><td className="p-4 text-slate-500">{l.bhk} BHK · {l.property_type||'Any'} · {l.min_area||0} sq ft</td><td className="p-4 font-medium">₹{l.budget_min?.toLocaleString('en-IN')}–₹{l.budget_max?.toLocaleString('en-IN')}</td></tr>)}</tbody></table></div>:<div className="p-12 text-center text-sm text-slate-500">No leads are registered.</div>}</section></div>
}
