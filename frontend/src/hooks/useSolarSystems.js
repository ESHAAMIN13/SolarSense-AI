import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createSystem, deleteSystem, getEstimate, getSystem, listSystems } from '../api/solarSystems'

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
