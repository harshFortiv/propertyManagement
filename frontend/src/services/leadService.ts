import { api } from './api'
import type {
  Lead,
  LeadActivity,
  LeadAnalyticsResponse,
} from '../types/api'

export const leadService = {
  list: (channel?: string) =>
    api
      .get<Lead[]>(channel ? `/leads/channel/${channel}` : '/leads')
      .then((r) => r.data),
  get: (id: number) =>
    api.get<Lead>(`/leads/${id}`).then((r) => r.data),
  activities: (id: number) =>
    api.get<LeadActivity[]>(`/leads/${id}/activities`).then((r) => r.data),
  updateStatus: (id: number, status: string) =>
    api.patch<Lead>(`/leads/${id}/status`, { status }).then((r) => r.data),
  assign: (id: number, assigned_user_id: number) =>
    api
      .patch<Lead>(`/leads/${id}/assign`, { assigned_user_id })
      .then((r) => r.data),
  createManual: (payload: {
    name: string
    email?: string
    phone?: string
    source_campaign?: string
    source_ad_id?: string
    message?: string
  }) =>
    api.post<Lead>('/leads/manual', payload).then((r) => r.data),
  analytics: () =>
    api.get<LeadAnalyticsResponse>('/leads/analytics').then((r) => r.data),
}
