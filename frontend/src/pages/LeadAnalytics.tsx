import { useEffect, useState } from 'react'
import { leadService } from '../services/leadService'
import type { LeadAnalyticsResponse } from '../types/api'

export default function LeadAnalytics() {
  const [analytics, setAnalytics] = useState<LeadAnalyticsResponse | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    leadService.analytics().then(setAnalytics).catch((err: Error) => setError(err.message))
  }, [])

  return (
    <div>
      <p className="text-sm font-medium text-teal-700">Super Admin</p>
      <h1 className="text-2xl font-semibold text-[#10233f]">Lead analytics</h1>
      {error && <div className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {analytics && (
        <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {analytics.channels.map((channel) => (
            <section key={channel.channel} className="rounded-xl border border-slate-200 bg-white p-5">
              <h2 className="font-semibold capitalize text-[#10233f]">{channel.channel}</h2>
              <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
                <div><dt className="text-slate-400">Total</dt><dd className="font-semibold">{channel.total}</dd></div>
                <div><dt className="text-slate-400">New</dt><dd className="font-semibold">{channel.new}</dd></div>
                <div><dt className="text-slate-400">Contacted</dt><dd className="font-semibold">{channel.contacted}</dd></div>
                <div><dt className="text-slate-400">Interested</dt><dd className="font-semibold">{channel.interested}</dd></div>
                <div><dt className="text-slate-400">Converted</dt><dd className="font-semibold">{channel.converted}</dd></div>
                <div><dt className="text-slate-400">Conversion</dt><dd className="font-semibold">{channel.conversion_percentage}%</dd></div>
              </dl>
            </section>
          ))}
        </div>
      )}
    </div>
  )
}
