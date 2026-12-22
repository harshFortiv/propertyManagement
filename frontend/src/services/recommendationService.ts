import { api } from './api'
import type { RecommendationRequest, RecommendationResponse } from '../types/api'

export const recommendationService = {
  recommend: (payload: RecommendationRequest) =>
    api.post<RecommendationResponse>('/recommendations', payload).then((r) => r.data),
  extract: (text: string) =>
    api.post('/nlp/extract', { text }).then((r) => r.data),
  feedback: (payload: { buyer_key: string; property_id: number; status: string; lead_id?: number }) =>
    api.post('/feedback', payload).then((r) => r.data),
}
