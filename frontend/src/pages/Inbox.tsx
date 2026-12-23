import { useEffect, useMemo, useState } from 'react'
import { ArrowLeft, ChevronLeft, ChevronRight } from 'lucide-react'
import ConversationList from '../components/inbox/ConversationList'
import ConversationView from '../components/inbox/ConversationView'
import InboxFilters from '../components/inbox/InboxFilters'
import InboxSidebar from '../components/inbox/InboxSidebar'
import useAuth from '../hooks/useAuth'
import useInbox from '../hooks/useInbox'
import { api } from '../services/api'

type AssignableUser = { id: number; full_name: string }

export default function Inbox() {
  const { user } = useAuth()
  const [view, setView] = useState('all')
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [assigned, setAssigned] = useState('')
  const [page, setPage] = useState(1)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [mobilePanel, setMobilePanel] = useState<'list' | 'conversation'>('list')
  const [users, setUsers] = useState<AssignableUser[]>([])

  const query = useMemo(() => {
    const params: {
      channel?: string
      unread?: boolean
      starred?: boolean
      archived?: boolean
      status?: string
      assigned_user_id?: number
      search?: string
      limit: number
      offset: number
    } = {
      limit: 20,
      offset: (page - 1) * 20,
    }
    if (['instagram', 'whatsapp', 'facebook', 'website', 'manual'].includes(view)) {
      params.channel = view
    } else if (view === 'unread') {
      params.unread = true
    } else if (view === 'starred') {
      params.starred = true
    } else if (view === 'archived') {
      params.archived = true
    } else {
      params.archived = false
    }
    if (status) params.status = status
    if (assigned) params.assigned_user_id = Number(assigned)
    if (search.trim()) params.search = search.trim()
    return params
  }, [view, status, assigned, search, page])

  const { conversations, counts, loading, error } = useInbox(query)

  useEffect(() => {
    setPage(1)
    setSelectedId(null)
  }, [view, search, status, assigned])

  useEffect(() => {
    if (user?.role === 'super_admin') {
      api.get<AssignableUser[]>('/users').then((response) => setUsers(response.data)).catch(() => {})
    }
  }, [user])

  const selectView = (value: string) => {
    setView(value)
    setMobilePanel('list')
  }

  return (
    <div className="h-[calc(100vh-7.5rem)] overflow-hidden rounded-xl border border-slate-200 bg-white">
      <div className="flex h-14 items-center justify-between border-b border-slate-200 px-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-teal-700">Omnichannel</p>
          <h1 className="text-lg font-semibold text-[#10233f]">Conversation inbox</h1>
        </div>
        <select className="input-field w-auto lg:hidden" value={view} onChange={(event) => selectView(event.target.value)}>
          <option value="all">All conversations</option>
          <option value="unread">Unread</option>
          <option value="starred">Starred</option>
          <option value="archived">Archived</option>
          <option value="instagram">Instagram</option>
          <option value="whatsapp">WhatsApp</option>
          <option value="facebook">Facebook</option>
          <option value="website">Website</option>
          <option value="manual">Manual</option>
        </select>
      </div>
      {error && <div className="border-b border-red-100 bg-red-50 px-4 py-2 text-xs text-red-700">{error}</div>}
      <div className="grid h-[calc(100%-3.5rem)] grid-cols-1 lg:grid-cols-[250px_370px_minmax(0,1fr)]">
        <div className="hidden lg:block">
          <InboxSidebar selected={view} counts={counts} onSelect={selectView} />
        </div>
        <section className={`min-w-0 border-r border-slate-200 ${mobilePanel === 'list' ? 'block' : 'hidden'} lg:block`}>
          <InboxFilters
            search={search}
            status={status}
            assigned={assigned}
            users={users}
            onSearch={setSearch}
            onStatus={setStatus}
            onAssigned={setAssigned}
          />
          <div className="h-[calc(100%-7.25rem)]">
            <ConversationList
              conversations={conversations}
              selectedId={selectedId}
              loading={loading}
              onSelect={(conversation) => {
                setSelectedId(conversation.id)
                setMobilePanel('conversation')
              }}
            />
          </div>
          <div className="flex h-12 items-center justify-between border-t px-3 text-xs text-slate-500">
            <button disabled={page === 1} onClick={() => setPage((value) => value - 1)}><ChevronLeft size={17} /></button>
            <span>Page {page}</span>
            <button disabled={conversations.length < 20} onClick={() => setPage((value) => value + 1)}><ChevronRight size={17} /></button>
          </div>
        </section>
        <section className={`min-w-0 ${mobilePanel === 'conversation' ? 'block' : 'hidden'} lg:block`}>
          <button className="flex items-center gap-1 border-b p-3 text-sm lg:hidden" onClick={() => setMobilePanel('list')}><ArrowLeft size={16} /> Conversations</button>
          <div className="h-[calc(100%-2.75rem)] lg:h-full">
            <ConversationView conversationId={selectedId} />
          </div>
        </section>
      </div>
    </div>
  )
}
