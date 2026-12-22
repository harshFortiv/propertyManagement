export interface Property {
  id: number
  title: string
  location: string
  price: number
  bhk: number
  carpet_area: number
  property_type: string
  possession_date: string
  amenities: string | string[]
  description: string
  status: string
  latitude?: number | null
  longitude?: number | null
  owner_id?: number | null
  owner_name?: string | null
}

export interface PropertyMedia {
  id: number
  property_id: number
  file_name: string
  original_file_name: string
  media_type: 'image' | 'video'
  mime_type: string
  file_size: number
  is_primary: boolean
  display_order: number
  created_at: string
  file_url: string
}

export interface Lead {
  id: number
  name: string
  email: string
  phone: string
  budget_min: number
  budget_max: number
  location: string
  bhk: number
  min_area: number
  property_type: string
  possession: string
  amenities: string
}

export interface Recommendation {
  property: Property
  score: number
  reasons: string[]
  ranking_breakdown?: Record<string, number>
  explanations?: string[]
}

export interface RecommendationResponse {
  lead_id: number | null
  count: number
  recommendations: Recommendation[]
}

export interface RecommendationPreferences {
  budget_min: number
  budget_max: number
  location: string
  bhk: number
  min_area: number
  property_type: string
  possession: string
  amenities: string[]
}

export interface RecommendationRequest {
  preferences: RecommendationPreferences
  lead: {
    name: string
    email: string
    phone: string
  }
  limit: number
  buyer_key?: string
}
