import { api } from '@/api/client'
import { post } from '@/api/http'
import type { Board, Game, Start } from './model'

export function startGame(start: Start, signal: AbortSignal) {
  switch (start.action) {
    case 'create':
      return api<Game>('game', { ...post({ mode: start.mode, sign: start.sign }), signal })
    case 'join':
      return api<Game>(`game/${start.id}/join`, { method: 'POST', signal })
    case 'resume':
      return readGame(start.id, signal)
  }
}

export function readGame(id: string, signal: AbortSignal) {
  return api<Game>(`game/${id}`, { signal })
}

export function sendMove(id: string, board: Board, signal: AbortSignal) {
  return api<Game>(`game/${id}`, { ...post({ board }), signal })
}
