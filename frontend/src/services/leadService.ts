import { api } from './api'
import type { Lead } from '../types/api'

export const leadService = {
  list: () => api.get<Lead[]>('/leads').then((r) => r.data),
}
