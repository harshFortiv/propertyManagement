import { Archive, Inbox, Star, Users } from 'lucide-react'
import type { InboxChannel, UnreadCounts } from '../../types/inbox'

type Props = {
  selected: string
  counts: UnreadCounts | null
  onSelect: (value: string) => void
}

const channels: InboxChannel[] = ['instagram', 'whatsapp', 'facebook', 'website', 'manual']

export default function InboxSidebar({ selected, counts, onSelect }: Props) {
  const inboxItems = [
    { value: 'all', label: 'All', icon: Inbox },
    { value: 'unread', label: 'Unread', icon: Users },
    { value: 'starred', label: 'Starred', icon: Star },
    { value: 'archived', label: 'Archived', icon: Archive },
  ]
  return (
    <aside className="h-full border-r border-slate-200 bg-white p-4">
      <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400">All conversations</h2>
      <nav className="mt-2 space-y-1">
        {inboxItems.map(({ value, label, icon: Icon }) => (
          <button
            key={value}
            onClick={() => onSelect(value)}
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm ${selected === value ? 'bg-teal-50 text-teal-800' : 'text-slate-600 hover:bg-slate-50'}`}
          >
            <Icon size={16} />
            <span>{label}</span>
            {value === 'unread' && counts && <span className="ml-auto rounded-full bg-teal-100 px-2 text-xs">{counts.all}</span>}
          </button>
        ))}
      </nav>
      <h2 className="mt-7 text-xs font-semibold uppercase tracking-wider text-slate-400">Channel inboxes</h2>
      <nav className="mt-2 space-y-1">
        {channels.map((channel) => (
          <button
            key={channel}
            onClick={() => onSelect(channel)}
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm capitalize ${selected === channel ? 'bg-teal-50 text-teal-800' : 'text-slate-600 hover:bg-slate-50'}`}
          >
            <span className={`h-2.5 w-2.5 rounded-full ${channel === 'whatsapp' ? 'bg-green-500' : channel === 'instagram' ? 'bg-pink-500' : channel === 'facebook' ? 'bg-blue-600' : 'bg-teal-600'}`} />
            {channel}
            {counts && <span className="ml-auto rounded-full bg-slate-100 px-2 text-xs">{counts.channels[channel] ?? 0}</span>}
          </button>
        ))}
      </nav>
    </aside>
  )
}
