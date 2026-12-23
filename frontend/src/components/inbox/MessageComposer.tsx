import { useState } from 'react'
import type { FormEvent } from 'react'
import { Paperclip, Send } from 'lucide-react'

export default function MessageComposer({
  disabled,
  onSend,
}: {
  disabled: boolean
  onSend: (content: string, attachmentUrl?: string) => Promise<void>
}) {
  const [content, setContent] = useState('')
  const [attachment, setAttachment] = useState('')
  const [sending, setSending] = useState(false)
  const submit = async (event: FormEvent) => {
    event.preventDefault()
    if (!content.trim() && !attachment.trim()) return
    setSending(true)
    try {
      await onSend(content.trim(), attachment.trim() || undefined)
      setContent('')
      setAttachment('')
    } finally {
      setSending(false)
    }
  }
  return (
    <form onSubmit={submit} className="border-t border-slate-200 bg-white p-4">
      {attachment && <div className="mb-2 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-500">Attachment: {attachment}</div>}
      <div className="flex items-end gap-2">
        <textarea
          className="input-field min-h-12 resize-none"
          placeholder={disabled ? 'Integration is not configured' : 'Write a reply…'}
          disabled={disabled || sending}
          value={content}
          onChange={(event) => setContent(event.target.value)}
        />
        <button
          type="button"
          aria-label="Add attachment URL"
          className="grid h-11 w-11 shrink-0 place-items-center rounded-lg border border-slate-200 text-slate-500"
          onClick={() => {
            const url = window.prompt('Attachment URL')
            if (url) setAttachment(url)
          }}
        >
          <Paperclip size={17} />
        </button>
        <button className="btn-primary h-11" disabled={disabled || sending || (!content.trim() && !attachment.trim())}>
          <Send size={16} /> {sending ? 'Sending…' : 'Send'}
        </button>
      </div>
    </form>
  )
}
