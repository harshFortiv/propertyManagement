import { api } from './api'
import type {
  InboxConversation,
  InboxMessage,
  UnreadCounts,
} from '../types/inbox'

export type ConversationQuery = {
  channel?: string
  unread?: boolean
  starred?: boolean
  archived?: boolean
  status?: string
  assigned_user_id?: number
  search?: string
  limit?: number
  offset?: number
}

export const inboxService = {
  conversations: (params: ConversationQuery = {}) =>
    api
      .get<InboxConversation[]>('/inbox/conversations', { params })
      .then((response) => response.data),
  conversation: (id: number) =>
    api
      .get<InboxConversation>(`/inbox/conversations/${id}`)
      .then((response) => response.data),
  messages: (id: number) =>
    api
      .get<InboxMessage[]>(`/inbox/conversations/${id}/messages`)
      .then((response) => response.data),
  send: (
    id: number,
    payload: {
      content: string
      message_type?: 'text' | 'image' | 'video' | 'file'
      attachment_url?: string
      retry_message_id?: number
    },
  ) =>
    api
      .post<InboxMessage>(`/inbox/conversations/${id}/messages`, payload)
      .then((response) => response.data),
  markRead: (id: number) =>
    api
      .patch<InboxConversation>(`/inbox/conversations/${id}/read`)
      .then((response) => response.data),
  updateStatus: (id: number, status: string) =>
    api
      .patch<InboxConversation>(`/inbox/conversations/${id}/status`, {
        status,
      })
      .then((response) => response.data),
  assign: (id: number, assigned_user_id: number) =>
    api
      .patch<InboxConversation>(`/inbox/conversations/${id}/assign`, {
        assigned_user_id,
      })
      .then((response) => response.data),
  star: (id: number, value: boolean) =>
    api
      .patch<InboxConversation>(`/inbox/conversations/${id}/star`, {
        value,
      })
      .then((response) => response.data),
  archive: (id: number, value: boolean) =>
    api
      .patch<InboxConversation>(`/inbox/conversations/${id}/archive`, {
        value,
      })
      .then((response) => response.data),
  unreadCounts: () =>
    api
      .get<UnreadCounts>('/inbox/unread-counts')
      .then((response) => response.data),
}
