import { createSelector } from '@reduxjs/toolkit'
import type { RootState } from './index'

export const selectAuth = (state: RootState) => state.auth
export const selectIsAuthenticated = createSelector(selectAuth, (auth) => auth.isAuthenticated)
export const selectCurrentUser = createSelector(selectAuth, (auth) => auth.user)

export const selectRoom = (state: RootState) => state.room
export const selectActiveRoom = createSelector(selectRoom, (room) => room.activeRoom)
export const selectActiveRoomId = createSelector(selectRoom, (room) => room.activeRoomId)

export const selectChat = (state: RootState) => state.chat
export const selectTypingUsers = createSelector(selectChat, (chat) => chat.typingUsers)
export const selectOnlineUsers = createSelector(selectChat, (chat) => chat.onlineUsers)
export const selectWsConnected = createSelector(selectChat, (chat) => chat.wsConnected)
export const selectNotifications = createSelector(selectChat, (chat) => chat.notifications)

export const selectIsAdmin = createSelector(
  selectCurrentUser,
  (user) => user?.username === 'admin' || false,
)
