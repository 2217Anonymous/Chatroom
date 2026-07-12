import { useState, useRef, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import Navbar from '../components/Navbar'
import { useGetMessagesQuery, useSendMessageMutation } from '../store/api'
import { useAppDispatch } from '../store/hooks'
import { setActiveRoom } from '../store/roomSlice'
import { useRoomWebSocket } from '../hooks/useRoomWebSocket'
import { useAppSelector } from '../store/hooks'
import { selectTypingUsers } from '../store/selectors'

export default function ChatPage() {
  const { roomId } = useParams<{ roomId: string }>()
  const { data: messages = [], refetch } = useGetMessagesQuery({ roomId: roomId! }, { skip: !roomId })
  const [sendMessage] = useSendMessageMutation()
  const [content, setContent] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)
  const dispatch = useAppDispatch()
  const token = sessionStorage.getItem('access_token')
  const typingUsers = useAppSelector(selectTypingUsers)
  const { sendTyping } = useRoomWebSocket(roomId ?? null, token)

  useEffect(() => {
    if (roomId) dispatch(setActiveRoom({ id: roomId } as never))
    return () => { dispatch(setActiveRoom(null)) }
  }, [roomId, dispatch])

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!content.trim() || !roomId) return
    await sendMessage({ roomId, content })
    setContent('')
    refetch()
  }

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col">
      <Navbar />
      <div className="flex-1 flex flex-col max-w-3xl mx-auto w-full p-4">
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
