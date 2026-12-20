import type { State } from '@/game/model'
import type { GameRow } from './queries'

export const gameLabels: Record<State, string> = {
  waiting: 'Ожидает соперника',
  x_step: 'Ход X',
  o_step: 'Ход O',
  x_won: 'Победа X',
  o_won: 'Победа O',
  draw: 'Ничья',
}

export function players(game: GameRow) {
  return `X: ${game.x_player_login ?? '—'} · O: ${game.o_player_login ?? '—'}`
}
