import { useState } from 'react'
import { Eye, EyeOff } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import useAuth from '../hooks/useAuth'

export default function Login() {
  const [identifier,setIdentifier]=useState('')
  const [password,setPassword]=useState('')
  const [show,setShow]=useState(false)
  const [error,setError]=useState('')
  const { login }=useAuth()
  const navigate=useNavigate()
  const submit=async(e:React.FormEvent)=>{e.preventDefault();setError('');try{await login(identifier,password);navigate('/dashboard')}catch(e){setError((e as Error).message)}}
  return <div className="grid min-h-screen place-items-center bg-slate-50 p-4"><form onSubmit={submit} className="w-full max-w-md rounded-xl border bg-white p-6 shadow"><h1 className="text-xl font-semibold">Sign in</h1><p className="mt-1 text-sm text-slate-500">Fortiv AI Property Platform</p><div className="mt-5 space-y-3"><label className="block text-sm">Email or phone<input required className="input mt-1 w-full" value={identifier} onChange={e=>setIdentifier(e.target.value)} /></label><label className="block text-sm">Password<div className="mt-1 flex"><input required type={show?'text':'password'} className="input w-full rounded-r-none" value={password} onChange={e=>setPassword(e.target.value)} /><button type="button" className="rounded-r-lg border border-l-0 px-3" onClick={()=>setShow(!show)}>{show?<EyeOff size={18}/>:<Eye size={18}/>}</button></div></label>{error&&<p className="rounded bg-red-50 p-2 text-sm text-red-700">{error}</p>}<button className="btn-primary w-full justify-center">Login</button><p className="text-center text-sm">New user? <Link className="text-teal-700" to="/register">Register</Link></p></div></form></div>
}
