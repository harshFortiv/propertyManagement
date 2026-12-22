import { api } from './api'
import type { PropertyMedia } from '../types/api'

export const mediaService = {
  list: (propertyId: number) => api.get<PropertyMedia[]>(`/properties/${propertyId}/media`).then(r => r.data),
  upload: (propertyId: number, files: File[], onProgress: (value: number) => void) => {
    const form = new FormData()
    files.forEach(file => form.append('files', file))
    return api.post<PropertyMedia[]>(`/properties/${propertyId}/media`, form, {
      onUploadProgress: event => onProgress(event.total ? Math.round((event.loaded * 100) / event.total) : 0),
    }).then(r => r.data)
  },
  remove: (propertyId: number, mediaId: number) => api.delete(`/properties/${propertyId}/media/${mediaId}`),
  primary: (propertyId: number, mediaId: number) => api.patch(`/properties/${propertyId}/media/${mediaId}/primary`).then(r => r.data),
  reorder: (propertyId: number, ids: number[]) => api.patch(`/properties/${propertyId}/media/reorder`, { ids }).then(r => r.data),
}
