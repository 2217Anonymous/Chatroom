export interface User {
  id: string
  email: string
  username: string
  full_name: string | null
  avatar_url: string | null
  is_active: boolean
  is_verified: boolean
  created_at: string
  updated_at: string
}

export interface Room {
  id: string
  name: string
  description: string | null
  is_private: boolean
  created_by: string
  max_members: number | null
  member_count: number
  created_at: string
  updated_at: string
}

export interface Message {
  id: string
  room_id: string
  user_id: string
  username: string
  content: string
  reply_to_id: string | null
  file_url: string | null
  file_name: string | null
  is_edited: boolean
  created_at: string
  updated_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
}

export interface Paginated<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}
