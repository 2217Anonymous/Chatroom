import Navbar from '../components/Navbar'
import { useGetMeQuery } from '../store/api'

export default function ProfilePage() {
  const { data: user, isLoading } = useGetMeQuery()

  return (
    <div className="min-h-screen bg-slate-950">
      <Navbar />
      <div className="max-w-lg mx-auto p-6">
        <h1 className="text-2xl font-bold text-white mb-6">My Profile</h1>
        {isLoading ? (
          <p className="text-slate-400">Loading...</p>
        ) : user ? (
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-6 space-y-3">
            <div className="flex items-center gap-4">
              {user.avatar_url ? (
                <img src={user.avatar_url} alt="avatar" className="w-16 h-16 rounded-full" />
              ) : (
                <div className="w-16 h-16 rounded-full bg-blue-600 flex items-center justify-center text-white text-2xl font-bold">
                  {user.username[0].toUpperCase()}
                </div>
              )}
              <div>
                <h2 className="text-white font-semibold text-lg">{user.full_name || user.username}</h2>
                <p className="text-slate-400">@{user.username}</p>
              </div>
            </div>
            <div className="text-sm space-y-1 text-slate-300">
              <p>Email: {user.email}</p>
              <p>Verified: {user.is_verified ? 'Yes' : 'No'}</p>
              <p>Joined: {new Date(user.created_at).toLocaleDateString()}</p>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  )
}
