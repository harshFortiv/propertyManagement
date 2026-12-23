import { useEffect, useState } from 'react'
import { api } from '../services/api'

type IntegrationStatus = Record<
  string,
  {
    configured: boolean
    variables: Record<string, boolean>
  }
>

export default function IntegrationSettings() {
  const [status, setStatus] = useState<IntegrationStatus | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    api.get<IntegrationStatus>('/integrations/status')
      .then((response) => setStatus(response.data))
      .catch((err: Error) => setError(err.message))
  }, [])

  return (
    <div>
      <p className="text-sm font-medium text-teal-700">Super Admin</p>
      <h1 className="text-2xl font-semibold text-[#10233f]">Integration settings</h1>
      <p className="mt-2 text-sm text-slate-500">
        Platform credentials are environment-managed. Secrets are never returned to the browser.
      </p>
      {error && <div className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {status && (
        <div className="mt-5 grid gap-4 lg:grid-cols-3">
          {Object.entries(status).map(([channel, item]) => (
            <section key={channel} className="rounded-xl border border-slate-200 bg-white p-5">
              <div className="flex items-center justify-between">
                <h2 className="font-semibold capitalize text-[#10233f]">{channel}</h2>
                <span className={`rounded-full px-2 py-1 text-xs ${item.configured ? 'bg-teal-50 text-teal-700' : 'bg-amber-50 text-amber-700'}`}>
                  {item.configured ? 'Configured' : 'Not configured'}
                </span>
              </div>
              <ul className="mt-4 space-y-2 text-xs">
                {Object.entries(item.variables).map(([name, present]) => (
                  <li key={name} className="flex items-center justify-between">
                    <span className="font-mono text-slate-500">{name}</span>
                    <span className={present ? 'text-teal-700' : 'text-red-600'}>{present ? 'Set' : 'Missing'}</span>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
    </div>
  )
}
