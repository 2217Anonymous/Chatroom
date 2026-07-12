import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useLoginMutation, useRegisterMutation } from '../store/api'
import { useAppDispatch } from '../store/hooks'
import { setCredentials } from '../store/authSlice'

export default function LoginPage() {
  const [isRegister, setIsRegister] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [username, setUsername] = useState('')
  const [login, { isLoading: loginLoading }] = useLoginMutation()
  const [register, { isLoading: regLoading }] = useRegisterMutation()
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      const result = isRegister
        ? await register({ email, username, password }).unwrap()
        : await login({ email, password }).unwrap()
      dispatch(setCredentials({
        user: result.user,
        accessToken: result.access_token,
        refreshToken: result.refresh_token,
      }))
      navigate('/rooms')
    } catch {
      setError('Authentication failed. Check your credentials.')
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center">
      <div className="bg-slate-900 p-8 rounded-xl w-full max-w-md shadow-2xl border border-slate-700">
        <h1 className="text-2xl font-bold text-white mb-6">
          {isRegister ? 'Create Account' : 'Sign In'}
        </h1>
        {error && <p className="text-red-400 text-sm mb-4">{error}</p>}
        <form onSubmit={handleSubmit} className="space-y-4">
          {isRegister && (
            <input
              type="text" placeholder="Username" value={username}
              onChange={(e) => setUsername(e.target.value)} required
              className="w-full bg-slate-800 text-white px-4 py-2 rounded border border-slate-600 focus:outline-none focus:border-blue-500"
            />
          )}
          <input
            type="email" placeholder="Email" value={email}
            onChange={(e) => setEmail(e.target.value)} required
            className="w-full bg-slate-800 text-white px-4 py-2 rounded border border-slate-600 focus:outline-none focus:border-blue-500"
          />
          <input
            type="password" placeholder="Password" value={password}
            onChange={(e) => setPassword(e.target.value)} required minLength={8}
            className="w-full bg-slate-800 text-white px-4 py-2 rounded border border-slate-600 focus:outline-none focus:border-blue-500"
          />
          <button
            type="submit" disabled={loginLoading || regLoading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded font-medium disabled:opacity-50"
          >
            {isRegister ? 'Register' : 'Login'}
          </button>
        </form>
        <p className="text-slate-400 text-sm mt-4 text-center">
          {isRegister ? 'Already have an account?' : "Don't have an account?"}{' '}
          <button onClick={() => setIsRegister(!isRegister)} className="text-blue-400 hover:underline">
            {isRegister ? 'Sign In' : 'Register'}
          </button>
        </p>
        <div className="mt-6 flex gap-2 justify-center">
          <a href={`${import.meta.env.VITE_API_BASE_URL}/auth/sso/google`} className="text-xs bg-slate-700 px-3 py-1 rounded text-slate-300 hover:bg-slate-600">Google</a>
          <a href={`${import.meta.env.VITE_API_BASE_URL}/auth/sso/github`} className="text-xs bg-slate-700 px-3 py-1 rounded text-slate-300 hover:bg-slate-600">GitHub</a>
        </div>
      </div>
    </div>
  )
}
