import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { describe, expect, it, vi } from 'vitest'
import * as authApi from '../api/auth'
import { AuthProvider, useAuth } from './AuthContext'

vi.mock('../api/auth', () => ({
  restoreSession: vi.fn(),
  login: vi.fn(),
  logout: vi.fn(),
  getMe: vi.fn(),
}))

function Probe() {
  const { status, user, logout } = useAuth()
  const [failed, setFailed] = useState(false)
  return (
    <div>
      <p>status: {status}</p>
      <p>user: {user?.email ?? 'none'}</p>
      {failed && <p>logout failed</p>}
      <button onClick={() => logout().catch(() => setFailed(true))}>logout</button>
    </div>
  )
}

describe('AuthProvider', () => {
  it('restores a session on load and forgets all cached data on logout', async () => {
    authApi.restoreSession.mockResolvedValue({ email: 'esha@example.com' })
    authApi.logout.mockResolvedValue()
    const queryClient = new QueryClient()
    queryClient.setQueryData(['solar-systems'], [{ id: 'secret' }])

    render(
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <Probe />
        </AuthProvider>
      </QueryClientProvider>,
    )
    expect(await screen.findByText('status: authenticated')).toBeInTheDocument()
    expect(screen.getByText('user: esha@example.com')).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'logout' }))
    await waitFor(() => expect(screen.getByText('status: anonymous')).toBeInTheDocument())
    expect(queryClient.getQueryData(['solar-systems'])).toBeUndefined()
  })

  it('becomes anonymous when there is no session', async () => {
    authApi.restoreSession.mockResolvedValue(null)
    render(
      <QueryClientProvider client={new QueryClient()}>
        <AuthProvider>
          <Probe />
        </AuthProvider>
      </QueryClientProvider>,
    )
    expect(await screen.findByText('status: anonymous')).toBeInTheDocument()
  })

  it('stays logged in, and keeps its data, when the server cannot be reached on logout', async () => {
    authApi.restoreSession.mockResolvedValue({ email: 'esha@example.com' })
    authApi.logout.mockRejectedValue(new TypeError('Failed to fetch'))
    const queryClient = new QueryClient()
    queryClient.setQueryData(['solar-systems'], [{ id: 'a' }])
    render(
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <Probe />
        </AuthProvider>
      </QueryClientProvider>,
    )
    await screen.findByText('status: authenticated')
    await userEvent.click(screen.getByRole('button', { name: 'logout' }))
    expect(await screen.findByText('logout failed')).toBeInTheDocument()
    expect(screen.getByText('status: authenticated')).toBeInTheDocument()
    expect(queryClient.getQueryData(['solar-systems'])).toBeDefined()
  })
})
