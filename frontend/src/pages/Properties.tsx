import { useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Upload } from 'lucide-react'
import { propertyService } from '../services/propertyService'
import { mediaService } from '../services/mediaService'
import type { Property, PropertyMedia } from '../types/api'
import MediaUploader from '../components/properties/MediaUploader'
import useAuth from '../hooks/useAuth'

const blank = { title:'', location:'', price:'', bhk:'2', carpet_area:'', property_type:'Apartment', possession_date:'2026-12-31', amenities:'', description:'', status:'active' }

export default function Properties({ mine = false }: { mine?: boolean }) {
  const { user } = useAuth()
  const [properties,setProperties]=useState<Property[]>([])
  const [loading,setLoading]=useState(true)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState('')
  const [search,setSearch]=useState('')
  const [location,setLocation]=useState('')
  const [bhk,setBhk]=useState('')
  const [maxPrice,setMaxPrice]=useState('')
  const [addOpen,setAddOpen]=useState(false)
  const [form,setForm]=useState(blank)
  const [saving,setSaving]=useState(false)
  const [editProperty,setEditProperty]=useState<Property|null>(null)
  const [editForm,setEditForm]=useState(blank)
  const [editMedia,setEditMedia]=useState<PropertyMedia[]>([])
  const [inventoryMedia,setInventoryMedia]=useState<Record<number,PropertyMedia[]>>({})
  const [pendingMedia,setPendingMedia]=useState<File[]>([])
  const fileRef=useRef<HTMLInputElement>(null)

  const load=()=>{setLoading(true);propertyService.list().then(async items=>{setProperties(items);const entries=await Promise.all(items.map(async p=>[p.id,await mediaService.list(p.id).catch(()=>[])] as const));setInventoryMedia(Object.fromEntries(entries))}).catch((e:Error)=>setError(e.message)).finally(()=>setLoading(false))}
  useEffect(load,[])
  const filtered=useMemo(()=>properties.filter(p=>(!mine||p.owner_id===user?.id)&&p.title.toLowerCase().includes(search.toLowerCase())&&(location?p.location.toLowerCase().includes(location.toLowerCase()):true)&&(bhk?String(p.bhk)===bhk:true)&&(maxPrice?p.price<=Number(maxPrice):true)),[properties,search,location,bhk,maxPrice,mine,user?.id])

  const openEdit=(property:Property)=>{
    setEditProperty(property)
    setEditForm({title:property.title,location:property.location,price:String(property.price),bhk:String(property.bhk),carpet_area:String(property.carpet_area),property_type:property.property_type,possession_date:property.possession_date,amenities:Array.isArray(property.amenities)?property.amenities.join(', '):String(property.amenities).replaceAll('|',', '),description:property.description,status:property.status})
    mediaService.list(property.id).then(setEditMedia).catch(e=>setError((e as Error).message))
  }

  const submit=async(e:React.FormEvent)=>{
    e.preventDefault()
    setSaving(true);setError('')
    try{
      const created=await propertyService.create({...form,price:Number(form.price),bhk:Number(form.bhk),carpet_area:Number(form.carpet_area),amenities:form.amenities.split(',').map(x=>x.trim()).filter(Boolean)} as never)
      if(pendingMedia.length) await mediaService.upload(created.id,pendingMedia,()=>{})
      setAddOpen(false);setForm(blank);setPendingMedia([]);setNotice('Property added successfully');load()
    }catch(e){setError((e as Error).message)}finally{setSaving(false)}
  }

  const saveEdit=async(e:React.FormEvent)=>{
    e.preventDefault()
    if(!editProperty)return
    setSaving(true);setError('')
    try{
      await propertyService.update(editProperty.id,{...editForm,price:Number(editForm.price),bhk:Number(editForm.bhk),carpet_area:Number(editForm.carpet_area),amenities:editForm.amenities.split(',').map(x=>x.trim()).filter(Boolean)} as never)
      setEditProperty(null);setNotice('Property updated successfully');load()
    }catch(e){setError((e as Error).message)}finally{setSaving(false)}
  }

  const importCsv=async(e:React.ChangeEvent<HTMLInputElement>)=>{
    const file=e.target.files?.[0];if(!file)return
    try{const r=await propertyService.importCsv(file);setNotice(`${r.created} properties imported`);load()}catch(e){setError((e as Error).message)}finally{if(fileRef.current)fileRef.current.value=''}
  }

  return <div className="space-y-5">
    <div className="flex flex-wrap items-end justify-between gap-3">
      <div><p className="text-sm font-medium text-teal-700">Asset portfolio</p><h1 className="mt-1 text-2xl font-semibold text-[#10233f]">{mine?'My properties':'Property inventory'}</h1></div>
      <div className="flex gap-2"><input ref={fileRef} type="file" accept=".csv,text/csv" className="hidden" onChange={importCsv}/><button onClick={()=>fileRef.current?.click()} className="btn-secondary"><Upload size={17}/>Import CSV</button><button onClick={()=>setAddOpen(true)} className="btn-primary"><Plus size={17}/>Add property</button></div>
    </div>
    {(error||notice)&&<div className={`rounded-lg border p-3 text-sm ${error?'border-red-200 bg-red-50 text-red-700':'border-teal-200 bg-teal-50 text-teal-700'}`}>{error||notice}</div>}
    <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 md:grid-cols-4">
      <input className="input" placeholder="Search property" value={search} onChange={e=>setSearch(e.target.value)} />
      <input className="input" placeholder="Location" value={location} onChange={e=>setLocation(e.target.value)} />
      <select className="input" value={bhk} onChange={e=>setBhk(e.target.value)}><option value="">All BHK</option>{[1,2,3,4,5].map(n=><option key={n} value={n}>{n} BHK</option>)}</select>
      <input className="input" type="number" placeholder="Maximum price (INR)" value={maxPrice} onChange={e=>setMaxPrice(e.target.value)} />
    </div>
    <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
      {loading?<div className="p-10 text-center text-sm text-slate-500">Loading inventory…</div>:filtered.length?<div className="overflow-x-auto">
        <table className="w-full text-left text-sm"><thead className="bg-slate-50 text-xs uppercase text-slate-500"><tr><th className="p-4">Property</th><th className="p-4">Location</th><th className="p-4">Type</th><th className="p-4">Configuration</th><th className="p-4">Price</th><th className="p-4"></th></tr></thead><tbody>
        {filtered.map(p=>{
          const media=inventoryMedia[p.id]||[]
          const thumb=media.find(m=>m.is_primary&&m.media_type==='image')||media.find(m=>m.media_type==='image')
          const canManage=user?.role==='super_admin'||p.owner_id===user?.id
          return <tr key={p.id} className="border-t hover:bg-slate-50">
            <td className="p-4"><div className="flex items-center gap-3">{thumb?<img src={thumb.file_url} className="h-12 w-12 rounded object-cover"/>:<div className="h-12 w-12 rounded bg-slate-100"/>}<div><p className="font-medium">{p.title}</p><p className="text-xs text-slate-500">{media.filter(m=>m.media_type==='image').length} images · {media.filter(m=>m.media_type==='video').length} videos · {p.owner_id===user?.id?'Added by you':p.owner_name?`Added by ${p.owner_name}`:'Legacy property'}</p></div></div></td>
            <td className="p-4 text-slate-500">{p.location}</td><td className="p-4 text-slate-500">{p.property_type}</td><td className="p-4 text-slate-500">{p.bhk} BHK · {p.carpet_area} sq ft</td><td className="p-4 font-semibold">₹{p.price.toLocaleString('en-IN')}</td>
            <td className="p-4"><div className="flex gap-3"><Link className="text-teal-700" to={`/properties/${p.id}`}>View</Link>{canManage&&<button className="text-slate-600" onClick={()=>openEdit(p)}>Edit</button>}{canManage&&<button className="text-red-600" onClick={async()=>{await propertyService.remove(p.id);load()}}>Delete</button>}</div></td>
          </tr>
        })}
        </tbody></table>
      </div>:<div className="p-12 text-center text-sm text-slate-500">No properties match your filters.</div>}
    </section>

    {addOpen&&<div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/40 p-4"><form onSubmit={submit} className="max-h-[92vh] w-full max-w-2xl overflow-y-auto rounded-xl bg-white p-6 shadow-xl"><div className="flex items-center justify-between"><h2 className="text-lg font-semibold">Add property</h2><button type="button" onClick={()=>setAddOpen(false)}>×</button></div>
      <div className="mt-5 grid gap-4 sm:grid-cols-2">{Object.keys(blank).filter(k=>!['description','status','amenities'].includes(k)).map(k=><label key={k} className="text-xs font-medium text-slate-600">{k.replaceAll('_',' ').replace(/^\w/,c=>c.toUpperCase())}<input required className="input mt-1 w-full" type={['price','bhk','carpet_area'].includes(k)?'number':'text'} value={(form as unknown as Record<string,string>)[k]} onChange={e=>setForm({...form,[k]:e.target.value})}/></label>)}
      <label className="sm:col-span-2 text-xs font-medium text-slate-600">Amenities (comma separated)<input className="input mt-1 w-full" value={form.amenities} onChange={e=>setForm({...form,amenities:e.target.value})}/></label><label className="sm:col-span-2 text-xs font-medium text-slate-600">Description<textarea className="input mt-1 w-full" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></label></div>
      <div className="mt-5 border-t pt-5"><MediaUploader onFilesChange={setPendingMedia}/></div><div className="mt-6 flex justify-end gap-2"><button type="button" onClick={()=>setAddOpen(false)} className="btn-secondary">Cancel</button><button disabled={saving} className="btn-primary">{saving?'Saving…':'Add property'}</button></div>
    </form></div>}

    {editProperty&&<div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/40 p-4"><form onSubmit={saveEdit} className="max-h-[92vh] w-full max-w-3xl overflow-y-auto rounded-xl bg-white p-6 shadow-xl"><div className="flex items-center justify-between"><h2 className="text-lg font-semibold">Edit property · {editProperty.title}</h2><button type="button" onClick={()=>setEditProperty(null)}>×</button></div>
      <div className="mt-5 grid gap-4 sm:grid-cols-2">{Object.keys(blank).filter(k=>!['description','status','amenities'].includes(k)).map(k=><label key={k} className="text-xs font-medium text-slate-600">{k.replaceAll('_',' ').replace(/^\w/,c=>c.toUpperCase())}<input required className="input mt-1 w-full" type={['price','bhk','carpet_area'].includes(k)?'number':'text'} value={(editForm as unknown as Record<string,string>)[k]} onChange={e=>setEditForm({...editForm,[k]:e.target.value})}/></label>)}
      <label className="sm:col-span-2 text-xs font-medium text-slate-600">Amenities (comma separated)<input className="input mt-1 w-full" value={editForm.amenities} onChange={e=>setEditForm({...editForm,amenities:e.target.value})}/></label><label className="sm:col-span-2 text-xs font-medium text-slate-600">Description<textarea className="input mt-1 w-full" value={editForm.description} onChange={e=>setEditForm({...editForm,description:e.target.value})}/></label></div>
      <div className="mt-5 border-t pt-5"><MediaUploader propertyId={editProperty.id} onUploaded={()=>mediaService.list(editProperty.id).then(setEditMedia)} /></div>
      {editMedia.length>0&&<div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">{editMedia.map(m=>m.media_type==='image'?<div key={m.id} className="rounded border p-2"><img className="h-24 w-full object-cover" src={m.file_url}/><p className="truncate text-xs">{m.original_file_name}</p><div className="mt-2 flex gap-2"><button type="button" className="text-xs text-teal-700" onClick={async()=>{await mediaService.primary(editProperty.id,m.id);setEditMedia(await mediaService.list(editProperty.id))}}>Primary</button><button type="button" className="text-xs text-red-600" onClick={async()=>{await mediaService.remove(editProperty.id,m.id);setEditMedia(await mediaService.list(editProperty.id));load()}}>Delete</button></div></div>:<div key={m.id} className="rounded border p-2"><video className="h-24 w-full object-cover" src={m.file_url} controls/><p className="truncate text-xs">{m.original_file_name}</p><button type="button" className="text-xs text-red-600" onClick={async()=>{await mediaService.remove(editProperty.id,m.id);setEditMedia(await mediaService.list(editProperty.id));load()}}>Delete</button></div>)}</div>}
      <div className="mt-6 flex justify-end gap-2"><button type="button" onClick={()=>setEditProperty(null)} className="btn-secondary">Cancel</button><button disabled={saving} className="btn-primary">{saving?'Saving…':'Save changes'}</button></div>
    </form></div>}
  </div>
}
