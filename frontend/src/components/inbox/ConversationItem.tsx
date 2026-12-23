import { Star } from 'lucide-react'
import type { InboxConversation } from '../../types/inbox'
import ChannelBadge from './ChannelBadge'

export default function ConversationItem({
  conversation,
  selected,
  onClick,
}: {
  conversation: InboxConversation
  selected: boolean
  onClick: () => void
}) {
  const initials = conversation.customer.name
    .split(' ')
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()
  const latest = conversation.latest_message
  return (
    <button
      onClick={onClick}
      className={`w-full border-b border-slate-100 p-4 text-left transition hover:bg-slate-50 ${selected ? 'bg-teal-50/70' : 'bg-white'} ${!conversation.is_read ? 'border-l-4 border-l-teal-600' : ''}`}
    >
      <div className="flex gap-3">
        <div className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-[#10233f] text-sm font-semibold text-white">{initials}</div>
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <p className="truncate text-sm font-semibold text-[#10233f]">{conversation.customer.name}</p>
            {conversation.is_starred && <Star size={13} className="fill-amber-400 text-amber-400" />}
          </div>
          <div className="mt-1 flex items-center gap-2">
            <ChannelBadge channel={conversation.source_channel} />
            <span className="text-[10px] capitalize text-slate-400">{conversation.status}</span>
          </div>
          <p className="mt-2 truncate text-xs text-slate-500">{latest?.content || 'No messages yet'}</p>
          <div className="mt-2 flex items-center justify-between text-[10px] text-slate-400">
            <span>{conversation.assigned_user_name || 'Unassigned'}</span>
            <span>{conversation.last_message_at ? new Date(conversation.last_message_at).toLocaleString() : ''}</span>
          </div>
        </div>
      </div>
    </button>
  )
}
