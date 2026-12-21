import { zodResolver } from '@hookform/resolvers/zod'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { useNavigate } from 'react-router-dom'
import { ApiError } from '../../api/client'
import { useCreateSystem } from '../../hooks/useSolarSystems'
import { solarSystemSchema } from '../../schemas/solarSystem'
import Alert from '../common/Alert'
import Button from '../common/Button'
import TextField from '../common/TextField'

const browserTimezone = () => Intl.DateTimeFormat().resolvedOptions().timeZone || ''
const asNumber = { valueAsNumber: true }
const optionalNumber = { setValueAs: (v) => (v === '' || v == null ? undefined : Number(v)) }

export default function SystemForm({ onCancel }) {
  const navigate = useNavigate()
  const createSystem = useCreateSystem()
  const [serverError, setServerError] = useState('')
  const [locationNote, setLocationNote] = useState('')
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(solarSystemSchema),
    defaultValues: { name: '', timezone: browserTimezone(), azimuth_deg: 180 },
  })

  const onSubmit = async (values) => {
    setServerError('')
    try {
      const created = await createSystem.mutateAsync(values)
      navigate(`/systems/${created.id}`)
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : 'Could not reach the server. Please try again.')
    }
  }

  const useMyLocation = () => {
    if (!navigator.geolocation) {
      setLocationNote('Your browser cannot share its location. Please type the coordinates.')
      return
    }
    setLocationNote('Asking your browser for the location…')
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setValue('latitude', Number(pos.coords.latitude.toFixed(4)), { shouldValidate: true })
        setValue('longitude', Number(pos.coords.longitude.toFixed(4)), { shouldValidate: true })
        setLocationNote('Location filled in. It is only used for this system.')
      },
      () => setLocationNote('Location was not shared. Please type the coordinates.'),
    )
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <h2 className="text-lg font-semibold">Add a solar system</h2>
      <Alert>{serverError}</Alert>
      <TextField label="Name" placeholder="Home roof" error={errors.name?.message} {...register('name')} />

      <div className="grid gap-4 sm:grid-cols-2">
        <TextField label="Latitude" type="number" step="any" inputMode="decimal" error={errors.latitude?.message} {...register('latitude', asNumber)} />
        <TextField label="Longitude" type="number" step="any" inputMode="decimal" error={errors.longitude?.message} {...register('longitude', asNumber)} />
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <Button type="button" variant="secondary" onClick={useMyLocation}>
          Use my current location
        </Button>
        {locationNote && <span className="text-xs text-slate-500">{locationNote}</span>}
      </div>

      <TextField label="Timezone" hint="For example Asia/Karachi" error={errors.timezone?.message} {...register('timezone')} />

      <div className="grid gap-4 sm:grid-cols-2">
        <TextField label="Panel capacity (kW)" type="number" step="any" inputMode="decimal" hint="Total DC rating, for example 10 panels x 550 W = 5.5 kW" error={errors.dc_capacity_kw?.message} {...register('dc_capacity_kw', asNumber)} />
        <TextField label="Number of panels (optional)" type="number" inputMode="numeric" error={errors.panel_count?.message} {...register('panel_count', optionalNumber)} />
        <TextField label="Tilt (degrees)" type="number" step="any" inputMode="decimal" hint="Angle from flat. A good guess is your latitude" error={errors.tilt_deg?.message} {...register('tilt_deg', asNumber)} />
        <TextField label="Facing (degrees)" type="number" step="any" inputMode="decimal" hint="180 = south, 90 = east, 270 = west" error={errors.azimuth_deg?.message} {...register('azimuth_deg', asNumber)} />
      </div>

      <div className="flex gap-3">
        <Button type="submit" loading={createSystem.isPending}>
          Save system
        </Button>
        <Button type="button" variant="secondary" onClick={onCancel}>
          Cancel
        </Button>
      </div>
    </form>
  )
}
