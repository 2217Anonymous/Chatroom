import { createSlice, type PayloadAction } from '@reduxjs/toolkit'
import type { User } from '../types'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
}

const initialState: AuthState = {
  user: null,
  isAuthenticated: !!sessionStorage.getItem('access_token'),
}

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setCredentials: (state, action: PayloadAction<{ user: User; accessToken: string; refreshToken: string }>) => {
      state.user = action.payload.user
      state.isAuthenticated = true
      sessionStorage.setItem('access_token', action.payload.accessToken)
      sessionStorage.setItem('refresh_token', action.payload.refreshToken)
    },
    logout: (state) => {
      state.user = null
      state.isAuthenticated = false
      sessionStorage.clear()
    },
    setUser: (state, action: PayloadAction<User>) => {
      state.user = action.payload
    },
  },
})

export const { setCredentials, logout, setUser } = authSlice.actions
export default authSlice.reducer
