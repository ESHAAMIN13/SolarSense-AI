import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../../api/client'
import { saveReading } from '../../api/solarSystems'
import { renderWithProviders } from '../../test/utils'
import { shiftDay, todayISO } from '../../utils/dates'
import ReadingForm from './ReadingForm'

vi.mock('../../api/solarSystems', () => ({ saveReading: vi.fn(), listReadings: vi.fn(), getCalibration: vi.fn(), deleteReading: vi.fn() }))

beforeEach(() => {
  saveReading.mockReset()
})

describe('ReadingForm', () => {
  it('starts with yesterday and asks for the energy', () => {
    renderWithProviders(<ReadingForm systemId="s1" />)
    expect(screen.getByLabelText('Date')).toHaveValue(shiftDay(todayISO(), -1))
    expect(screen.getByLabelText('Sky that day')).toHaveValue('sunny')
  })

  it('does not send anything when the energy is missing', async () => {
    const user = userEvent.setup()
    renderWithProviders(<ReadingForm systemId="s1" />)
    await user.click(screen.getByRole('button', { name: 'Save reading' }))
    expect(await screen.findByText('Enter a number')).toBeInTheDocument()
    expect(saveReading).not.toHaveBeenCalled()
  })

  it('rejects a negative number', async () => {
    const user = userEvent.setup()
    renderWithProviders(<ReadingForm systemId="s1" />)
    await user.type(screen.getByLabelText('Energy made that day (kWh)'), '-4')
    await user.click(screen.getByRole('button', { name: 'Save reading' }))
    expect(await screen.findByText('Cannot be negative')).toBeInTheDocument()
    expect(saveReading).not.toHaveBeenCalled()
  })

  it('sends numbers, the chosen sky and panel state, then moves to the day before', async () => {
    saveReading.mockResolvedValue({})
    const user = userEvent.setup()
    renderWithProviders(<ReadingForm systemId="s1" />)
    const day = shiftDay(todayISO(), -1)
    await user.type(screen.getByLabelText('Energy made that day (kWh)'), '18.4')
    await user.selectOptions(screen.getByLabelText('Panels that day'), 'dusty')
    await user.type(screen.getByLabelText('Air temperature (°C, optional)'), '31')
    await user.click(screen.getByRole('button', { name: 'Save reading' }))

    await waitFor(() => expect(saveReading).toHaveBeenCalledTimes(1))
    expect(saveReading).toHaveBeenCalledWith('s1', day, {
      actual_kwh: 18.4, sky: 'sunny', panel_state: 'dusty', temp_air_c: 31, notes: null,
    })
    expect(await screen.findByRole('status')).toHaveTextContent(`Saved the reading for ${day}`)
    expect(screen.getByLabelText('Date')).toHaveValue(shiftDay(day, -1))
    expect(screen.getByLabelText('Energy made that day (kWh)')).toHaveValue(null)
    expect(screen.getByLabelText('Panels that day')).toHaveValue('dusty') // kept for the next day
  })

  it('shows the server message when the number is impossible', async () => {
    saveReading.mockRejectedValue(new ApiError(422, 'That is more energy than this system could make in a whole day. Check the number.'))
    const user = userEvent.setup()
    renderWithProviders(<ReadingForm systemId="s1" />)
    await user.type(screen.getByLabelText('Energy made that day (kWh)'), '500')
    await user.click(screen.getByRole('button', { name: 'Save reading' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('more energy than this system could make')
  })
})
