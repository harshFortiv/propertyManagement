import { useEffect, useState } from 'react'
import { api } from '../services/api'

type UserRow={id:number;full_name:string;email:string;phone_number:string;role:string;is_active:boolean;created_at:string;last_login:string|null;property_count:number}

export default function UserManagement(){
 const [users,setUsers]=useState<UserRow[]>([])
 useEffect(()=>{api.get('/users').then(r=>setUsers(r.data)).catch(()=>{})},[])
 const status=async(u:UserRow)=>{await api.patch(`/users/${u.id}/status`,{is_active:!u.is_active});setUsers(users.map(x=>x.id===u.id?{...x,is_active:!x.is_active}:x))}
 return <div><h1 className="text-2xl font-semibold">User management</h1><div className="mt-5 overflow-x-auto rounded-xl border bg-white"><table className="w-full text-sm"><thead><tr className="border-b text-left"><th className="p-3">User</th><th>Email</th><th>Phone</th><th>Role</th><th>Properties</th><th>Status</th></tr></thead><tbody>{users.map(u=><tr key={u.id} className="border-b"><td className="p-3">{u.full_name}</td><td>{u.email}</td><td>{u.phone_number}</td><td>{u.role}</td><td>{u.property_count}</td><td><button className="text-teal-700" onClick={()=>status(u)}>{u.is_active?'Deactivate':'Activate'}</button></td></tr>)}</tbody></table></div></div>
}
