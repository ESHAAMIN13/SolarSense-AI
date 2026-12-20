import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

export function Splash() {
  return (
    <div className="flex min-h-screen items-center justify-center text-sm text-slate-500" role="status">
      Loading…
    </div>
  )
}

// Pages that need a logged-in user.
export default function ProtectedRoute() {
  const { status } = useAuth()
  const location = useLocation()
  if (status === 'loading') return <Splash />
  if (status === 'anonymous') return <Navigate to="/login" replace state={{ from: location }} />
  return <Outlet />
}
