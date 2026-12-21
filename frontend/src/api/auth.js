import { api, ApiError, refreshAccessToken, setAccessToken } from './client'

export function register({ email, password, full_name }) {
  return api('/auth/register', { method: 'POST', body: { email, password, full_name: full_name || null } })
}

export async function login({ email, password }) {
  const data = await api('/auth/login', { method: 'POST', body: { email, password } })
  setAccessToken(data.access_token)
  return data
}

// Throws when the server cannot be reached: then the refresh cookie is still valid, so we must not pretend to be logged out.
export async function logout() {
  await api('/auth/logout', { method: 'POST' })
  setAccessToken(null)
}

export const getMe = () => api('/users/me')

// Silent login when the page loads: if the refresh cookie is still valid we get a user, otherwise null.
export async function restoreSession() {
  try {
    await refreshAccessToken()
    return await getMe()
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return null
    throw error
  }
}
