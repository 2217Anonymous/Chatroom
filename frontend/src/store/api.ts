import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react'
import type { BaseQueryFn, FetchArgs, FetchBaseQueryError } from '@reduxjs/toolkit/query'
import type { Message, Paginated, Room, TokenResponse, User } from '../types'

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1'

const rawBaseQuery = fetchBaseQuery({
  baseUrl: API_BASE,
  prepareHeaders: (headers) => {
    const token = sessionStorage.getItem('access_token')
    if (token) headers.set('Authorization', `Bearer ${token}`)
    return headers
  },
})

const baseQueryWithReauth: BaseQueryFn<string | FetchArgs, unknown, FetchBaseQueryError> = async (
  args,
  api,
  extraOptions,
) => {
  let result = await rawBaseQuery(args, api, extraOptions)

  if (result.error?.status === 401) {
    const refresh = sessionStorage.getItem('refresh_token')
    if (refresh) {
      const refreshResult = await rawBaseQuery(
        { url: '/auth/refresh', method: 'POST', body: { refresh_token: refresh } },
        api,
        extraOptions,
      )
      if (refreshResult.data) {
        const data = refreshResult.data as TokenResponse
        sessionStorage.setItem('access_token', data.access_token)
        sessionStorage.setItem('refresh_token', data.refresh_token)
        result = await rawBaseQuery(args, api, extraOptions)
      } else {
        sessionStorage.clear()
      }
    }
  }
  return result
}

export const api = createApi({
  reducerPath: 'api',
  baseQuery: baseQueryWithReauth,
  tagTypes: ['User', 'Room', 'Message', 'Admin'],
  endpoints: (builder) => ({
    register: builder.mutation<TokenResponse, { email: string; username: string; password: string; full_name?: string }>({
      query: (body) => ({ url: '/auth/register', method: 'POST', body }),
    }),
    login: builder.mutation<TokenResponse, { email: string; password: string }>({
      query: (body) => ({ url: '/auth/login', method: 'POST', body }),
    }),
    getMe: builder.query<User, void>({
      query: () => '/users/me',
      providesTags: ['User'],
    }),
    getRooms: builder.query<Paginated<Room>, { page?: number }>({
      query: ({ page = 1 }) => `/rooms?page=${page}`,
      providesTags: ['Room'],
    }),
    getMyRooms: builder.query<Paginated<Room>, void>({
      query: () => '/rooms/me',
      providesTags: ['Room'],
    }),
    createRoom: builder.mutation<Room, { name: string; description?: string; is_private?: boolean }>({
      query: (body) => ({ url: '/rooms', method: 'POST', body }),
      invalidatesTags: ['Room'],
    }),
    joinRoom: builder.mutation<Room, string>({
      query: (id) => ({ url: `/rooms/${id}/join`, method: 'POST' }),
      invalidatesTags: ['Room'],
    }),
    leaveRoom: builder.mutation<Room, string>({
      query: (id) => ({ url: `/rooms/${id}/leave`, method: 'POST' }),
      invalidatesTags: ['Room'],
    }),
    getMessages: builder.query<Message[], { roomId: string; limit?: number }>({
      query: ({ roomId, limit = 50 }) => `/rooms/${roomId}/messages?limit=${limit}`,
      providesTags: (_r, _e, { roomId }) => [{ type: 'Message', id: roomId }],
    }),
    sendMessage: builder.mutation<Message, { roomId: string; content: string; reply_to_id?: string }>({
      query: ({ roomId, ...body }) => ({ url: `/rooms/${roomId}/messages`, method: 'POST', body }),
      invalidatesTags: (_r, _e, { roomId }) => [{ type: 'Message', id: roomId }],
    }),
    searchUsers: builder.query<Paginated<User>, string>({
      query: (q) => `/users/search?q=${encodeURIComponent(q)}`,
    }),
    searchRooms: builder.query<Paginated<Room>, string>({
      query: (q) => `/rooms/search?q=${encodeURIComponent(q)}`,
      providesTags: ['Room'],
    }),
    getAdminUsers: builder.query<Paginated<User>, void>({
      query: () => '/admin/users',
      providesTags: ['Admin'],
    }),
    getAuditLogs: builder.query<Paginated<{ id: string; action: string; resource_type: string; created_at: string }>, void>({
      query: () => '/admin/audit-logs',
      providesTags: ['Admin'],
    }),
  }),
})

export const {
  useRegisterMutation,
  useLoginMutation,
  useGetMeQuery,
  useGetRoomsQuery,
  useGetMyRoomsQuery,
  useCreateRoomMutation,
  useJoinRoomMutation,
  useLeaveRoomMutation,
  useGetMessagesQuery,
  useSendMessageMutation,
  useSearchUsersQuery,
  useSearchRoomsQuery,
  useGetAdminUsersQuery,
  useGetAuditLogsQuery,
} = api
