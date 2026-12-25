import { useCalibration } from '../../hooks/useSolarSystems'
import Alert from '../common/Alert'

function Dust({ c }) {
  if (c.measured_dust_loss_pct == null) {
    return (
      <p className="text-sm text-slate-600">
        To measure what dust costs you, add at least 3 sunny days with clean panels and 3 sunny days with dusty panels. You have{' '}
        {c.clean_sunny_days} clean and {c.dusty_sunny_days} dusty.
      </p>
    )
  }
  if (c.measured_dust_loss_pct > 0) {
    return (
      <p className="rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900">
        On your dusty sunny days the system made about <strong>{c.measured_dust_loss_pct}% less</strong> than on your clean sunny days. This is
        your measured dust effect. It also contains any other difference between those days.
      </p>
    )
  }
  return (
    <p className="text-sm text-slate-600">
      Your dusty sunny days did not make less than your clean ones. Add more days: something else (a cloud you did not notice, a different
      temperature) may be hiding the dust effect.
    </p>
  )
}

export default function CalibrationCard({ systemId }) {
  const { data: c, isPending, isError } = useCalibration(systemId)

  if (isPending) return <p role="status" className="text-sm text-slate-500">Checking your readings…</p>
  if (isError) return <Alert>We could not check your readings. Please refresh the page.</Alert>

  return (
    <div className="space-y-4">
      {c.status === 'not_enough_data' ? (
        <p className="text-sm text-slate-700">
          Add readings for at least <strong>{c.min_sunny_days_required} sunny days</strong> to see how close the estimate is to your real
          system. You have <strong>{c.sunny_days_used}</strong> so far.
        </p>
      ) : (
        <>
          <div>
            <p className="text-sm text-slate-600">On sunny days your system makes about</p>
            <p className="text-3xl font-bold">{Math.round(c.factor * 100)}%</p>
            <p className="text-sm text-slate-600">
              of the ideal estimate, so roughly {Math.round(c.implied_system_loss_pct)}% is lost to wiring, inverter, heat, shade, dust and age.
              Based on {c.sunny_days_used} sunny days.
            </p>
          </div>
          {c.status === 'low_confidence' && (
            <p className="rounded-lg bg-slate-100 px-3 py-2 text-sm text-slate-700">
              This is a rough result. {c.good_confidence_days} or more sunny days make it more reliable.
            </p>
          )}
          {c.readings_vary_a_lot && (
            <Alert>
              Your readings differ a lot from day to day. Check that every day marked sunny was really clear, and that the kWh numbers are right.
            </Alert>
          )}
        </>
      )}

      <Dust c={c} />

      <details className="text-sm text-slate-600">
        <summary className="cursor-pointer font-medium text-slate-800">How this is worked out</summary>
        <ul className="mt-2 list-disc space-y-1 pl-5">
          {c.assumptions.map((a) => (
            <li key={a}>{a}</li>
          ))}
          {c.limitations.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
      </details>
    </div>
  )
}
