import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { Splash } from './ProtectedRoute'

// Login and register pages: a logged-in user is sent to the dashboard instead.
export default function PublicOnlyRoute() {
  const { status } = useAuth()
  if (status === 'loading') return <Splash />
  if (status === 'authenticated') return <Navigate to="/" replace />
  return <Outlet />
}
