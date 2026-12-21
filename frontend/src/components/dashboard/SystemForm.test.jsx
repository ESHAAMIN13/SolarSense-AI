import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError } from '../../api/client'
import { createSystem } from '../../api/solarSystems'
import { renderWithProviders } from '../../test/utils'
import SystemForm from './SystemForm'

vi.mock('../../api/solarSystems', () => ({ createSystem: vi.fn(), listSystems: vi.fn() }))

beforeEach(() => {
  createSystem.mockReset()
})

async function fill(user, values) {
  for (const [label, value] of Object.entries(values)) {
    const field = screen.getByLabelText(label)
    await user.clear(field)
    if (value !== '') await user.type(field, value)
  }
}

describe('SystemForm', () => {
  it('shows a message for every missing field and sends nothing', async () => {
    const user = userEvent.setup()
    renderWithProviders(<SystemForm onCancel={() => {}} />)
    await user.click(screen.getByRole('button', { name: 'Save system' }))
    expect(await screen.findByText('Give your system a name')).toBeInTheDocument()
    expect(screen.getAllByText('Enter a number').length).toBeGreaterThanOrEqual(3)
    expect(createSystem).not.toHaveBeenCalled()
  })

  it('sends numbers (not text) to the server', async () => {
    createSystem.mockResolvedValue({ id: 'new1' })
    const user = userEvent.setup()
    renderWithProviders(<SystemForm onCancel={() => {}} />)
    await fill(user, {
      Name: 'Home roof', Latitude: '28.42', Longitude: '70.30', Timezone: 'Asia/Karachi',
      'Panel capacity (kW)': '5.5', 'Tilt (degrees)': '28', 'Facing (degrees)': '180',
    })
    await user.click(screen.getByRole('button', { name: 'Save system' }))
    await waitFor(() => expect(createSystem).toHaveBeenCalledTimes(1))
    expect(createSystem.mock.calls[0][0]).toEqual({
      name: 'Home roof', latitude: 28.42, longitude: 70.3, timezone: 'Asia/Karachi',
      dc_capacity_kw: 5.5, tilt_deg: 28, azimuth_deg: 180,
    })
  })

  it('shows the server message when saving fails', async () => {
    createSystem.mockRejectedValue(new ApiError(409, 'Limit of 50 solar systems reached'))
    const user = userEvent.setup()
    renderWithProviders(<SystemForm onCancel={() => {}} />)
    await fill(user, {
      Name: 'Home roof', Latitude: '28.42', Longitude: '70.30', Timezone: 'Asia/Karachi',
      'Panel capacity (kW)': '5', 'Tilt (degrees)': '28', 'Facing (degrees)': '180',
    })
    await user.click(screen.getByRole('button', { name: 'Save system' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Limit of 50 solar systems reached')
  })

  it('cancel calls onCancel', async () => {
    const onCancel = vi.fn()
    const user = userEvent.setup()
    renderWithProviders(<SystemForm onCancel={onCancel} />)
    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    expect(onCancel).toHaveBeenCalled()
  })
})
