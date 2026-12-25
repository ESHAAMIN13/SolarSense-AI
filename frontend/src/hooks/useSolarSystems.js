import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  createSystem,
  deleteReading,
  deleteSystem,
  getCalibration,
  getEstimate,
  getSystem,
  listReadings,
  listSystems,
  saveReading,
} from '../api/solarSystems'

export const useSolarSystems = () => useQuery({ queryKey: ['solar-systems'], queryFn: listSystems })

export const useSolarSystem = (id) => useQuery({ queryKey: ['solar-systems', id], queryFn: () => getSystem(id) })

export function useCreateSystem() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: createSystem,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['solar-systems'] }),
  })
}

export function useDeleteSystem() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: deleteSystem,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['solar-systems'] }),
  })
}

export const useEstimate = () => useMutation({ mutationFn: ({ id, params }) => getEstimate(id, params) })

export const useReadings = (id) => useQuery({ queryKey: ['readings', id], queryFn: () => listReadings(id) })

export const useCalibration = (id) => useQuery({ queryKey: ['calibration', id], queryFn: () => getCalibration(id) })

function refreshReadingData(queryClient, id) {
  queryClient.invalidateQueries({ queryKey: ['readings', id] })
  queryClient.invalidateQueries({ queryKey: ['calibration', id] })
}

export function useSaveReading(id) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ date, body }) => saveReading(id, date, body),
    onSuccess: () => refreshReadingData(queryClient, id),
  })
}

export function useDeleteReading(id) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (date) => deleteReading(id, date),
    onSuccess: () => refreshReadingData(queryClient, id),
  })
}
