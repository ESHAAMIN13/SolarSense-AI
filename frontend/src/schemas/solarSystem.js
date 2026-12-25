import { z } from 'zod'

const num = (message = 'Enter a number') => z.number(message)

export const solarSystemSchema = z.object({
  name: z.string().trim().min(1, 'Give your system a name').max(100, 'Name is too long'),
  latitude: num().min(-90, 'Between -90 and 90').max(90, 'Between -90 and 90'),
  longitude: num().min(-180, 'Between -180 and 180').max(180, 'Between -180 and 180'),
  timezone: z.string().trim().min(1, 'Enter a timezone, for example Asia/Karachi').max(64),
  dc_capacity_kw: num().positive('Must be more than 0').max(10000, 'Too large'),
  tilt_deg: num().min(0, 'Between 0 and 90').max(90, 'Between 0 and 90'),
  azimuth_deg: num().min(0, 'Between 0 and 360').max(360, 'Between 0 and 360'),
  panel_count: z.number().int('Whole number').min(1, 'At least 1').max(100000).optional(),
})

export const estimateSchema = z.object({
  date: z.string().min(1, 'Choose a date'),
  cloud_cover_pct: num().min(0, 'Between 0 and 100').max(100, 'Between 0 and 100'),
  temp_air_c: num().min(-40, 'Between -40 and 60').max(60, 'Between -40 and 60'),
  wind_ms: num().min(0, 'Between 0 and 30').max(30, 'Between 0 and 30'),
  soiling_loss_pct: num().min(0, 'Between 0 and 80').max(80, 'Between 0 and 80'),
  system_losses_pct: num().min(0, 'Between 0 and 60').max(60, 'Between 0 and 60'),
})

export const readingSchema = z.object({
  date: z.string().min(1, 'Choose a date'),
  actual_kwh: z.number('Enter a number').min(0, 'Cannot be negative').max(100000, 'Too large'),
  sky: z.enum(['sunny', 'partly', 'cloudy'], 'Choose the sky'),
  panel_state: z.enum(['clean', 'dusty', 'unknown']),
  temp_air_c: z.number().min(-40, 'Between -40 and 60').max(60, 'Between -40 and 60').optional(),
  notes: z.string().max(300, 'At most 300 characters').optional(),
})
