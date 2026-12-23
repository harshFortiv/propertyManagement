import { useEffect, useState } from 'react'
import useAuth from '../../hooks/useAuth'
import useConversation from '../../hooks/useConversation'
import { api } from '../../services/api'
import { inboxService } from '../../services/inboxService'
import type { InboxMessage } from '../../types/inbox'
import ConversationHeader from './ConversationHeader'
import CustomerDetails from './CustomerDetails'
import MessageBubble from './MessageBubble'
import MessageComposer from './MessageComposer'

type AssignableUser = { id: number; full_name: string }

export default function ConversationView({ conversationId }: { conversationId: number | null }) {
  const { user } = useAuth()
  const { conversation, messages, loading, error, refresh, setConversation, setMessages } = useConversation(conversationId)
  const [users, setUsers] = useState<AssignableUser[]>([])
  const [sendError, setSendError] = useState('')

  useEffect(() => {
    if (user?.role === 'super_admin') {
      api.get<AssignableUser[]>('/users').then((response) => setUsers(response.data)).catch(() => {})
    }
  }, [user])

  const send = async (content: string, attachmentUrl?: string, retryMessageId?: number) => {
    if (!conversationId) return
    setSendError('')
    try {
      const message = await inboxService.send(conversationId, {
        content,
        attachment_url: attachmentUrl,
        retry_message_id: retryMessageId,
      })
      setMessages((existing) => [...existing.filter((item) => item.id !== message.id), message])
      await refresh()
    } catch (err) {
      setSendError((err as Error).message)
      await refresh()
    }
  }

  const retry = (message: InboxMessage) => {
    send(message.content, message.attachment_url ?? undefined, message.id)
  }

  const updateStatus = async (status: string) => {
    if (!conversationId) return
    setConversation(await inboxService.updateStatus(conversationId, status))
  }
  const toggleStar = async () => {
    if (!conversation || !conversationId) return
    setConversation(await inboxService.star(conversationId, !conversation.is_starred))
  }
  const toggleArchive = async () => {
    if (!conversation || !conversationId) return
    setConversation(await inboxService.archive(conversationId, !conversation.is_archived))
  }
  const assign = async (assigned_user_id: number) => {
    if (!conversationId) return
    setConversation(await inboxService.assign(conversationId, assigned_user_id))
  }

  if (!conversationId) {
    return <div className="grid h-full place-items-center text-sm text-slate-400">Select a conversation to view its history.</div>
  }
  if (loading && !conversation) {
    return <div className="grid h-full place-items-center text-sm text-slate-400">Loading conversation…</div>
  }
  if (!conversation) {
    return <div className="grid h-full place-items-center text-sm text-red-600">{error || 'Conversation unavailable.'}</div>
  }

  return (
    <div className="flex h-full min-w-0">
      <div className="flex min-w-0 flex-1 flex-col">
        <ConversationHeader
          conversation={conversation}
          onStatus={updateStatus}
          onStar={toggleStar}
          onArchive={toggleArchive}
          users={user?.role === 'super_admin' ? users : []}
          onAssign={assign}
        />
        {sendError && <div className="border-b border-red-100 bg-red-50 px-4 py-2 text-xs text-red-700">{sendError}</div>}
        <div className="flex-1 space-y-3 overflow-y-auto bg-[#f8fafc] p-5">
          {messages.map((message) => <MessageBubble key={message.id} message={message} onRetry={retry} />)}
          {!messages.length && <p className="text-center text-sm text-slate-400">No messages yet.</p>}
        </div>
        <MessageComposer disabled={false} onSend={send} />
      </div>
      <CustomerDetails conversation={conversation} />
    </div>
  )
}
