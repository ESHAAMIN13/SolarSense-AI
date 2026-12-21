import { useState } from 'react'
import { Link, Outlet } from 'react-router-dom'
import { useAuth } from '../../contexts/AuthContext'
import Alert from '../common/Alert'
import Button from '../common/Button'

export default function AppLayout() {
  const { user, logout } = useAuth()
  const [logoutError, setLogoutError] = useState('')

  const onLogout = async () => {
    setLogoutError('')
    try {
      await logout()
    } catch {
      setLogoutError('Could not log you out. Check your internet connection and try again.')
    }
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-4xl items-center justify-between px-4 py-3">
          <Link to="/" className="text-lg font-bold tracking-tight">
            Solar<span className="text-amber-500">Sense</span> AI
          </Link>
          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-slate-600 sm:inline">{user?.email}</span>
            <Button variant="secondary" onClick={onLogout}>
              Log out
            </Button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-4xl px-4 py-8">
        <div className="mb-4">
          <Alert>{logoutError}</Alert>
        </div>
        <Outlet />
      </main>
    </div>
  )
}
