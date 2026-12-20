import { useRef, useState } from 'react'
import { ArrowUpRight, Bot, History, LogIn, LogOut, SquarePlus, Trophy } from 'lucide-react'
import { logout } from '@/auth/api'
import { Button } from '@/components/ui/button'
import { ConfirmDialog } from '@/components/ConfirmDialog'
import { Window } from '@/components/Window'
import { HttpError } from '@/api/http'
import { ActiveGames } from './ActiveGames'

export type MenuOption = 'human' | 'computer' | 'rooms' | 'history' | 'leaders'

interface MenuProps {
  login: string
  choose: (option: MenuOption) => void
  resume: (id: string) => void
}

export function Menu({ login, choose, resume }: MenuProps) {
  const confirmation = useRef<HTMLDialogElement>(null)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')

  async function exit() {
    setBusy(true)
    setMessage('')

    try {
      await logout()
    } catch (e) {
      setMessage(
        e instanceof HttpError
          ? 'Не удалось завершить сеанс. Попробуйте ещё раз.'
          : 'Не удалось связаться с сервером. Попробуйте выйти ещё раз.',
      )
      setBusy(false)
    }
  }

  const exitButton = (
    <Button
      variant="ghost"
      aria-haspopup="dialog"
      onClick={() => confirmation.current?.showModal()}
      disabled={busy}
    >
      <LogOut size={16} aria-hidden="true" />
      Выйти
    </Button>
  )

  return (
    <Window title={login} action={exitButton}>
      <ConfirmDialog ref={confirmation} question="Вы действительно хотите выйти?" onConfirm={exit} />

      <div className="start-menu" inert={busy}>
        <div className="mode-grid">
          <Button variant="primary" className="mode-button" onClick={() => choose('human')}>
            <SquarePlus aria-hidden="true" />
            <ArrowUpRight aria-hidden="true" />
            <span>Создать игру</span>
          </Button>

          <Button className="mode-button" onClick={() => choose('rooms')}>
            <LogIn aria-hidden="true" />
            <ArrowUpRight aria-hidden="true" />
            <span>Присоединиться к игре</span>
          </Button>

          <Button className="mode-button" onClick={() => choose('computer')}>
            <Bot aria-hidden="true" />
            <ArrowUpRight aria-hidden="true" />
            <span>Играть с компьютером</span>
          </Button>
        </div>

        <ActiveGames open={resume} />

        <div className="menu-actions">
          <Button onClick={() => choose('history')}>
            <History size={19} />
            Сыгранные игры
          </Button>
          <Button onClick={() => choose('leaders')}>
            <Trophy size={19} />
            Таблица лидеров
          </Button>
        </div>

        <p className="mode-message" role="status">
          {message}
        </p>
      </div>
    </Window>
  )
}
