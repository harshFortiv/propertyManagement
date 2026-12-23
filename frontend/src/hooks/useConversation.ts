import { useCallback, useEffect, useState } from 'react'
import { inboxService } from '../services/inboxService'
import type { InboxConversation, InboxMessage } from '../types/inbox'

export default function useConversation(conversationId: number | null) {
  const [conversation, setConversation] = useState<InboxConversation | null>(null)
  const [messages, setMessages] = useState<InboxMessage[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    if (!conversationId) {
      setConversation(null)
      setMessages([])
      return
    }
    setLoading(true)
    setError('')
    try {
      const detail = await inboxService.conversation(conversationId)
      setConversation(detail)
      setMessages(detail.messages ?? [])
      const readConversation = await inboxService.markRead(conversationId)
      setConversation(readConversation)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }, [conversationId])

  useEffect(() => {
    refresh()
  }, [refresh])

  return {
    conversation,
    messages,
    loading,
    error,
    refresh,
    setConversation,
    setMessages,
  }
}
