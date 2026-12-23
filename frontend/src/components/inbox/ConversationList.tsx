import type { InboxConversation } from '../../types/inbox'
import ConversationItem from './ConversationItem'

export default function ConversationList({
  conversations,
  selectedId,
  loading,
  onSelect,
}: {
  conversations: InboxConversation[]
  selectedId: number | null
  loading: boolean
  onSelect: (conversation: InboxConversation) => void
}) {
  return (
    <div className="h-full overflow-y-auto">
      {loading ? (
        <div className="p-8 text-center text-sm text-slate-400">Loading conversations…</div>
      ) : conversations.length ? (
        conversations.map((conversation) => (
          <ConversationItem
            key={conversation.id}
            conversation={conversation}
            selected={selectedId === conversation.id}
            onClick={() => onSelect(conversation)}
          />
        ))
      ) : (
        <div className="p-10 text-center text-sm text-slate-400">No conversations match this view.</div>
      )}
    </div>
  )
}
