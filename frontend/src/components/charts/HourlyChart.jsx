// Simple bar chart of estimated power per hour (plain SVG, no extra library).
export default function HourlyChart({ hourly }) {
  const width = 600
  const height = 180
  const left = 36
  const bottom = 22
  const max = Math.max(0.1, ...hourly.map((h) => h.ac_power_kw))
  const barWidth = (width - left) / hourly.length
  const summary = `Estimated power by hour, peak ${max} kW`

  return (
    <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={summary} className="w-full">
      <title>{summary}</title>
      <line x1={left} y1={height - bottom} x2={width} y2={height - bottom} stroke="#cbd5e1" />
      <text x={0} y={12} fontSize="10" fill="#64748b">{max.toFixed(1)} kW</text>
      {hourly.map((h, i) => {
        const barHeight = (h.ac_power_kw / max) * (height - bottom - 16)
        const x = left + i * barWidth
        return (
          <g key={h.hour_local}>
            <rect x={x + 2} y={height - bottom - barHeight} width={barWidth - 4} height={barHeight} rx="2" fill="#f59e0b">
              <title>{`${h.hour_local}: ${h.ac_power_kw} kW`}</title>
            </rect>
            {i % 3 === 0 && (
              <text x={x + barWidth / 2} y={height - 6} fontSize="10" textAnchor="middle" fill="#64748b">
                {h.hour_local.slice(0, 2)}
              </text>
            )}
          </g>
        )
      })}
    </svg>
  )
}
