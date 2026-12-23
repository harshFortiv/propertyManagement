import { CheckCheck, Clock3, RotateCcw } from 'lucide-react'
import type { InboxMessage } from '../../types/inbox'

export default function MessageBubble({
  message,
  onRetry,
}: {
  message: InboxMessage
  onRetry: (message: InboxMessage) => void
}) {
  const incoming = message.sender_type === 'customer'
  return (
    <div className={`flex ${incoming ? 'justify-start' : 'justify-end'}`}>
      <div className={`max-w-[78%] rounded-2xl px-4 py-3 text-sm ${incoming ? 'bg-slate-100 text-slate-800' : 'bg-teal-600 text-white'}`}>
        {message.attachment_url && (
          <a className="mb-2 block underline" href={message.attachment_url} target="_blank" rel="noreferrer">
            Attachment
          </a>
        )}
        {message.content && <p className="whitespace-pre-wrap">{message.content}</p>}
        <div className={`mt-2 flex items-center gap-1 text-[10px] ${incoming ? 'text-slate-400' : 'text-teal-100'}`}>
          <span>{new Date(message.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
          {!incoming && message.delivery_status === 'pending' && <Clock3 size={11} />}
          {!incoming && message.delivery_status !== 'pending' && message.delivery_status !== 'failed' && <CheckCheck size={12} />}
          {!incoming && message.delivery_status === 'failed' && (
            <button className="ml-1 flex items-center gap-1 text-red-100" onClick={() => onRetry(message)}>
              <RotateCcw size={11} /> Retry
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
