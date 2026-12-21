import { zodResolver } from '@hookform/resolvers/zod'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { ApiError } from '../../api/client'
import { useEstimate } from '../../hooks/useSolarSystems'
import { estimateSchema } from '../../schemas/solarSystem'
import Alert from '../common/Alert'
import Button from '../common/Button'
import TextField from '../common/TextField'
import EstimateResult from './EstimateResult'

const today = () => new Date().toLocaleDateString('en-CA') // YYYY-MM-DD in the user's own day
const asNumber = { valueAsNumber: true }

export default function EstimateForm({ systemId }) {
  const estimate = useEstimate()
  const [serverError, setServerError] = useState('')
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(estimateSchema),
    defaultValues: { date: today(), cloud_cover_pct: 0, temp_air_c: 25, wind_ms: 2, soiling_loss_pct: 0, system_losses_pct: 14 },
  })

  const onSubmit = async (params) => {
    setServerError('')
    try {
      await estimate.mutateAsync({ id: systemId, params })
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : 'Could not reach the server. Please try again.')
    }
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <div>
          <h2 className="text-lg font-semibold">Estimate the power for a day</h2>
          <p className="mt-1 text-sm text-slate-600">
            Live weather is not connected yet, so you tell the estimate what the day looks like. Try 0% clouds for a clear day.
          </p>
        </div>
        <Alert>{serverError}</Alert>
        <div className="grid gap-4 sm:grid-cols-3">
          <TextField label="Date" type="date" error={errors.date?.message} {...register('date')} />
          <TextField label="Cloud cover (%)" type="number" step="any" error={errors.cloud_cover_pct?.message} {...register('cloud_cover_pct', asNumber)} />
          <TextField label="Air temperature (°C)" type="number" step="any" error={errors.temp_air_c?.message} {...register('temp_air_c', asNumber)} />
          <TextField label="Wind (m/s)" type="number" step="any" error={errors.wind_ms?.message} {...register('wind_ms', asNumber)} />
          <TextField label="Dust loss (%)" type="number" step="any" hint="How much power dust may be costing. Your guess" error={errors.soiling_loss_pct?.message} {...register('soiling_loss_pct', asNumber)} />
          <TextField label="Other system losses (%)" type="number" step="any" hint="Wiring, inverter, shade. 14 is a typical start" error={errors.system_losses_pct?.message} {...register('system_losses_pct', asNumber)} />
        </div>
        <Button type="submit" loading={estimate.isPending}>
          Calculate estimate
        </Button>
      </form>

      {estimate.data && <EstimateResult estimate={estimate.data} />}
    </div>
  )
}
