import { api } from './api'
import type { Property } from '../types/api'

export const propertyService = {
  list: (params?: { location?: string; max_price?: number; bhk?: number }) =>
    api.get<Property[]>('/properties', { params }).then((r) => r.data),
  create: (property: Omit<Property, 'id' | 'status'> & { status?: string }) =>
    api.post<Property>('/properties', property).then((r) => r.data),
  update: (id: number, property: Omit<Property, 'id' | 'status' | 'owner_id' | 'owner_name'> & { status?: string }) =>
    api.patch<Property>(`/properties/${id}`, property).then((r) => r.data),
  remove: (id: number) => api.delete(`/properties/${id}`),
  importCsv: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post<{ created: number }>('/inventory/import', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then((r) => r.data)
  },
}
