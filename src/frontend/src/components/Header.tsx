import { useRef } from 'react'
import { CircleHelp, X } from 'lucide-react'
import { Button } from './ui/button'

export function Header({ onHome }: { onHome?: () => void }) {
  return (
    <header className="site-header">
      <h1>
        <a
          href="./"
          title={onHome ? 'Главное меню' : 'На главную'}
          onClick={(event) => {
            if (!onHome || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return

            event.preventDefault()
            onHome()
          }}
        >
          <span className="logo" aria-hidden="true">
            X<b>O</b>
          </span>
          Крестики-нолики
        </a>
      </h1>
    </header>
  )
}

export function Rules() {
  const rules = useRef<HTMLDialogElement>(null)

  return (
    <footer>
      <Button variant="ghost" className="rules-button" onClick={() => rules.current?.showModal()}>
        <CircleHelp size={16} /> Правила
      </Button>

      <dialog ref={rules} aria-labelledby="rules-title">
        <div className="rooms-heading">
          <h2 id="rules-title">Как играть</h2>
          <Button variant="ghost" aria-label="Закрыть" onClick={() => rules.current?.close()}>
            <X />
          </Button>
        </div>

        <ol>
          <li>Выбери соперника и знак. Крестики ходят первыми.</li>
          <li>По очереди ставьте свои знаки в свободные клетки.</li>
          <li>Собери три знака в ряд по горизонтали, вертикали или диагонали, чтобы победить.</li>
        </ol>

        <p>Если поле заполнено и никто не собрал ряд, это ничья.</p>
      </dialog>
    </footer>
  )
}
