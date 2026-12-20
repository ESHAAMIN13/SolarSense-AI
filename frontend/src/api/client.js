// Small API client. The access token lives in memory only (never localStorage).
// The refresh token is an HttpOnly cookie that the browser sends by itself (credentials: 'include').
const BASE = '/api/v1'

let accessToken = null
let refreshPromise = null

export class ApiError extends Error {
  constructor(status, detail) {
    super(detail)
    this.status = status
    this.detail = detail
  }
}

export const setAccessToken = (token) => {
  accessToken = token
}

async function readBody(res) {
  if (res.status === 204) return null
  try {
    return await res.json()
  } catch {
    return null
  }
}

function messageFrom(body, status) {
  const detail = body && body.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length) return detail.map((d) => d.msg).join('; ')
  return `Request failed (${status})`
}

async function request(path, { method = 'GET', body, token } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers,
    credentials: 'include',
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })
  const data = await readBody(res)
  if (!res.ok) throw new ApiError(res.status, messageFrom(data, res.status))
  return data
}

// Only ONE refresh request may be in flight. A refresh token works once; two parallel refreshes
// (two components, React StrictMode, ...) would look like token theft to the server and log the user out.
export function refreshAccessToken() {
  if (!refreshPromise) {
    refreshPromise = request('/auth/refresh', { method: 'POST' })
      .then((data) => {
        accessToken = data.access_token
        return accessToken
      })
      .catch((error) => {
        accessToken = null
        throw error
      })
      .finally(() => {
        refreshPromise = null
      })
  }
  return refreshPromise
}

// Calls the API. If the access token has expired (401), refreshes it once and retries once.
export async function api(path, options = {}) {
  try {
    return await request(path, { ...options, token: accessToken })
  } catch (error) {
    if (error instanceof ApiError && error.status === 401 && !path.startsWith('/auth/')) {
      await refreshAccessToken()
      return request(path, { ...options, token: accessToken })
    }
    throw error
  }
}
