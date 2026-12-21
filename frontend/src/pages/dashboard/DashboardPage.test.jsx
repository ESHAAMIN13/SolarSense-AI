import { screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../../api/client'
import { listSystems } from '../../api/solarSystems'
import { renderWithProviders } from '../../test/utils'
import DashboardPage from './DashboardPage'

vi.mock('../../api/solarSystems', () => ({ listSystems: vi.fn(), createSystem: vi.fn() }))

const system = (over = {}) => ({
  id: 'a1', name: 'Home roof', latitude: 28.42, longitude: 70.3, timezone: 'Asia/Karachi',
  dc_capacity_kw: 5, tilt_deg: 28, azimuth_deg: 180, ...over,
})

beforeEach(() => {
  listSystems.mockReset()
})

describe('DashboardPage', () => {
  it('shows a helpful empty state', async () => {
    listSystems.mockResolvedValue([])
    renderWithProviders(<DashboardPage />)
    expect(await screen.findByText('No solar systems yet')).toBeInTheDocument()
  })

  it('lists the systems with a link to each', async () => {
    listSystems.mockResolvedValue([system(), system({ id: 'b2', name: 'Shop roof', dc_capacity_kw: 12 })])
    renderWithProviders(<DashboardPage />)
    const link = await screen.findByRole('link', { name: /Home roof/ })
    expect(link).toHaveAttribute('href', '/systems/a1')
    expect(screen.getByRole('link', { name: /Shop roof/ })).toHaveTextContent('12 kW')
  })

  it('shows a loading message first', () => {
    listSystems.mockReturnValue(new Promise(() => {}))
    renderWithProviders(<DashboardPage />)
    expect(screen.getByRole('status')).toHaveTextContent('Loading')
  })

  it('shows an error message when loading fails', async () => {
    listSystems.mockRejectedValue(new ApiError(500, 'Request failed (500)'))
    renderWithProviders(<DashboardPage />)
    expect(await screen.findByRole('alert')).toHaveTextContent('could not load your systems')
  })
})
