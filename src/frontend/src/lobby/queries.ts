import { useQuery } from '@tanstack/react-query'
import { api } from '@/api/client'
import type { Sign, State } from '@/game/model'

export interface GameRow {
  game_id: string
  x_player_login: string | null
  o_player_login: string | null
  state: State
}

export interface Room {
  id: string
  creator_login: string
  available_sign: Sign
}

export interface Leader {
  login: string
  win_ratio: number
}

function useList<T>(path: string, empty: string, failure: string, loading = 'Загружаем игры…') {
  const { data, isFetching, isError, refetch } = useQuery({
    queryKey: [path],
    queryFn: ({ signal }) => api<T[]>(path, { signal }),
  })

  const rows = data ?? []

  function listMessage() {
    if (isError) return failure
    if (isFetching) return loading

    return rows.length ? '' : empty
  }

  return { rows, message: listMessage(), isFetching, reload: refetch }
}

export function useActiveGames() {
  return useList<GameRow>('game/active', 'Незавершённых игр нет.', 'Не удалось загрузить игры.')
}

export function useRooms() {
  return useList<Room>('game/available', 'Свободных игр пока нет.', 'Не удалось загрузить игры.')
}

export function useHistory() {
  return useList<GameRow>('game/finished', 'Сыгранных игр пока нет.', 'Не удалось загрузить историю.')
}

export function useLeaderboard(count: number) {
  return useList<Leader>(
    `game/leaderboard?n=${count}`,
    'В таблице лидеров пока нет игроков.',
    'Не удалось загрузить таблицу лидеров.',
    'Загружаем таблицу лидеров…',
  )
}

export function finishGame(id: string, waiting: boolean) {
  return waiting ? api(`game/${id}`, { method: 'DELETE' }) : api(`game/${id}/resign`, { method: 'POST' })
}
