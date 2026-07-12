import { Link, useNavigate } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from '../store/hooks'
import { logout } from '../store/authSlice'
import { selectCurrentUser } from '../store/selectors'

export default function Navbar() {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const user = useAppSelector(selectCurrentUser)

  const handleLogout = () => {
    dispatch(logout())
    navigate('/login')
  }

  return (
    <nav className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between">
      <div className="flex gap-6 items-center">
        <Link to="/" className="font-bold text-lg">Chat Room</Link>
        <Link to="/rooms" className="hover:text-blue-300">Rooms</Link>
        <Link to="/profile" className="hover:text-blue-300">Profile</Link>
        <Link to="/admin" className="hover:text-blue-300">Admin</Link>
      </div>
      <div className="flex items-center gap-4">
        {user && <span className="text-sm text-slate-300">@{user.username}</span>}
        <button onClick={handleLogout} className="bg-red-600 hover:bg-red-700 px-3 py-1 rounded text-sm">
          Logout
        </button>
      </div>
    </nav>
  )
}
