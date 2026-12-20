import Button from '../../components/common/Button'
import { useAuth } from '../../contexts/AuthContext'

export default function DashboardPage() {
  const { user, logout } = useAuth()
  return (
    <main className="mx-auto max-w-3xl px-4 py-10">
      <header className="flex items-center justify-between">
        <p className="text-xl font-bold tracking-tight">
          Solar<span className="text-amber-500">Sense</span> AI
        </p>
        <Button variant="secondary" onClick={logout}>
          Log out
        </Button>
      </header>
      <section className="mt-8 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <h1 className="text-lg font-semibold">Dashboard</h1>
        <p className="mt-2 text-sm text-slate-600">
          Signed in as <span className="font-medium text-slate-900">{user?.email}</span>
        </p>
        <p className="mt-4 text-sm text-slate-500">Your solar systems and power estimates will appear here next.</p>
      </section>
    </main>
  )
}
