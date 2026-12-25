import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../../api/client'
import { deleteReading, listReadings } from '../../api/solarSystems'
import { renderWithProviders } from '../../test/utils'
import ReadingsList from './ReadingsList'

vi.mock('../../api/solarSystems', () => ({ listReadings: vi.fn(), deleteReading: vi.fn(), getCalibration: vi.fn(), saveReading: vi.fn() }))

const row = (over = {}) => ({ date: '2026-12-20', actual_kwh: 18.4, sky: 'sunny', panel_state: 'dusty', temp_air_c: 31, notes: null, ...over })

beforeEach(() => {
  listReadings.mockReset()
  deleteReading.mockReset()
})

describe('ReadingsList', () => {
  it('explains what to do when there are no readings', async () => {
    listReadings.mockResolvedValue([])
    renderWithProviders(<ReadingsList systemId="s1" />)
    expect(await screen.findByText(/No readings yet/)).toBeInTheDocument()
  })

  it('shows every reading in a table', async () => {
    listReadings.mockResolvedValue([row(), row({ date: '2026-12-19', actual_kwh: 12.1, sky: 'cloudy', panel_state: 'clean', temp_air_c: null })])
    renderWithProviders(<ReadingsList systemId="s1" />)
    expect(await screen.findByText('2026-12-20')).toBeInTheDocument()
    expect(screen.getByText('18.4')).toBeInTheDocument()
    expect(screen.getByText('31 °C')).toBeInTheDocument()
    expect(screen.getByText('Cloudy')).toBeInTheDocument()
    expect(screen.getAllByRole('row')).toHaveLength(3) // header + 2
  })

  it('deletes the chosen day', async () => {
    listReadings.mockResolvedValue([row()])
    deleteReading.mockResolvedValue(null)
    const user = userEvent.setup()
    renderWithProviders(<ReadingsList systemId="s1" />)
    await user.click(await screen.findByRole('button', { name: 'Delete reading for 2026-12-20' }))
    await waitFor(() => expect(deleteReading).toHaveBeenCalledWith('s1', '2026-12-20'))
  })

  it('shows an error when the list cannot be loaded', async () => {
    listReadings.mockRejectedValue(new ApiError(500, 'Request failed (500)'))
    renderWithProviders(<ReadingsList systemId="s1" />)
    expect(await screen.findByRole('alert')).toHaveTextContent('could not load your readings')
  })
})
