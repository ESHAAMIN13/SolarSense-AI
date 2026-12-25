// Dates are plain 'YYYY-MM-DD' strings (the user's own calendar day, no time zones involved).
const pad = (n) => String(n).padStart(2, '0')

export const todayISO = () => new Date().toLocaleDateString('en-CA')

export function shiftDay(iso, days) {
  const [y, m, d] = iso.split('-').map(Number)
  const date = new Date(y, m - 1, d + days)
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}
