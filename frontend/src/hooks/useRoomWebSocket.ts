import { setOnlineUsers, setTypingUsers, addNotification } from '../store/chatSlice'

function getWebSocketUrl(roomId: string, token: string): string {
  const encodedToken = encodeURIComponent(token)
  const base = import.meta.env.VITE_WS_BASE_URL
  if (base) {
    return `${base}/ws/rooms/${roomId}?token=${encodedToken}`
  }
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws/rooms/${roomId}?token=${encodedToken}`
}

export type WsMessageHandler = (msg: Record<string, unknown>) => void

export function createRoomWebSocket(
  roomId: string,
  token: string,
  onMessage: WsMessageHandler,
  onStatusChange?: (status: 'connecting' | 'connected' | 'disconnected') => void,
): { close: () => void; send: (data: object) => void } {
  let ws: WebSocket | null = null
  let pingInterval: ReturnType<typeof setInterval> | null = null
  let reconnectTimeout: ReturnType<typeof setTimeout> | null = null
  let closed = false

  const send = (data: object) => {
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(data))
    }
  }

  const connect = () => {
    if (closed) return
    onStatusChange?.('connecting')
    ws = new WebSocket(getWebSocketUrl(roomId, token))

    ws.onopen = () => {
      onStatusChange?.('connected')
      pingInterval = setInterval(() => send({ type: 'ping' }), 30000)
    }

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        onMessage(msg)
      } catch {
        // ignore malformed messages
      }
    }

    ws.onclose = () => {
      onStatusChange?.('disconnected')
      if (pingInterval) clearInterval(pingInterval)
      if (!closed) {
        reconnectTimeout = setTimeout(connect, 3000)
      }
    }

    ws.onerror = () => {
      ws?.close()
    }
  }

  connect()

  return {
    close: () => {
      closed = true
      if (pingInterval) clearInterval(pingInterval)
      if (reconnectTimeout) clearTimeout(reconnectTimeout)
      ws?.close()
    },
    send,
  }
}

export function handleWsChatEvent(
  msg: Record<string, unknown>,
  dispatch: ReturnType<typeof import('../store/hooks').useAppDispatch>,
  onNewMessage?: (message: unknown) => void,
  onMessageEdited?: (message: unknown) => void,
  onMessageDeleted?: (messageId: string) => void,
) {
  switch (msg.type) {
    case 'connected':
      dispatch(setOnlineUsers((msg.online_users as string[]) ?? []))
      break
    case 'typing':
      if (msg.is_typing) {
        dispatch(setTypingUsers([msg.user_id as string]))
      } else {
        dispatch(setTypingUsers([]))
      }
      break
    case 'user_online':
    case 'user_offline':
      dispatch(setOnlineUsers((msg.online_users as string[]) ?? []))
      dispatch(
        addNotification(
          `User ${msg.type === 'user_online' ? 'joined' : 'left'} the room`,
        ),
      )
      break
    case 'new_message':
      onNewMessage?.(msg.message)
      break
    case 'message_edited':
      onMessageEdited?.(msg.message)
      break
    case 'message_deleted':
      onMessageDeleted?.(msg.message_id as string)
      break
    case 'read_receipt':
      break
    case 'pong':
      break
  }
}
