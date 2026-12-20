import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../../api/client'
import LoginPage from './LoginPage'

const login = vi.fn()
vi.mock('../../contexts/AuthContext', () => ({ useAuth: () => ({ login, status: 'anonymous' }) }))

const setup = () => {
  render(
    <MemoryRouter>
      <LoginPage />
    </MemoryRouter>,
  )
  return userEvent.setup()
}

beforeEach(() => {
  login.mockReset()
})

describe('LoginPage', () => {
  it('shows validation messages and does not call the server for an empty form', async () => {
    const user = setup()
    await user.click(screen.getByRole('button', { name: 'Log in' }))
    expect(await screen.findByText('Enter a valid email address')).toBeInTheDocument()
    expect(screen.getByText('Enter your password')).toBeInTheDocument()
    expect(login).not.toHaveBeenCalled()
  })

  it('rejects an email that is not an email', async () => {
    const user = setup()
    await user.type(screen.getByLabelText('Email'), 'not-an-email')
    await user.type(screen.getByLabelText('Password'), 'whatever-password')
    await user.click(screen.getByRole('button', { name: 'Log in' }))
    expect(await screen.findByText('Enter a valid email address')).toBeInTheDocument()
    expect(login).not.toHaveBeenCalled()
  })

  it('sends the typed values to login', async () => {
    login.mockResolvedValue()
    const user = setup()
    await user.type(screen.getByLabelText('Email'), 'esha@example.com')
    await user.type(screen.getByLabelText('Password'), 'a-long-test-password')
    await user.click(screen.getByRole('button', { name: 'Log in' }))
    await waitFor(() => expect(login).toHaveBeenCalledWith({ email: 'esha@example.com', password: 'a-long-test-password' }))
  })

  it('shows the server message when the login is refused', async () => {
    login.mockRejectedValue(new ApiError(401, 'Invalid email or password'))
    const user = setup()
    await user.type(screen.getByLabelText('Email'), 'esha@example.com')
    await user.type(screen.getByLabelText('Password'), 'wrong-password-1')
    await user.click(screen.getByRole('button', { name: 'Log in' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password')
  })

  it('shows a friendly message when the server cannot be reached', async () => {
    login.mockRejectedValue(new TypeError('Failed to fetch'))
    const user = setup()
    await user.type(screen.getByLabelText('Email'), 'esha@example.com')
    await user.type(screen.getByLabelText('Password'), 'a-long-test-password')
    await user.click(screen.getByRole('button', { name: 'Log in' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server')
  })
})
