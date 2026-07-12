import Navbar from '../components/Navbar'
import { useGetAdminUsersQuery, useGetAuditLogsQuery } from '../store/api'

export default function AdminPage() {
  const { data: users } = useGetAdminUsersQuery()
  const { data: logs } = useGetAuditLogsQuery()

  return (
    <div className="min-h-screen bg-slate-950">
      <Navbar />
      <div className="max-w-5xl mx-auto p-6">
        <h1 className="text-2xl font-bold text-white mb-6">Admin Dashboard</h1>
        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-4">
            <h2 className="text-white font-semibold mb-3">Users ({users?.total ?? 0})</h2>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {users?.items.map((u) => (
                <div key={u.id} className="text-sm text-slate-300 flex justify-between">
                  <span>@{u.username}</span>
                  <span className="text-slate-500">{u.email}</span>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-4">
            <h2 className="text-white font-semibold mb-3">Audit Logs ({logs?.total ?? 0})</h2>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {logs?.items.map((log) => (
                <div key={log.id} className="text-sm text-slate-300">
                  <span className="text-blue-400">{log.action}</span> on {log.resource_type}
                  <span className="text-slate-500 text-xs block">{new Date(log.created_at).toLocaleString()}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
