export type Sign = 1 | 2
export type Board = (0 | Sign)[][]
export type Mode = 'computer' | 'human'
export type State = 'waiting' | 'x_step' | 'o_step' | 'x_won' | 'o_won' | 'draw'

export interface Game {
  id: string
  player_x: string | null
  player_o: string | null
  board: Board
  result: State
  state?: State
}

export type Start = { action: 'create'; mode: Mode; sign: Sign } | { action: 'join' | 'resume'; id: string }

export const symbols = ['', 'X', 'O']
export const emptyBoard: Board = [
  [0, 0, 0],
  [0, 0, 0],
  [0, 0, 0],
]

const computerId = '00000000-0000-0000-0000-000000000000'

const lines = [
  [0, 1, 2],
  [3, 4, 5],
  [6, 7, 8],
  [0, 3, 6],
  [1, 4, 7],
  [2, 5, 8],
  [0, 4, 8],
  [2, 4, 6],
]

export function winningCells(board: Board) {
  const cells = board.flat()

  return lines.filter(([a, b, c]) => cells[a] && cells[a] === cells[b] && cells[b] === cells[c]).flat()
}

function gameStatus(state: State, sign: Sign, mode: Mode, turn: boolean) {
  if (state === 'waiting') return { status: 'Ожидаем второго игрока…', kind: 'thinking' }
  if (state === 'draw') return { status: 'Ничья', kind: 'draw' }

  if (turn) return { status: 'Твой ход!', kind: 'turn' }

  if (state === 'x_step' || state === 'o_step') {
    return { status: 'Ход соперника…', kind: 'thinking' }
  }

  const won = state === (sign === 1 ? 'x_won' : 'o_won')

  if (won) return { status: 'Вы победили!', kind: 'user' }

  const status = mode === 'human' ? 'Победил соперник' : 'Победил компьютер'

  return { status, kind: 'computer' }
}

export function describeGame(game: Game, userId: string) {
  const state = game.state ?? game.result
  const mode: Mode = [game.player_x, game.player_o].includes(computerId) ? 'computer' : 'human'
  const sign: Sign = game.player_x === userId ? 1 : 2
  const finished = ['x_won', 'o_won', 'draw'].includes(state)
  const turn = state === (sign === 1 ? 'x_step' : 'o_step')
  const { status, kind } = gameStatus(state, sign, mode, turn)

  return { mode, sign, turn, finished, status, kind }
}
