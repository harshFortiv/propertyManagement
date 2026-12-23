import { Archive, Star } from 'lucide-react'
import type { InboxConversation } from '../../types/inbox'
import ChannelBadge from './ChannelBadge'

export default function ConversationHeader({
  conversation,
  onStatus,
  onStar,
  onArchive,
  users,
  onAssign,
}: {
  conversation: InboxConversation
  onStatus: (status: string) => void
  onStar: () => void
  onArchive: () => void
  users: Array<{ id: number; full_name: string }>
  onAssign: (id: number) => void
}) {
  return (
    <header className="flex flex-wrap items-center gap-3 border-b border-slate-200 bg-white p-4">
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <h2 className="truncate text-lg font-semibold text-[#10233f]">{conversation.customer.name}</h2>
          <ChannelBadge channel={conversation.source_channel} />
        </div>
        <p className="text-xs text-slate-400">{conversation.assigned_user_name || 'Unassigned'} · {conversation.external_conversation_id || 'Local conversation'}</p>
      </div>
      <select className="input-field w-auto" value={conversation.status} onChange={(event) => onStatus(event.target.value)}>
        <option value="open">Open</option>
        <option value="pending">Pending</option>
        <option value="resolved">Resolved</option>
        <option value="archived">Archived</option>
      </select>
      {users.length > 0 && (
        <select
          className="input-field w-auto"
          value={conversation.assigned_user_id ?? ''}
          onChange={(event) => event.target.value && onAssign(Number(event.target.value))}
        >
          <option value="">Unassigned</option>
          {users.map((user) => <option key={user.id} value={user.id}>{user.full_name}</option>)}
        </select>
      )}
      <button aria-label="Star conversation" onClick={onStar} className={conversation.is_starred ? 'text-amber-500' : 'text-slate-400'}><Star size={18} fill={conversation.is_starred ? 'currentColor' : 'none'} /></button>
      <button aria-label="Archive conversation" onClick={onArchive} className="text-slate-400"><Archive size={18} /></button>
    </header>
  )
}
