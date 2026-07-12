import { useState, useRef, useEffect, useCallback } from 'react'
import { useParams } from 'react-router-dom'
import Navbar from '../components/Navbar'
import { useGetMessagesQuery, useSendMessageMutation, api } from '../store/api'
import { useAppDispatch, useAppSelector } from '../store/hooks'
import { setActiveRoom } from '../store/roomSlice'
import { createRoomWebSocket, handleWsChatEvent } from '../hooks/useRoomWebSocket'
import { selectTypingUsers, selectOnlineUsers } from '../store/selectors'
import type { Message } from '../types'

export default function ChatPage() {
  const { roomId } = useParams<{ roomId: string }>()
  const { data: messages = [] } = useGetMessagesQuery({ roomId: roomId! }, { skip: !roomId })
  const [sendMessage] = useSendMessageMutation()
  const [content, setContent] = useState('')
  const [wsStatus, setWsStatus] = useState<'connecting' | 'connected' | 'disconnected'>('disconnected')
  const bottomRef = useRef<HTMLDivElement>(null)
  const wsRef = useRef<{ close: () => void; send: (data: object) => void } | null>(null)
  const dispatch = useAppDispatch()
  const typingUsers = useAppSelector(selectTypingUsers)
  const onlineUsers = useAppSelector(selectOnlineUsers)

  const patchMessages = useCallback(
    (updater: (draft: Message[]) => void) => {
      if (!roomId) return
      dispatch(
        api.util.updateQueryData('getMessages', { roomId }, (draft) => {
          updater(draft)
        }),
      )
    },
    [dispatch, roomId],
  )

  useEffect(() => {
    if (roomId) dispatch(setActiveRoom({ id: roomId } as never))
    return () => { dispatch(setActiveRoom(null)) }
  }, [roomId, dispatch])

  useEffect(() => {
    if (!roomId) return
    const token = sessionStorage.getItem('access_token')
    if (!token) return

    wsRef.current = createRoomWebSocket(
      roomId,
      token,
      (msg) => {
        handleWsChatEvent(
          msg,
          dispatch,
          (message) => {
            const m = message as Message
            patchMessages((draft) => {
              if (!draft.find((d) => d.id === m.id)) draft.push(m)
            })
          },
          (message) => {
            const m = message as Message
            patchMessages((draft) => {
              const idx = draft.findIndex((d) => d.id === m.id)
              if (idx >= 0) draft[idx] = m
            })
          },
          (messageId) => {
            patchMessages((draft) => {
              const idx = draft.findIndex((d) => d.id === messageId)
              if (idx >= 0) draft[idx].content = '[deleted]'
            })
          },
        )
      },
      setWsStatus,
    )

    return () => {
      wsRef.current?.close()
      wsRef.current = null
    }
  }, [roomId, dispatch, patchMessages])

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const sendTyping = (isTyping: boolean) => {
    wsRef.current?.send({ type: 'typing', is_typing: isTyping })
  }

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!content.trim() || !roomId) return
    await sendMessage({ roomId, content })
    setContent('')
    sendTyping(false)
  }

  const statusColor = {
    connected: 'bg-green-500',
    connecting: 'bg-yellow-500',
    disconnected: 'bg-red-500',
  }[wsStatus]

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col">
      <Navbar />
      <div className="flex-1 flex flex-col max-w-3xl mx-auto w-full p-4">
        <div className="flex items-center gap-2 mb-3 text-xs text-slate-400">
          <span className={`w-2 h-2 rounded-full ${statusColor}`} />
          {wsStatus === 'connected' ? 'Live' : wsStatus === 'connecting' ? 'Connecting...' : 'Reconnecting...'}
          {onlineUsers.length > 0 && <span>· {onlineUsers.length} online</span>}
        </div>
        <div className="flex-1 overflow-y-auto space-y-3 mb-4">
          {messages.map((msg) => (
            <div key={msg.id} className="bg-slate-900 rounded-lg p-3 border border-slate-700">
              <div className="flex justify-between items-center mb-1">
                <span className="text-blue-400 text-sm font-medium">@{msg.username}</span>
                <span className="text-slate-500 text-xs">{new Date(msg.created_at).toLocaleTimeString()}</span>
              </div>
              <p className="text-white text-sm">{msg.content}</p>
              {msg.is_edited && <span className="text-xs text-slate-500">(edited)</span>}
              {msg.file_url && (
                <a href={msg.file_url} target="_blank" rel="noreferrer" className="text-blue-400 text-xs hover:underline">
                  {msg.file_name || 'Download file'}
                </a>
              )}
            </div>
          ))}
          <div ref={bottomRef} />
        </div>
        {typingUsers.length > 0 && (
          <p className="text-slate-400 text-xs mb-2">Someone is typing...</p>
        )}
        <form onSubmit={handleSend} className="flex gap-2">
          <input
            value={content}
            onChange={(e) => { setContent(e.target.value); sendTyping(true) }}
            onBlur={() => sendTyping(false)}
            placeholder="Type a message..."
            className="flex-1 bg-slate-800 text-white px-4 py-2 rounded border border-slate-600 focus:outline-none focus:border-blue-500"
          />
          <button type="submit" className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded">Send</button>
        </form>
      </div>
    </div>
  )
}
