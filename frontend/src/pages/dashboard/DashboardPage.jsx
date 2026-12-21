import { useState } from 'react'
import { Link } from 'react-router-dom'
import Alert from '../../components/common/Alert'
import Button from '../../components/common/Button'
import SystemForm from '../../components/dashboard/SystemForm'
import { useSolarSystems } from '../../hooks/useSolarSystems'

export default function DashboardPage() {
  const { data: systems, isPending, isError } = useSolarSystems()
  const [adding, setAdding] = useState(false)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Your solar systems</h1>
        {!adding && <Button onClick={() => setAdding(true)}>Add solar system</Button>}
      </div>

      {adding && <SystemForm onCancel={() => setAdding(false)} />}

      {isPending && <p role="status" className="text-sm text-slate-500">Loading your systems…</p>}
      {isError && <Alert>We could not load your systems. Please refresh the page.</Alert>}

      {systems && systems.length === 0 && !adding && (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center">
          <p className="font-medium">No solar systems yet</p>
          <p className="mt-1 text-sm text-slate-600">Add your first system to see how much power it should make.</p>
        </div>
      )}

      {systems && systems.length > 0 && (
        <ul className="grid gap-4 sm:grid-cols-2">
          {systems.map((system) => (
            <li key={system.id}>
              <Link
                to={`/systems/${system.id}`}
                className="block rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200 transition hover:ring-amber-400"
              >
                <p className="font-semibold">{system.name}</p>
                <p className="mt-1 text-sm text-slate-600">
                  {system.dc_capacity_kw} kW · tilt {system.tilt_deg}° · facing {system.azimuth_deg}°
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  {system.latitude}, {system.longitude} · {system.timezone}
                </p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
