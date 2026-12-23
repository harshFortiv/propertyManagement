import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { Sparkles } from 'lucide-react'
import { recommendationService } from '../services/recommendationService'
import type { Recommendation } from '../types/api'
import { mediaService } from '../services/mediaService'
import useAuth from '../hooks/useAuth'

const initial = { name:'', email:'', phone:'', location:'', budget_min:'', budget_max:'', bhk:'', min_area:'', property_type:'', possession:'', amenities:'' }

export default function Recommendations() {
  const {user}=useAuth()
  const [form,setForm]=useState(initial); const [results,setResults]=useState<Recommendation[]>([]); const [loading,setLoading]=useState(false); const [error,setError]=useState(''); const [submitted,setSubmitted]=useState(false); const [sort,setSort]=useState('score')
  const [dream,setDream]=useState(''); const [extractLoading,setExtractLoading]=useState(false); const [extracted,setExtracted]=useState<Record<string,string|number>>({})
  const [thumbs,setThumbs]=useState<Record<number,string>>({})
  useEffect(()=>{
    if(user) setForm(current=>({...current,name:user.full_name,email:user.email,phone:user.phone_number}))
  },[user])
  useEffect(()=>{results.forEach(r=>mediaService.list(r.property.id).then(media=>{const primary=media.find(m=>m.is_primary&&m.media_type==='image')||media.find(m=>m.media_type==='image');if(primary)setThumbs(current=>({...current,[r.property.id]:primary.file_url}))}).catch(()=>{}))},[results])
  const extract=async()=>{
    if(!dream.trim()) return
    setExtractLoading(true);setError('')
    try {
      const response=await recommendationService.extract(dream)
      const prefs=response.extracted_preferences || {}
      setExtracted(prefs)
      setForm(current=>({...current,
        location:String(prefs.location||prefs.locality||current.location),
        budget_min:prefs.budget_min?String(prefs.budget_min):current.budget_min,
        budget_max:prefs.budget_max?String(prefs.budget_max):current.budget_max,
        bhk:prefs.bhk?String(prefs.bhk):current.bhk,
        min_area:prefs.min_area?String(prefs.min_area):current.min_area,
        property_type:prefs.property_type?String(prefs.property_type):current.property_type,
        possession:prefs.possession?String(prefs.possession):current.possession,
        amenities:Array.isArray(prefs.amenities)?prefs.amenities.join(', '):current.amenities}))
    } catch(e){setError((e as Error).message)} finally {setExtractLoading(false)}
  }
  const submit=async(e:React.FormEvent)=>{
    e.preventDefault(); setError(''); setLoading(true)
    if(Number(form.budget_min)>Number(form.budget_max)){setError('Minimum budget cannot exceed maximum budget');setLoading(false);return}
    try{
      const res=await recommendationService.recommend({preferences:{budget_min:Number(form.budget_min)||0,budget_max:Number(form.budget_max)||0,location:form.location,bhk:Number(form.bhk)||0,min_area:Number(form.min_area)||0,property_type:form.property_type,possession:form.possession,amenities:form.amenities.split(',').map(x=>x.trim()).filter(Boolean)},lead:{name:form.name,email:form.email,phone:form.phone},limit:20,buyer_key:form.email||form.phone||form.name||'anonymous'})
      setResults(res.recommendations);setSubmitted(true)
    }catch(e){setError((e as Error).message)}finally{setLoading(false)}
  }
  const sorted=useMemo(()=>[...results].sort((a,b)=>sort==='price'?a.property.price-b.property.price:b.score-a.score),[results,sort])
  return <div className="grid gap-6 xl:grid-cols-[380px_1fr]">
    <section className="h-fit rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><div className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-lg bg-teal-50 text-teal-700"><Sparkles size={20}/></div><div><h1 className="font-semibold text-[#10233f]">Buyer requirements</h1><p className="text-xs text-slate-500">Create a ranked property shortlist</p></div></div>
      <div className="mt-5 rounded-lg border border-teal-100 bg-teal-50/40 p-3">
        <label className="block text-xs font-semibold text-slate-700">Describe Your Dream Property</label>
        <textarea className="input mt-2 min-h-28 w-full" value={dream} onChange={e=>setDream(e.target.value)} placeholder="I am looking for a 3 BHK apartment in Gurgaon near Cyber City..." />
        <div className="mt-2 flex flex-wrap gap-2 text-[11px] text-slate-500"><button type="button" onClick={()=>setDream('I need a 3 BHK in Gurgaon under 1.5 crore')} className="rounded bg-white px-2 py-1">Example: 3 BHK under budget</button></div>
        <button type="button" disabled={extractLoading} onClick={extract} className="btn-primary mt-3 w-full justify-center">{extractLoading?'Extracting…':'Extract Requirements'}</button>
        {Object.keys(extracted).length>0&&<div className="mt-3 text-xs text-slate-600"><b>Extracted:</b> {Object.entries(extracted).map(([k,v])=>`${k}: ${Array.isArray(v)?v.join(', '):v}`).join(' · ')}</div>}
      </div>
      <form onSubmit={submit} className="mt-5 space-y-3">
        {(['name','email','phone','location'] as const).map(k=><label key={k} className="block text-xs font-medium text-slate-600">{k==='name'?'Buyer name':k[0].toUpperCase()+k.slice(1)}<input required={k==='name'} type={k==='email'?'email':k==='phone'?'tel':'text'} className="input mt-1 w-full" value={form[k]} onChange={e=>setForm({...form,[k]:e.target.value})}/></label>)}
        <div className="grid grid-cols-2 gap-3"><label className="text-xs font-medium text-slate-600">Minimum budget<input required type="number" className="input mt-1 w-full" value={form.budget_min} onChange={e=>setForm({...form,budget_min:e.target.value})}/></label><label className="text-xs font-medium text-slate-600">Maximum budget<input required type="number" className="input mt-1 w-full" value={form.budget_max} onChange={e=>setForm({...form,budget_max:e.target.value})}/></label></div>
        <div className="grid grid-cols-2 gap-3"><label className="text-xs font-medium text-slate-600">BHK<select className="input mt-1 w-full" value={form.bhk} onChange={e=>setForm({...form,bhk:e.target.value})}><option value="">Any</option>{[1,2,3,4,5].map(n=><option key={n} value={n}>{n} BHK</option>)}</select></label><label className="text-xs font-medium text-slate-600">Minimum area (sq ft)<input type="number" className="input mt-1 w-full" value={form.min_area} onChange={e=>setForm({...form,min_area:e.target.value})}/></label></div>
        <label className="block text-xs font-medium text-slate-600">Property type<select className="input mt-1 w-full" value={form.property_type} onChange={e=>setForm({...form,property_type:e.target.value})}><option value="">Any</option><option>Apartment</option><option>Villa</option><option>Penthouse</option><option>Plot</option></select></label>
        <label className="block text-xs font-medium text-slate-600">Possession date<input type="date" className="input mt-1 w-full" value={form.possession} onChange={e=>setForm({...form,possession:e.target.value})}/></label>
        <label className="block text-xs font-medium text-slate-600">Required amenities (comma separated)<input className="input mt-1 w-full" placeholder="Gym, Pool, Parking" value={form.amenities} onChange={e=>setForm({...form,amenities:e.target.value})}/></label>
        {error&&<p className="rounded bg-red-50 p-2 text-xs text-red-700">{error}</p>}<button disabled={loading} className="btn-primary w-full justify-center">{loading?'Matching…':'Generate recommendations'}</button>
      </form>
    </section>
    <section className="space-y-4"><div className="flex items-center justify-between"><div><h2 className="text-lg font-semibold text-[#10233f]">Recommended properties</h2><p className="text-sm text-slate-500">{submitted?`${results.length} qualified matches`:'Submit requirements to view matches'}</p></div>{submitted&&<select className="input" value={sort} onChange={e=>setSort(e.target.value)}><option value="score">Sort: match score</option><option value="price">Sort: price</option></select>}</div>
      {loading?<div className="rounded-xl border bg-white p-12 text-center text-sm text-slate-500">Evaluating inventory…</div>:sorted.length?sorted.map(r=>{
        const feedback=async(status:string)=>{await recommendationService.feedback({buyer_key:form.email||form.phone||form.name||'anonymous',property_id:r.property.id,status}).catch(e=>setError((e as Error).message))}
        return <article key={r.property.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"><div className="flex items-start gap-4">{thumbs[r.property.id]?<img src={thumbs[r.property.id]} className="h-16 w-16 shrink-0 rounded-lg object-cover"/>:<div className="grid h-16 w-16 shrink-0 place-items-center rounded-lg bg-slate-100 text-xs font-semibold text-slate-500">PROP</div>}<div className="min-w-0 flex-1"><div className="flex justify-between gap-3"><div><Link to={`/properties/${r.property.id}`} className="font-semibold text-[#10233f] hover:text-teal-700">{r.property.title}</Link><p className="text-sm text-slate-500">{r.property.location}</p></div><div className="text-right"><p className="text-xl font-semibold text-teal-700">{r.score}%</p><p className="text-[10px] uppercase tracking-wide text-slate-400">match</p></div></div><div className="mt-3 grid gap-2 text-sm text-slate-600 sm:grid-cols-3"><span>{r.property.bhk} BHK · {r.property.property_type}</span><span>{r.property.carpet_area} sq ft</span><span>Possession {r.property.possession_date}</span></div><p className="mt-3 text-sm font-semibold">₹{r.property.price.toLocaleString('en-IN')}</p><div className="mt-3 flex flex-wrap gap-2">{r.reasons.map(x=><span key={x} className="rounded-full bg-teal-50 px-2.5 py-1 text-xs text-teal-700">{x}</span>)}</div>
        {r.ranking_breakdown&&<div className="mt-3 grid grid-cols-2 gap-1 text-xs text-slate-500 md:grid-cols-3">{Object.entries(r.ranking_breakdown).map(([k,v])=> <span key={k}>{k}: {v}</span>)}</div>}
        <div className="mt-4 flex flex-wrap gap-2"><button type="button" onClick={()=>feedback('Interested')} className="rounded border px-3 py-1 text-xs">Interested</button><button type="button" onClick={()=>feedback('Not Interested')} className="rounded border px-3 py-1 text-xs">Not Interested</button><button type="button" onClick={()=>feedback('Shortlisted')} className="rounded border px-3 py-1 text-xs">Shortlist</button></div>
        </div></div></article>
      }):submitted?<div className="rounded-xl border bg-white p-12 text-center text-sm text-slate-500">No properties match the submitted requirements.</div>:<div className="rounded-xl border border-dashed bg-white p-12 text-center text-sm text-slate-500">Recommendations will appear here.</div>}
    </section>
  </div>
}
