import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { api, ApiError, refreshAccessToken, setAccessToken } from './client'

const json = (status, body) => ({ status, ok: status >= 200 && status < 300, json: async () => body })

beforeEach(() => {
  setAccessToken(null)
  vi.stubGlobal('fetch', vi.fn())
})
afterEach(() => vi.unstubAllGlobals())

describe('api client', () => {
  it('always sends cookies and the bearer token', async () => {
    setAccessToken('tok1')
    fetch.mockResolvedValueOnce(json(200, { ok: true }))
    await api('/users/me')
    const [url, options] = fetch.mock.calls[0]
    expect(url).toBe('/api/v1/users/me')
    expect(options.credentials).toBe('include')
    expect(options.headers.Authorization).toBe('Bearer tok1')
  })

  it('refreshes once and retries when the access token has expired', async () => {
    setAccessToken('old')
    fetch
      .mockResolvedValueOnce(json(401, { detail: 'Not authenticated' }))
      .mockResolvedValueOnce(json(200, { access_token: 'new' }))
      .mockResolvedValueOnce(json(200, { email: 'a@b.com' }))
    const data = await api('/users/me')
    expect(data).toEqual({ email: 'a@b.com' })
    expect(fetch).toHaveBeenCalledTimes(3)
    expect(fetch.mock.calls[1][0]).toBe('/api/v1/auth/refresh')
    expect(fetch.mock.calls[2][1].headers.Authorization).toBe('Bearer new')
  })

  it('gives up with the 401 when the refresh fails (user must log in again)', async () => {
    fetch
      .mockResolvedValueOnce(json(401, { detail: 'Not authenticated' }))
      .mockResolvedValueOnce(json(401, { detail: 'Not authenticated' }))
    await expect(api('/users/me')).rejects.toMatchObject({ status: 401 })
    expect(fetch).toHaveBeenCalledTimes(2)
  })

  it('never tries to refresh for /auth/ endpoints (wrong password is just a 401)', async () => {
    fetch.mockResolvedValueOnce(json(401, { detail: 'Invalid email or password' }))
    await expect(api('/auth/login', { method: 'POST', body: {} })).rejects.toThrow('Invalid email or password')
    expect(fetch).toHaveBeenCalledTimes(1)
  })

  it('runs only ONE refresh request when several callers refresh at the same time', async () => {
    let release
    fetch.mockImplementation(() => new Promise((resolve) => (release = () => resolve(json(200, { access_token: 'shared' })))))
    const a = refreshAccessToken()
    const b = refreshAccessToken()
    release()
    expect(await a).toBe('shared')
    expect(await b).toBe('shared')
    expect(fetch).toHaveBeenCalledTimes(1)
  })

  it('turns validation errors from the server into a readable message', async () => {
    fetch.mockResolvedValueOnce(json(422, { detail: [{ msg: 'String should have at least 10 characters' }] }))
    const error = await api('/auth/register', { method: 'POST', body: {} }).catch((e) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect(error.message).toBe('String should have at least 10 characters')
  })
})
