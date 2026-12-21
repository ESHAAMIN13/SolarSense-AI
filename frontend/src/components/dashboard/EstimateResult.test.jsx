import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import EstimateResult from './EstimateResult'

const hourly = Array.from({ length: 24 }, (_, h) => ({
  hour_local: `${String(h).padStart(2, '0')}:00`,
  ghi_w_m2: 0,
  ac_power_kw: h >= 8 && h <= 16 ? 3 : 0,
}))
const base = {
  date: '2026-12-21', calibrated: false, daily_energy_kwh: 20.5, peak_power_kw: 3.28, energy_if_clean_kwh: 20.5,
  estimated_dust_loss_kwh: 0, hourly,
  inputs: { soiling_loss_pct: 0, system_losses_pct: 14 },
  assumptions: ['Sunlight comes from a clear-sky model.'], limitations: ['This is an estimate, not a measured value.'],
}

describe('EstimateResult', () => {
  it('always says it is an estimate and shows assumptions and limits', () => {
    render(<EstimateResult estimate={base} />)
    expect(screen.getByText('Estimate, not measured')).toBeInTheDocument()
    expect(screen.getByText('Not calibrated to your system')).toBeInTheDocument()
    expect(screen.getByText('20.5 kWh')).toBeInTheDocument()
    expect(screen.getByText('Sunlight comes from a clear-sky model.')).toBeInTheDocument()
    expect(screen.getByText('This is an estimate, not a measured value.')).toBeInTheDocument()
    expect(screen.getByRole('img', { name: /Estimated power by hour/ })).toBeInTheDocument()
  })

  it('shows the clean-panel comparison only when a dust loss was entered', () => {
    const { rerender } = render(<EstimateResult estimate={base} />)
    expect(screen.queryByText(/With clean panels/)).not.toBeInTheDocument()
    rerender(<EstimateResult estimate={{ ...base, daily_energy_kwh: 18.4, energy_if_clean_kwh: 20.5, estimated_dust_loss_kwh: 2.1, inputs: { soiling_loss_pct: 10, system_losses_pct: 14 } }} />)
    expect(screen.getByText(/With clean panels the estimate would be 20.5 kWh/)).toBeInTheDocument()
  })

  it('does not claim calibration when the estimate is calibrated', () => {
    render(<EstimateResult estimate={{ ...base, calibrated: true }} />)
    expect(screen.queryByText('Not calibrated to your system')).not.toBeInTheDocument()
  })
})
