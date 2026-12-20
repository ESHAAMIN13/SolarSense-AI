import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import PublicOnlyRoute from './PublicOnlyRoute'
import ProtectedRoute from './ProtectedRoute'

let status = 'anonymous'
vi.mock('../contexts/AuthContext', () => ({ useAuth: () => ({ status }) }))

const renderAt = (path) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route element={<PublicOnlyRoute />}>
          <Route path="/login" element={<p>login page</p>} />
        </Route>
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<p>private page</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  )

beforeEach(() => {
  status = 'anonymous'
})

describe('route guards', () => {
  it('sends a logged-out visitor to the login page', () => {
    renderAt('/')
    expect(screen.getByText('login page')).toBeInTheDocument()
    expect(screen.queryByText('private page')).not.toBeInTheDocument()
  })

  it('shows the private page to a logged-in user', () => {
    status = 'authenticated'
    renderAt('/')
    expect(screen.getByText('private page')).toBeInTheDocument()
  })

  it('sends a logged-in user away from the login page', () => {
    status = 'authenticated'
    renderAt('/login')
    expect(screen.getByText('private page')).toBeInTheDocument()
  })

  it('shows a loading state and no private content while the session is being restored', () => {
    status = 'loading'
    renderAt('/')
    expect(screen.getByRole('status')).toHaveTextContent('Loading')
    expect(screen.queryByText('private page')).not.toBeInTheDocument()
    expect(screen.queryByText('login page')).not.toBeInTheDocument()
  })
})
