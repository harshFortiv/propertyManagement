import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, CalendarDays, MapPin } from 'lucide-react'
import { propertyService } from '../services/propertyService'
import type { Property } from '../types/api'
import { mediaService } from '../services/mediaService'
import type { PropertyMedia } from '../types/api'
import PropertyGallery from '../components/properties/PropertyGallery'

export default function PropertyDetails() {
 const {id}=useParams(); const [property,setProperty]=useState<Property|null>(null); const [error,setError]=useState(''); const [loading,setLoading]=useState(true)
 const [media,setMedia]=useState<PropertyMedia[]>([])
 useEffect(()=>{propertyService.list().then(p=>{const found=p.find(x=>String(x.id)===id)||null;setProperty(found); if(found){mediaService.list(found.id).then(setMedia).catch(()=>{})}}).catch((e:Error)=>setError(e.message)).finally(()=>setLoading(false))},[id])
 if(loading)return <div className="p-10 text-center text-sm text-slate-500">Loading property…</div>
 if(error)return <div className="rounded-lg bg-red-50 p-4 text-sm text-red-700">{error}</div>
 if(!property)return <div className="rounded-xl border bg-white p-12 text-center">Property not found. <Link className="text-teal-700" to="/properties">Return to inventory</Link></div>
 const amenities=Array.isArray(property.amenities)?property.amenities:String(property.amenities).split('|').filter(Boolean)
 return <div className="space-y-5"><Link to="/properties" className="flex items-center gap-2 text-sm text-slate-500"><ArrowLeft size={16}/>Back to inventory</Link>
  <div className="grid gap-5 lg:grid-cols-[1fr_330px]"><section className="rounded-xl border border-slate-200 bg-white p-6"><PropertyGallery media={media}/><h1 className="mt-6 text-2xl font-semibold text-[#10233f]">{property.title}</h1><p className="mt-2 flex items-center gap-2 text-slate-500"><MapPin size={16}/>{property.location}</p><p className="mt-5 max-w-3xl text-sm leading-6 text-slate-600">{property.description||'No description has been provided.'}</p></section>
  <aside className="h-fit rounded-xl border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">Indicative price</p><p className="mt-1 text-2xl font-semibold text-[#10233f]">₹{property.price.toLocaleString('en-IN')}</p><dl className="mt-5 space-y-4 border-t pt-5 text-sm"><div className="flex justify-between"><dt className="text-slate-500">Configuration</dt><dd className="font-medium">{property.bhk} BHK</dd></div><div className="flex justify-between"><dt className="text-slate-500">Carpet area</dt><dd className="font-medium">{property.carpet_area} sq ft</dd></div><div className="flex justify-between"><dt className="text-slate-500">Type</dt><dd className="font-medium">{property.property_type}</dd></div></dl><div className="mt-5 flex items-center gap-2 rounded-lg bg-slate-50 p-3 text-sm"><CalendarDays size={17}/><div><p className="text-xs text-slate-500">Possession</p><p className="font-medium">{property.possession_date}</p></div></div><Link to="/recommendations" className="btn-primary mt-5 w-full justify-center">Check compatibility</Link></aside></div>
  <section className="rounded-xl border border-slate-200 bg-white p-6"><h2 className="font-semibold">Amenities</h2><div className="mt-4 flex flex-wrap gap-2">{amenities.length?amenities.map(a=><span key={a} className="rounded-full bg-teal-50 px-3 py-1.5 text-sm text-teal-700">{a}</span>):<p className="text-sm text-slate-500">No amenities listed.</p>}</div></section>
 </div>
}
