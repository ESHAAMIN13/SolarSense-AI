import { describe, expect, it } from 'vitest'
import { estimateSchema, solarSystemSchema } from './solarSystem'

const valid = { name: 'Home roof', latitude: 28.42, longitude: 70.3, timezone: 'Asia/Karachi', dc_capacity_kw: 5, tilt_deg: 28, azimuth_deg: 180 }
const messages = (schema, data) => (schema.safeParse(data).error?.issues ?? []).map((i) => i.message)

describe('solarSystemSchema', () => {
  it('accepts a normal system', () => {
    expect(solarSystemSchema.safeParse(valid).success).toBe(true)
    expect(solarSystemSchema.safeParse({ ...valid, panel_count: 10 }).success).toBe(true)
  })

  it.each([
    [{ latitude: 95 }, 'Between -90 and 90'],
    [{ longitude: -181 }, 'Between -180 and 180'],
    [{ dc_capacity_kw: 0 }, 'Must be more than 0'],
    [{ tilt_deg: 100 }, 'Between 0 and 90'],
    [{ azimuth_deg: 361 }, 'Between 0 and 360'],
    [{ name: '   ' }, 'Give your system a name'],
    [{ panel_count: 2.5 }, 'Whole number'],
  ])('rejects %j', (change, message) => {
    expect(messages(solarSystemSchema, { ...valid, ...change })).toContain(message)
  })

  it('says "Enter a number" for an empty number field (NaN)', () => {
    expect(messages(solarSystemSchema, { ...valid, latitude: NaN })).toContain('Enter a number')
  })
})

describe('estimateSchema', () => {
  const ok = { date: '2026-12-21', cloud_cover_pct: 0, temp_air_c: 25, wind_ms: 2, soiling_loss_pct: 0, system_losses_pct: 14 }
  it('accepts the defaults', () => expect(estimateSchema.safeParse(ok).success).toBe(true))
  it.each([{ cloud_cover_pct: 120 }, { temp_air_c: 99 }, { wind_ms: -1 }, { soiling_loss_pct: 90 }, { system_losses_pct: 70 }, { date: '' }])(
    'rejects %j',
    (change) => expect(estimateSchema.safeParse({ ...ok, ...change }).success).toBe(false),
  )
})
