import { zodResolver } from '@hookform/resolvers/zod'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { ApiError } from '../../api/client'
import { useSaveReading } from '../../hooks/useSolarSystems'
import { readingSchema } from '../../schemas/solarSystem'
import { shiftDay, todayISO } from '../../utils/dates'
import Alert from '../common/Alert'
import Button from '../common/Button'
import SelectField from '../common/SelectField'
import TextField from '../common/TextField'

const SKY = [
  { value: 'sunny', label: 'Sunny, clear all day' },
  { value: 'partly', label: 'Partly cloudy' },
  { value: 'cloudy', label: 'Cloudy or rainy' },
]
const PANELS = [
  { value: 'unknown', label: 'Not sure' },
  { value: 'clean', label: 'Clean (just cleaned)' },
  { value: 'dusty', label: 'Dusty' },
]
const asNumber = { valueAsNumber: true }
const optionalNumber = { setValueAs: (v) => (v === '' || v == null ? undefined : Number(v)) }

export default function ReadingForm({ systemId }) {
  const save = useSaveReading(systemId)
  const [serverError, setServerError] = useState('')
  const [savedDate, setSavedDate] = useState('')
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(readingSchema),
    defaultValues: { date: shiftDay(todayISO(), -1), sky: 'sunny', panel_state: 'unknown', notes: '' },
  })

  const onSubmit = async (values) => {
    setServerError('')
    setSavedDate('')
    const { date, ...body } = values
    try {
      await save.mutateAsync({ date, body: { ...body, notes: body.notes || null } })
      setSavedDate(date)
      // ready for the day before: you will usually type in several days in a row
      reset({ date: shiftDay(date, -1), actual_kwh: '', sky: values.sky, panel_state: values.panel_state, temp_air_c: '', notes: '' })
    } catch (error) {
      setServerError(error instanceof ApiError ? error.message : 'Could not reach the server. Please try again.')
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
      <Alert>{serverError}</Alert>
      {savedDate && (
        <p role="status" className="rounded-lg bg-green-50 px-3 py-2 text-sm text-green-800">
          Saved the reading for {savedDate}.
        </p>
      )}
      <div className="grid gap-4 sm:grid-cols-3">
        <TextField label="Date" type="date" max={todayISO()} error={errors.date?.message} {...register('date')} />
        <TextField label="Energy made that day (kWh)" type="number" step="any" inputMode="decimal" hint="From your inverter app or screen" error={errors.actual_kwh?.message} {...register('actual_kwh', asNumber)} />
        <SelectField label="Sky that day" options={SKY} error={errors.sky?.message} {...register('sky')} />
        <SelectField label="Panels that day" options={PANELS} error={errors.panel_state?.message} {...register('panel_state')} />
        <TextField label="Air temperature (°C, optional)" type="number" step="any" hint="Typical daytime temperature" error={errors.temp_air_c?.message} {...register('temp_air_c', optionalNumber)} />
        <TextField label="Note (optional)" error={errors.notes?.message} {...register('notes')} />
      </div>
      <Button type="submit" loading={save.isPending}>
        Save reading
      </Button>
    </form>
  )
}
