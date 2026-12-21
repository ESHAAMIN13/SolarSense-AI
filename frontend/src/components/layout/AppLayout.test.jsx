import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import AppLayout from './AppLayout'

const logout = vi.fn()
vi.mock('../../contexts/AuthContext', () => ({ useAuth: () => ({ user: { email: 'esha@example.com' }, logout }) }))

const setup = () =>
  render(
    <MemoryRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<p>page content</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  )

beforeEach(() => {
  logout.mockReset()
})

describe('AppLayout', () => {
  it('shows the user email and the page content', () => {
    setup()
    expect(screen.getByText('esha@example.com')).toBeInTheDocument()
    expect(screen.getByText('page content')).toBeInTheDocument()
  })

  it('tells the user when logging out failed', async () => {
    logout.mockRejectedValue(new TypeError('Failed to fetch'))
    setup()
    await userEvent.click(screen.getByRole('button', { name: 'Log out' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not log you out')
  })

  it('shows no error when logging out works', async () => {
    logout.mockResolvedValue()
    setup()
    await userEvent.click(screen.getByRole('button', { name: 'Log out' }))
    expect(logout).toHaveBeenCalled()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })
})
