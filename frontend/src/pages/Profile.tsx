import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api } from '../services/api'
import useAuth from '../hooks/useAuth'

export default function Profile(){
 const {user,logout,refreshUser}=useAuth()
 const [form,setForm]=useState({full_name:'',email:'',phone_number:''})
 const [saving,setSaving]=useState(false)
 const [error,setError]=useState('')
 const [notice,setNotice]=useState('')

 useEffect(()=>{
  if(user) setForm({full_name:user.full_name,email:user.email,phone_number:user.phone_number})
 },[user])

 const submit=async(e:FormEvent)=>{
  e.preventDefault()
  setSaving(true);setError('');setNotice('')
  try{
   await api.patch('/auth/me',form)
   await refreshUser()
   setNotice('Profile updated successfully')
  }catch(e){setError((e as Error).message)}
  finally{setSaving(false)}
 }

 return <div className="max-w-xl rounded-xl border bg-white p-6">
  <h1 className="text-xl font-semibold">Profile</h1>
  <form onSubmit={submit} className="mt-5 space-y-4">
   <label className="block text-sm text-slate-600">Name
    <input required minLength={2} className="input mt-1 w-full" value={form.full_name} onChange={e=>setForm({...form,full_name:e.target.value})}/>
   </label>
   <label className="block text-sm text-slate-600">Email
    <input required type="email" className="input mt-1 w-full" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/>
   </label>
   <label className="block text-sm text-slate-600">Phone number
    <input required className="input mt-1 w-full" value={form.phone_number} onChange={e=>setForm({...form,phone_number:e.target.value})}/>
   </label>
   {error&&<p className="rounded bg-red-50 p-3 text-sm text-red-700">{error}</p>}
   {notice&&<p className="rounded bg-teal-50 p-3 text-sm text-teal-700">{notice}</p>}
   <button disabled={saving} className="btn-primary">{saving?'Saving…':'Save profile'}</button>
  </form>
  <button onClick={logout} className="btn-secondary mt-5">Logout</button>
 </div>
}
