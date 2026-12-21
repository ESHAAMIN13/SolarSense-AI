import HourlyChart from '../charts/HourlyChart'

// Shows an estimate together with everything the user needs to judge how far to trust it.
export default function EstimateResult({ estimate }) {
  const showDust = estimate.inputs.soiling_loss_pct > 0
  return (
    <section aria-label="Estimate result" className="space-y-4 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <div className="flex flex-wrap items-center gap-2">
        <span className="rounded-full bg-amber-100 px-2.5 py-1 text-xs font-semibold text-amber-800">Estimate, not measured</span>
        {!estimate.calibrated && (
          <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700">Not calibrated to your system</span>
        )}
      </div>

      <div>
        <p className="text-sm text-slate-600">Estimated energy for {estimate.date}</p>
        <p className="text-3xl font-bold">{estimate.daily_energy_kwh} kWh</p>
        <p className="text-sm text-slate-600">Peak power about {estimate.peak_power_kw} kW</p>
      </div>

      {showDust && (
        <p className="rounded-lg bg-amber-50 px-3 py-2 text-sm text-amber-900">
          With clean panels the estimate would be {estimate.energy_if_clean_kwh} kWh, so the dust loss you entered costs about{' '}
          {estimate.estimated_dust_loss_kwh} kWh that day.
        </p>
      )}

      <HourlyChart hourly={estimate.hourly} />

      <div className="grid gap-4 text-sm text-slate-600 sm:grid-cols-2">
        <div>
          <p className="font-medium text-slate-800">What this estimate assumes</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {estimate.assumptions.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
        </div>
        <div>
          <p className="font-medium text-slate-800">Limits</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {estimate.limitations.map((l) => (
              <li key={l}>{l}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  )
}
