import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { authService } from '../services/authService'

export default function Register() {
  const [form,setForm]=useState({full_name:'',email:'',phone_number:'',password:'',confirm:''})
  const [error,setError]=useState('')
  const navigate=useNavigate()
  const submit=async(e:React.FormEvent)=>{e.preventDefault();setError('');if(form.password!==form.confirm){setError('Passwords do not match');return}try{await authService.register({full_name:form.full_name,email:form.email,phone_number:form.phone_number,password:form.password});navigate('/login')}catch(e){setError((e as Error).message)}}
  return <div className="grid min-h-screen place-items-center bg-slate-50 p-4"><form onSubmit={submit} className="w-full max-w-md rounded-xl border bg-white p-6 shadow"><h1 className="text-xl font-semibold">Create account</h1><div className="mt-5 space-y-3">{(['full_name','email','phone_number','password','confirm'] as const).map(key=><label key={key} className="block text-sm">{key==='full_name'?'Full name':key==='phone_number'?'Phone number':key==='confirm'?'Confirm password':key[0].toUpperCase()+key.slice(1)}<input required type={key.includes('password')||key==='confirm'?'password':key==='email'?'email':'text'} className="input mt-1 w-full" value={form[key]} onChange={e=>setForm({...form,[key]:e.target.value})}/></label>)}{error&&<p className="rounded bg-red-50 p-2 text-sm text-red-700">{error}</p>}<button className="btn-primary w-full justify-center">Register</button><p className="text-center text-sm">Already registered? <Link className="text-teal-700" to="/login">Sign in</Link></p></div></form></div>
}
