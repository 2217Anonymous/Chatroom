import { useEffect, useRef, useCallback } from 'react'
import { useAppDispatch } from '../store/hooks'
import { setTypingUsers, addNotification } from '../store/chatSlice'

const WS_BASE = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000'

export function useRoomWebSocket(roomId: string | null, token: string | null) {
  const dispatch = useAppDispatch()
  const wsRef = useRef<WebSocket | null>(null)

  const send = useCallback((data: object) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(data))
    }
  }, [])

  useEffect(() => {
    if (!roomId || !token) return

    const ws = new WebSocket(`${WS_BASE}/ws/rooms/${roomId}?token=${token}`)
    wsRef.current = ws

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data)
      switch (msg.type) {
        case 'typing':
          dispatch(setTypingUsers(msg.is_typing ? [msg.user_id] : []))
          break
        case 'user_online':
        case 'user_offline':
          dispatch(addNotification(`${msg.user_id} is ${msg.type === 'user_online' ? 'online' : 'offline'}`))
          break
        case 'notification':
          dispatch(addNotification(msg.message || 'New notification'))
          break
        case 'read_receipt':
          break
      }
    }

    ws.onopen = () => {
      const interval = setInterval(() => send({ type: 'ping' }), 30000)
      ws.addEventListener('close', () => clearInterval(interval))
    }

    return () => {
      ws.close()
      wsRef.current = null
    }
  }, [roomId, token, dispatch, send])

  const sendTyping = useCallback((isTyping: boolean) => send({ type: 'typing', is_typing: isTyping }), [send])
  const sendReadReceipt = useCallback((messageId: string) => send({ type: 'read', message_id: messageId }), [send])

  return { sendTyping, sendReadReceipt }
}
