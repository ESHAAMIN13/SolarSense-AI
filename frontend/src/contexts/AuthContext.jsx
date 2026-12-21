import { useQueryClient } from '@tanstack/react-query'
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import * as authApi from '../api/auth'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const queryClient = useQueryClient()
  const [user, setUser] = useState(null)
  const [status, setStatus] = useState('loading') // loading | authenticated | anonymous

  useEffect(() => {
    let cancelled = false
    authApi
      .restoreSession()
      .then((u) => {
        if (cancelled) return
        setUser(u)
        setStatus(u ? 'authenticated' : 'anonymous')
      })
      .catch(() => {
        if (!cancelled) setStatus('anonymous')
      })
    return () => {
      cancelled = true
    }
  }, [])

  const login = useCallback(
    async (credentials) => {
      await authApi.login(credentials)
      queryClient.clear() // nothing cached from a previous user may be shown
      setUser(await authApi.getMe())
      setStatus('authenticated')
    },
    [queryClient],
  )

  // If the server cannot be reached this throws and the user stays logged in (the caller shows a message).
  const logout = useCallback(async () => {
    await authApi.logout()
    queryClient.clear() // forget this user's data in the browser
    setUser(null)
    setStatus('anonymous')
  }, [queryClient])

  const value = useMemo(() => ({ user, status, login, logout }), [user, status, login, logout])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used inside AuthProvider')
  return context
}
