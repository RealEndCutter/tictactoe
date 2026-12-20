import { symbols } from '@/game/model'
import { Button } from '@/components/ui/button'
import { GameList } from './GameList'
import { gameLabels, players } from './gameLabels'
import { useHistory, useRooms } from './queries'

export function Rooms({ join }: { join: (id: string) => void }) {
  const list = useRooms()

  return (
    <GameList title="Доступные игры" list={list}>
      {list.rows.map((room) => (
        <li key={room.id} className="room-row">
          <strong>{room.creator_login}</strong>
          <span
            className={`room-sign ${room.available_sign === 1 ? 'btn-x' : 'btn-o'}`}
            aria-label={room.available_sign === 1 ? 'Свободный знак: крестик' : 'Свободный знак: нолик'}
          >
            {symbols[room.available_sign]}
          </span>
          <Button variant="primary" onClick={() => join(room.id)}>
            Войти
          </Button>
        </li>
      ))}
    </GameList>
  )
}

export function History() {
  const list = useHistory()

  return (
    <GameList title="Сыгранные игры" list={list}>
      {list.rows.map((game) => (
        <li key={game.game_id} className="room-row">
          <strong>{players(game)}</strong>
          <span>{gameLabels[game.state]}</span>
        </li>
      ))}
    </GameList>
  )
}
