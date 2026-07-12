import { useState } from 'react'
import { Link } from 'react-router-dom'
import Navbar from '../components/Navbar'
import { useGetRoomsQuery, useCreateRoomMutation, useJoinRoomMutation } from '../store/api'

export default function RoomsPage() {
  const { data, isLoading } = useGetRoomsQuery({ page: 1 })
  const [createRoom] = useCreateRoomMutation()
  const [joinRoom] = useJoinRoomMutation()
  const [name, setName] = useState('')
  const [showCreate, setShowCreate] = useState(false)

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    await createRoom({ name, description: '', is_private: false })
    setName('')
    setShowCreate(false)
  }

  return (
    <div className="min-h-screen bg-slate-950">
      <Navbar />
      <div className="max-w-4xl mx-auto p-6">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold text-white">Chat Rooms</h1>
          <button onClick={() => setShowCreate(!showCreate)} className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded">
            + New Room
          </button>
        </div>
        {showCreate && (
          <form onSubmit={handleCreate} className="mb-6 flex gap-2">
            <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Room name" required
              className="flex-1 bg-slate-800 text-white px-4 py-2 rounded border border-slate-600" />
            <button type="submit" className="bg-green-600 text-white px-4 py-2 rounded">Create</button>
          </form>
        )}
        {isLoading ? (
          <p className="text-slate-400">Loading rooms...</p>
        ) : (
          <div className="grid gap-3">
            {data?.items.map((room) => (
              <div key={room.id} className="bg-slate-900 border border-slate-700 rounded-lg p-4 flex justify-between items-center">
                <div>
                  <h2 className="text-white font-semibold">{room.name}</h2>
                  <p className="text-slate-400 text-sm">{room.description || 'No description'}</p>
                  <span className="text-xs text-slate-500">{room.member_count} members · {room.is_private ? 'Private' : 'Public'}</span>
                </div>
                <div className="flex gap-2">
                  <button onClick={() => joinRoom(room.id)} className="text-sm bg-slate-700 hover:bg-slate-600 text-white px-3 py-1 rounded">Join</button>
                  <Link to={`/chat/${room.id}`} className="text-sm bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Open</Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
