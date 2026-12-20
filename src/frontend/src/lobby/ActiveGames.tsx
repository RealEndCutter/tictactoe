import { useRef, useState } from 'react'
import { HttpError } from '@/api/http'
import { ConfirmDialog } from '@/components/ConfirmDialog'
import { Button } from '@/components/ui/button'
import { GameList } from './GameList'
import { gameLabels, players } from './gameLabels'
import { finishGame, useActiveGames, type GameRow } from './queries'

export function ActiveGames({ open }: { open: (id: string) => void }) {
  const list = useActiveGames()

  const confirmation = useRef<HTMLDialogElement>(null)
  const selectedGame = useRef<GameRow | null>(null)

  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  function requestRemoval(game: GameRow) {
    if (game.state === 'waiting') return remove(game)

    selectedGame.current = game
    confirmation.current?.showModal()
  }

  async function remove(game: GameRow) {
    const waiting = game.state === 'waiting'

    setBusy(true)
    setError('')

    try {
      await finishGame(game.game_id, waiting)
    } catch (e) {
      if (!(e instanceof HttpError)) {
        setError('Не удалось связаться с сервером.')
      } else if (e.status !== 404) {
        setError(waiting ? 'Не удалось удалить комнату.' : 'Не удалось завершить игру.')
      }
    } finally {
      await list.reload()
      setBusy(false)
    }
  }

  return (
    <>
      <ConfirmDialog
        ref={confirmation}
        question="Вы действительно хотите сдаться?"
        description="Сопернику будет засчитана победа."
        onConfirm={() => {
          if (selectedGame.current) void remove(selectedGame.current)
        }}
      />

      <GameList title="Мои партии" list={list} error={error} onRefresh={() => setError('')}>
        {list.rows.map((game) => (
          <li key={game.game_id} className="room-row">
            <div className="active-game-info">
              <strong>{players(game)}</strong>
              <small>{gameLabels[game.state]}</small>
            </div>

            <Button disabled={busy} onClick={() => open(game.game_id)}>
              Открыть
            </Button>

            <Button
              variant="danger"
              disabled={busy}
              aria-haspopup={game.state === 'waiting' ? undefined : 'dialog'}
              onClick={() => requestRemoval(game)}
            >
              {game.state === 'waiting' ? 'Удалить' : 'Сдаться'}
            </Button>
          </li>
        ))}
      </GameList>
    </>
  )
}
