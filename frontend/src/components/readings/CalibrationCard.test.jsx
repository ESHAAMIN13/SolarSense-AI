import { screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { getCalibration } from '../../api/solarSystems'
import { renderWithProviders } from '../../test/utils'
import CalibrationCard from './CalibrationCard'

vi.mock('../../api/solarSystems', () => ({ getCalibration: vi.fn(), listReadings: vi.fn(), saveReading: vi.fn(), deleteReading: vi.fn() }))

const base = {
  system_id: 's1', status: 'ok', readings_total: 14, sunny_days_used: 12, min_sunny_days_required: 5, good_confidence_days: 10,
  factor: 0.86, implied_system_loss_pct: 14, ratio_min: 0.8, ratio_max: 0.92, readings_vary_a_lot: false,
  clean_sunny_days: 0, dusty_sunny_days: 0, measured_dust_loss_pct: null,
  assumptions: ['Only days you marked as sunny are used.'], limitations: ['A few days are a rough guide.'],
}
const show = async (over) => {
  getCalibration.mockResolvedValue({ ...base, ...over })
  renderWithProviders(<CalibrationCard systemId="s1" />)
}

beforeEach(() => {
  getCalibration.mockReset()
})

describe('CalibrationCard', () => {
  it('asks for more sunny days and shows the count when there is not enough data', async () => {
    await show({ status: 'not_enough_data', sunny_days_used: 3, factor: null, implied_system_loss_pct: null })
    expect(await screen.findByText(/Add readings for at least/)).toHaveTextContent('5 sunny days')
    expect(screen.getByText('3')).toBeInTheDocument()
    expect(screen.queryByText('86%')).not.toBeInTheDocument()
  })

  it('shows the result as a percentage when there is enough data', async () => {
    await show({})
    expect(await screen.findByText('86%')).toBeInTheDocument()
    expect(screen.getByText(/roughly 14% is lost/)).toBeInTheDocument()
    expect(screen.queryByText(/rough result/)).not.toBeInTheDocument()
  })

  it('warns that a result from few days is rough', async () => {
    await show({ status: 'low_confidence', sunny_days_used: 6 })
    expect(await screen.findByText(/This is a rough result/)).toBeInTheDocument()
  })

  it('warns when the readings differ a lot', async () => {
    await show({ readings_vary_a_lot: true })
    expect(await screen.findByRole('alert')).toHaveTextContent('differ a lot')
  })

  it('tells how many clean and dusty days are still needed for the dust figure', async () => {
    await show({ clean_sunny_days: 2, dusty_sunny_days: 1 })
    expect(await screen.findByText(/You have 2 clean and 1 dusty/)).toBeInTheDocument()
  })

  it('shows the measured dust effect', async () => {
    await show({ clean_sunny_days: 4, dusty_sunny_days: 4, measured_dust_loss_pct: 9.5 })
    expect(await screen.findByText('9.5% less')).toBeInTheDocument()
  })

  it('does not claim a dust effect when dusty days were not worse', async () => {
    await show({ clean_sunny_days: 4, dusty_sunny_days: 4, measured_dust_loss_pct: -2 })
    expect(await screen.findByText(/did not make less/)).toBeInTheDocument()
    expect(screen.queryByText(/less/, { selector: 'strong' })).not.toBeInTheDocument()
  })

  it('lists how it is worked out', async () => {
    await show({})
    expect(await screen.findByText('Only days you marked as sunny are used.')).toBeInTheDocument()
    expect(screen.getByText('A few days are a rough guide.')).toBeInTheDocument()
  })
})
