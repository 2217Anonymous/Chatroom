import { createSlice, type PayloadAction } from '@reduxjs/toolkit'
import type { Room } from '../types'

interface RoomState {
  activeRoomId: string | null
  activeRoom: Room | null
}

const initialState: RoomState = {
  activeRoomId: null,
  activeRoom: null,
}

const roomSlice = createSlice({
  name: 'room',
  initialState,
  reducers: {
    setActiveRoom: (state, action: PayloadAction<Room | null>) => {
      state.activeRoom = action.payload
      state.activeRoomId = action.payload?.id ?? null
    },
  },
})

export const { setActiveRoom } = roomSlice.actions
export default roomSlice.reducer
