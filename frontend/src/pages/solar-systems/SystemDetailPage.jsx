import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ApiError } from '../../api/client'
import Alert from '../../components/common/Alert'
import Button from '../../components/common/Button'
import EstimateForm from '../../components/dashboard/EstimateForm'
import CalibrationCard from '../../components/readings/CalibrationCard'
import ReadingForm from '../../components/readings/ReadingForm'
import ReadingsList from '../../components/readings/ReadingsList'
import { useDeleteSystem, useSolarSystem } from '../../hooks/useSolarSystems'

export default function SystemDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { data: system, isPending, error } = useSolarSystem(id)
  const remove = useDeleteSystem()
  const [confirming, setConfirming] = useState(false)

  if (isPending) return <p role="status" className="text-sm text-slate-500">Loading…</p>

  if (error) {
    const notFound = error instanceof ApiError && error.status === 404
    return (
      <div className="space-y-3">
        <Alert>{notFound ? 'This solar system was not found.' : 'We could not load this system. Please try again.'}</Alert>
        <Link to="/" className="text-sm font-medium text-amber-600 hover:underline">
          Back to your systems
        </Link>
      </div>
    )
  }

  const onDelete = async () => {
    await remove.mutateAsync(id)
    navigate('/', { replace: true })
  }

  return (
    <div className="space-y-6">
      <Link to="/" className="text-sm font-medium text-amber-600 hover:underline">
        ← All systems
      </Link>

      <section className="rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-xl font-semibold">{system.name}</h1>
            <p className="mt-1 text-sm text-slate-600">
              {system.dc_capacity_kw} kW{system.panel_count ? ` · ${system.panel_count} panels` : ''} · tilt {system.tilt_deg}° · facing{' '}
              {system.azimuth_deg}°
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {system.latitude}, {system.longitude} · {system.timezone}
            </p>
          </div>
          {!confirming ? (
            <Button variant="secondary" onClick={() => setConfirming(true)}>
              Delete
            </Button>
          ) : (
            <div className="flex gap-2">
              <Button onClick={onDelete} loading={remove.isPending}>
                Yes, delete
              </Button>
              <Button variant="secondary" onClick={() => setConfirming(false)}>
                Keep
              </Button>
            </div>
          )}
        </div>
        {remove.isError && <div className="mt-3"><Alert>Could not delete this system. Please try again.</Alert></div>}
      </section>

      <section className="space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <h2 className="text-lg font-semibold">How accurate is the estimate for your system?</h2>
        <CalibrationCard systemId={system.id} />
      </section>

      <section className="space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
        <div>
          <h2 className="text-lg font-semibold">Your real readings</h2>
          <p className="mt-1 text-sm text-slate-600">
            Add the energy your inverter made each day. The more days you add, the better the app learns your system and how much dust costs you.
          </p>
        </div>
        <ReadingForm systemId={system.id} />
        <ReadingsList systemId={system.id} />
      </section>

      <EstimateForm systemId={system.id} />
    </div>
  )
}
