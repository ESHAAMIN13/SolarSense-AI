import { describe, expect, it } from 'vitest'
import { shiftDay, todayISO } from './dates'

describe('shiftDay', () => {
  it.each([
    ['2026-12-21', -1, '2026-12-20'],
    ['2026-12-01', -1, '2026-11-30'],
    ['2026-01-01', -1, '2025-12-31'],
    ['2028-03-01', -1, '2028-02-29'], // leap year
    ['2026-12-31', 1, '2027-01-01'],
    ['2026-12-21', 0, '2026-12-21'],
  ])('%s shifted by %i is %s', (iso, days, expected) => {
    expect(shiftDay(iso, days)).toBe(expected)
  })
})

describe('todayISO', () => {
  it('looks like YYYY-MM-DD', () => {
    expect(todayISO()).toMatch(/^\d{4}-\d{2}-\d{2}$/)
  })
})
