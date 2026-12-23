export type InboxChannel =
  | 'instagram'
  | 'whatsapp'
  | 'facebook'
  | 'website'
  | 'manual'
  | 'other'

export type ConversationStatus = 'open' | 'pending' | 'resolved' | 'archived'

export interface InboxCustomer {
  id: number
  name: string
  email: string
  phone: string
  source_channel: InboxChannel
  budget_min: number
  budget_max: number
  location: string
  bhk: number
  min_area: number
  property_type: string
  amenities: string
  lead_status: string
}

export interface InboxMessage {
  id: number
  conversation_id: number
  external_message_id: string | null
  sender_type: 'customer' | 'agent' | 'system'
  sender_name: string
  message_type: 'text' | 'image' | 'video' | 'file'
  content: string
  attachment_url: string | null
  delivery_status: 'pending' | 'sent' | 'delivered' | 'read' | 'failed'
  is_read: boolean
  created_at: string
}

export interface InboxConversation {
  id: number
  lead_id: number
  source_channel: InboxChannel
  external_conversation_id: string | null
  assigned_user_id: number | null
  assigned_user_name: string | null
  status: ConversationStatus
  is_read: boolean
  is_starred: boolean
  is_archived: boolean
  last_message_at: string | null
  created_at: string
  updated_at: string
  customer: InboxCustomer
  latest_message: InboxMessage | null
  messages?: InboxMessage[]
}

export interface UnreadCounts {
  all: number
  channels: Record<InboxChannel, number>
}
