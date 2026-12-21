import { api } from './client'

export const listSystems = () => api('/solar-systems')
export const getSystem = (id) => api(`/solar-systems/${id}`)
export const createSystem = (body) => api('/solar-systems', { method: 'POST', body })
export const deleteSystem = (id) => api(`/solar-systems/${id}`, { method: 'DELETE' })

export function getEstimate(id, params) {
  const query = new URLSearchParams(Object.entries(params).map(([key, value]) => [key, String(value)]))
  return api(`/solar-systems/${id}/estimate?${query}`)
}
