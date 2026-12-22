import useAuth from '../hooks/useAuth'

export default function Profile(){
 const {user,logout}=useAuth()
 return <div className="max-w-xl rounded-xl border bg-white p-6"><h1 className="text-xl font-semibold">Profile</h1><dl className="mt-5 space-y-3 text-sm"><dt className="text-slate-500">Name</dt><dd>{user?.full_name}</dd><dt className="text-slate-500">Email</dt><dd>{user?.email}</dd><dt className="text-slate-500">Role</dt><dd>{user?.role}</dd></dl><button onClick={logout} className="btn-secondary mt-5">Logout</button></div>
}
