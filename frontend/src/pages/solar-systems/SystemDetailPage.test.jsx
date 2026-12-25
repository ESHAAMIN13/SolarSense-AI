import { screen } from '@testing-library/react'
import { Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../../api/client'
import { getCalibration, getSystem, listReadings } from '../../api/solarSystems'
import { renderWithProviders } from '../../test/utils'
import SystemDetailPage from './SystemDetailPage'

vi.mock('../../api/solarSystems', () => ({
  getSystem: vi.fn(), listReadings: vi.fn(), getCalibration: vi.fn(), saveReading: vi.fn(), deleteReading: vi.fn(),
  deleteSystem: vi.fn(), getEstimate: vi.fn(),
}))

const system = { id: 's1', name: 'Home roof', latitude: 28.42, longitude: 70.3, timezone: 'Asia/Karachi', dc_capacity_kw: 5, tilt_deg: 28, azimuth_deg: 180 }
const calibration = {
  system_id: 's1', status: 'not_enough_data', readings_total: 0, sunny_days_used: 0, min_sunny_days_required: 5, good_confidence_days: 10,
  factor: null, implied_system_loss_pct: null, readings_vary_a_lot: false, clean_sunny_days: 0, dusty_sunny_days: 0,
  measured_dust_loss_pct: null, assumptions: [], limitations: [],
}
const renderPage = () =>
  renderWithProviders(
    <Routes>
      <Route path="/systems/:id" element={<SystemDetailPage />} />
    </Routes>,
    { route: '/systems/s1' },
  )

beforeEach(() => {
  getSystem.mockReset()
  listReadings.mockReset()
  getCalibration.mockReset()
})

describe('SystemDetailPage', () => {
  it('shows accuracy, real readings and the estimate form for one system', async () => {
    getSystem.mockResolvedValue(system)
    listReadings.mockResolvedValue([])
    getCalibration.mockResolvedValue(calibration)
    renderPage()
    expect(await screen.findByRole('heading', { name: 'Home roof' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'How accurate is the estimate for your system?' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Your real readings' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Estimate the power for a day' })).toBeInTheDocument()
    expect(await screen.findByText(/No readings yet/)).toBeInTheDocument()
  })

  it('says "not found" for a system that is missing or not yours', async () => {
    getSystem.mockRejectedValue(new ApiError(404, 'Solar system not found'))
    renderPage()
    expect(await screen.findByRole('alert')).toHaveTextContent('was not found')
  })
})
