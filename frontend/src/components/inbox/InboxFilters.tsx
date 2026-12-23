import { Search } from 'lucide-react'

type Props = {
  search: string
  status: string
  assigned: string
  users: Array<{ id: number; full_name: string }>
  onSearch: (value: string) => void
  onStatus: (value: string) => void
  onAssigned: (value: string) => void
}

export default function InboxFilters({ search, status, assigned, users, onSearch, onStatus, onAssigned }: Props) {
  return (
    <div className="grid gap-2 border-b border-slate-200 p-3 sm:grid-cols-3">
      <label className="relative sm:col-span-1">
        <Search size={15} className="absolute left-3 top-3 text-slate-400" />
        <input className="input-field pl-8" placeholder="Search conversations" value={search} onChange={(event) => onSearch(event.target.value)} />
      </label>
      <select className="input-field" value={status} onChange={(event) => onStatus(event.target.value)}>
        <option value="">Any status</option>
        <option value="open">Open</option>
        <option value="pending">Pending</option>
        <option value="resolved">Resolved</option>
      </select>
      <select className="input-field" value={assigned} onChange={(event) => onAssigned(event.target.value)}>
        <option value="">Any assignee</option>
        {users.map((user) => <option key={user.id} value={user.id}>{user.full_name}</option>)}
      </select>
    </div>
  )
}
