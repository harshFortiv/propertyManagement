import { useCallback, useEffect, useState } from 'react'
import { inboxService, type ConversationQuery } from '../services/inboxService'
import type { InboxConversation, UnreadCounts } from '../types/inbox'

export default function useInbox(query: ConversationQuery) {
  const [conversations, setConversations] = useState<InboxConversation[]>([])
  const [counts, setCounts] = useState<UnreadCounts | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const [rows, unread] = await Promise.all([
        inboxService.conversations(query),
        inboxService.unreadCounts(),
      ])
      setConversations(rows)
      setCounts(unread)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }, [JSON.stringify(query)])

  useEffect(() => {
    refresh()
  }, [refresh])

  useEffect(() => {
    const token = localStorage.getItem('fortiv_access_token')
    if (!token) return
    let events: EventSource
    let reconnectTimer: number | undefined
    const connect = () => {
      events = new EventSource(`/api/inbox/events?token=${encodeURIComponent(token)}`)
      events.onmessage = () => refresh()
      events.onerror = () => {
        events.close()
        reconnectTimer = window.setTimeout(connect, 5000)
      }
    }
    connect()
    return () => {
      events?.close()
      if (reconnectTimer) window.clearTimeout(reconnectTimer)
    }
  }, [refresh])

  return { conversations, counts, loading, error, refresh, setConversations }
}
