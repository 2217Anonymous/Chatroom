import { createSlice, type PayloadAction } from '@reduxjs/toolkit'

interface ChatState {
  typingUsers: string[]
  onlineUsers: string[]
  notifications: string[]
  wsConnected: boolean
}

const initialState: ChatState = {
  typingUsers: [],
  onlineUsers: [],
  notifications: [],
  wsConnected: false,
}

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    setTypingUsers: (state, action: PayloadAction<string[]>) => {
      state.typingUsers = action.payload
    },
    setOnlineUsers: (state, action: PayloadAction<string[]>) => {
      state.onlineUsers = action.payload
    },
    addNotification: (state, action: PayloadAction<string>) => {
      state.notifications.unshift(action.payload)
      if (state.notifications.length > 20) state.notifications.pop()
    },
    clearNotifications: (state) => {
      state.notifications = []
    },
  },
})

export const { setTypingUsers, setOnlineUsers, addNotification, clearNotifications } = chatSlice.actions
export default chatSlice.reducer
