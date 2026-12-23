import { useEffect, useState } from 'react'
import { ChevronRight, Search } from 'lucide-react'
import { recommendationService } from '../../services/recommendationService'
import { api } from '../../services/api'
import type { InboxConversation } from '../../types/inbox'

export default function CustomerDetails({ conversation }: { conversation: InboxConversation }) {
  const [open, setOpen] = useState(true)
  const [matches, setMatches] = useState<number | null>(null)
  const [error, setError] = useState('')
  const [interestedProperties, setInterestedProperties] = useState<string[]>([])
  const customer = conversation.customer
  useEffect(() => {
    const buyerKey = customer.email || customer.phone || customer.name
    if (!buyerKey) return
    Promise.all([
      api.get<Array<{ property_id: number; lead_id: number | null; status: string }>>('/feedback', {
        params: { buyer_key: buyerKey },
      }),
      api.get<Array<{ id: number; title: string }>>('/properties'),
    ])
      .then(([feedbackResponse, propertiesResponse]) => {
        const propertyIds = new Set(
          feedbackResponse.data
            .filter(
              (item) =>
                item.lead_id === conversation.lead_id &&
                ['interested', 'shortlisted'].includes(item.status),
            )
            .map((item) => item.property_id),
        )
        setInterestedProperties(
          propertiesResponse.data
            .filter((property) => propertyIds.has(property.id))
            .map((property) => property.title),
        )
      })
      .catch(() => setInterestedProperties([]))
  }, [conversation.lead_id, customer.email, customer.phone, customer.name])
  const findMatches = async () => {
    setError('')
    try {
      const response = await recommendationService.recommend({
        preferences: {
          budget_min: customer.budget_min,
          budget_max: customer.budget_max,
          location: customer.location,
          bhk: customer.bhk,
          min_area: customer.min_area,
          property_type: customer.property_type,
          possession: '',
          amenities: customer.amenities ? customer.amenities.split('|').filter(Boolean) : [],
        },
        limit: 20,
      })
      setMatches(response.count)
    } catch (err) {
      setError((err as Error).message)
    }
  }
  return (
    <aside className={`border-l border-slate-200 bg-white transition-all ${open ? 'w-72' : 'w-12'}`}>
      <button className="flex w-full items-center justify-between p-4 text-sm font-medium" onClick={() => setOpen(!open)}>
        {open && 'Customer details'}
        <ChevronRight size={16} className={!open ? 'rotate-180' : ''} />
      </button>
      {open && (
        <div className="p-4 text-sm">
          <div className="rounded-lg bg-slate-50 p-3">
            <p className="font-semibold text-[#10233f]">{customer.name}</p>
            <p className="mt-1 text-slate-500">{customer.email || 'No email'}</p>
            <p className="text-slate-500">{customer.phone || 'No phone'}</p>
          </div>
          <dl className="mt-4 space-y-3">
            <div><dt className="text-xs text-slate-400">Lead source</dt><dd className="capitalize">{customer.source_channel}</dd></div>
            <div><dt className="text-xs text-slate-400">Budget</dt><dd>₹{customer.budget_min.toLocaleString('en-IN')}–₹{customer.budget_max.toLocaleString('en-IN')}</dd></div>
            <div><dt className="text-xs text-slate-400">Preferred location</dt><dd>{customer.location || 'Flexible'}</dd></div>
            <div><dt className="text-xs text-slate-400">Requirements</dt><dd>{customer.bhk} BHK · {customer.min_area} sq ft · {customer.property_type || 'Any'}</dd></div>
            <div><dt className="text-xs text-slate-400">Interested properties</dt><dd>{interestedProperties.length ? interestedProperties.join(', ') : 'None recorded'}</dd></div>
            <div><dt className="text-xs text-slate-400">Lead status</dt><dd className="capitalize">{customer.lead_status}</dd></div>
          </dl>
          <button className="btn-primary mt-5 w-full justify-center" onClick={findMatches}><Search size={15} /> Find matching properties</button>
          {matches !== null && <p className="mt-3 text-xs text-teal-700">{matches} matching properties found.</p>}
          {error && <p className="mt-3 text-xs text-red-600">{error}</p>}
        </div>
      )}
    </aside>
  )
}
