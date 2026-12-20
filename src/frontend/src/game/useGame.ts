import { useCallback, useEffect, useRef, useState } from 'react'
import { HttpError } from '@/api/http'
import { readGame, sendMove, startGame } from './api'
import { describeGame, emptyBoard, type Board, type Game, type Mode, type Start } from './model'
import { useGameSocket } from './useGameSocket'

const loading = {
  create: 'Создаём игру…',
  join: 'Присоединяемся к игре…',
  resume: 'Загружаем игру…',
}

function moveCount(game: Game) {
  return game.board.flat().filter(Boolean).length
}

export function useGame(userId: string) {
  const [game, setGame] = useState<Game | null>(null)
  const [preview, setPreview] = useState<Board | null>(null)
  const [pending, setPending] = useState('')
  const [error, setError] = useState('')
  const [sync, setSync] = useState(false)
  const [stopped, setStopped] = useState(false)
  const [retryMode, setRetryMode] = useState<Mode>()

  const action = useRef<AbortController | null>(null)
  const info = game && describeGame(game, userId)
  const watchId = info?.mode === 'human' && !info.finished && !stopped ? game?.id : undefined

  const applyGame = useCallback(
    (next: Game) => {
      // A delayed HTTP response must not undo a later move or resignation.
      setGame((current) => {
        if (!current || current.id !== next.id || describeGame(current, userId).finished) return current
        if (moveCount(current) > moveCount(next)) return current

        return next
      })

      setPreview(null)
      setError('')
      setSync(false)
    },
    [userId],
  )

  const connection = useGameSocket(watchId, applyGame)
  const canMove = !!info?.turn && !pending && !stopped && !sync && !connection

  function cancel() {
    action.current?.abort()
    setPreview(null)
    setGame(null)
    setStopped(false)
    setSync(false)
    setPending('')
    setError('')
    setRetryMode(undefined)
  }

  useEffect(() => () => action.current?.abort(), [])

  // Start mutations only from user events, never from a mount effect in StrictMode.
  async function start(options: Start) {
    cancel()

    const controller = new AbortController()
    action.current = controller
    setPending(loading[options.action])

    try {
      const data = await startGame(options, controller.signal)

      if (!controller.signal.aborted) setGame(data)
    } catch (e) {
      if (controller.signal.aborted) return

      setError(e instanceof HttpError ? e.message : 'Не удалось связаться с сервером.')

      if (options.action === 'create') setRetryMode(options.mode)
    } finally {
      if (!controller.signal.aborted) setPending('')
    }
  }

  useEffect(() => {
    if (!game || !sync || stopped || info?.finished) return

    const id = game.id
    const controller = new AbortController()
    const { signal } = controller
    let delay = 1_000
    let timer: number

    async function update() {
      if (signal.aborted) return

      try {
        const next = await readGame(id, signal)

        if (signal.aborted) return

        applyGame(next)
      } catch (e) {
        if (signal.aborted) return

        if (e instanceof HttpError && [403, 404].includes(e.status)) {
          setError(e.message)
          setStopped(true)
          return
        }

        setError('Не удалось обновить игру. Повторим запрос…')

        timer = window.setTimeout(update, delay)
        delay = Math.min(delay * 2, 15_000)
      }
    }

    void update()

    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [game, info?.finished, stopped, sync, applyGame])

  async function move(row: number, col: number) {
    if (!game || !info || !canMove || game.board[row][col]) return

    const controller = new AbortController()
    action.current = controller

    const board = game.board.map((line) => [...line])
    board[row][col] = info.sign

    setPreview(board)
    setPending(info.mode === 'computer' ? 'Компьютер думает…' : 'Отправляем ход…')
    setError('')

    try {
      const next = await sendMove(game.id, board, controller.signal)

      if (!controller.signal.aborted) applyGame(next)
    } catch (e) {
      if (controller.signal.aborted) return

      setPreview(null)
      setError(
        e instanceof HttpError ? `Ошибка: ${e.message}` : 'Ответ на ход потерян. Сверяем состояние игры…',
      )
      setSync(true)
    } finally {
      if (!controller.signal.aborted) setPending('')
    }
  }

  function displayStatus() {
    if (info?.finished) return info
    if (pending || connection) return { status: pending || connection, kind: 'thinking' }
    if (error) return { status: error, kind: 'error' }

    return info
  }

  const display = displayStatus()

  return {
    start,
    move,
    cancel,
    canMove,
    sign: info?.sign,
    board: preview ?? game?.board ?? emptyBoard,
    status: display?.status,
    kind: display?.kind,
    replay: info?.finished ? info.mode : retryMode,
  }
}
