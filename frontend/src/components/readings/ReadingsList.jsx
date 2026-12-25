import { useDeleteReading, useReadings } from '../../hooks/useSolarSystems'
import Alert from '../common/Alert'
import Button from '../common/Button'

const SKY = { sunny: 'Sunny', partly: 'Partly cloudy', cloudy: 'Cloudy' }
const PANELS = { clean: 'Clean', dusty: 'Dusty', unknown: '' }

export default function ReadingsList({ systemId }) {
  const { data: readings, isPending, isError } = useReadings(systemId)
  const remove = useDeleteReading(systemId)

  if (isPending) return <p role="status" className="text-sm text-slate-500">Loading your readings…</p>
  if (isError) return <Alert>We could not load your readings. Please refresh the page.</Alert>
  if (readings.length === 0) return <p className="text-sm text-slate-600">No readings yet. Add the energy your inverter showed for a day.</p>

  return (
    <div className="space-y-2">
      {remove.isError && <Alert>Could not delete that reading. Please try again.</Alert>}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase text-slate-500">
            <tr>
              <th className="py-2 pr-4 font-medium">Date</th>
              <th className="py-2 pr-4 font-medium">kWh</th>
              <th className="py-2 pr-4 font-medium">Sky</th>
              <th className="py-2 pr-4 font-medium">Panels</th>
              <th className="py-2 pr-4 font-medium">Temp</th>
              <th className="py-2 font-medium"><span className="sr-only">Actions</span></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {readings.map((r) => (
              <tr key={r.date}>
                <td className="py-2 pr-4">{r.date}</td>
                <td className="py-2 pr-4 font-medium">{r.actual_kwh}</td>
                <td className="py-2 pr-4">{SKY[r.sky]}</td>
                <td className="py-2 pr-4">{PANELS[r.panel_state]}</td>
                <td className="py-2 pr-4">{r.temp_air_c != null ? `${r.temp_air_c} °C` : ''}</td>
                <td className="py-2 text-right">
                  <Button variant="secondary" aria-label={`Delete reading for ${r.date}`} disabled={remove.isPending} onClick={() => remove.mutate(r.date)}>
                    Delete
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
