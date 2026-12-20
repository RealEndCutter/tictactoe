import { Button } from '@/components/ui/button'
import { symbols, winningCells, type Mode, type Sign } from './model'
import type { useGame } from './useGame'

interface PickerProps {
  mode: Mode
  select: (sign: Sign) => void
}

export function SymbolPicker({ mode, select }: PickerProps) {
  return (
    <section id="symbol_picker" className="play-panel">
      <p className="eyebrow">{mode === 'computer' ? 'Игра с компьютером' : 'Создание игры'}</p>
      <h2 className="symbol-caption">Выберите свой знак</h2>

      <div id="select_buttons_bar">
        <Button className="btn-square btn-x" onClick={() => select(1)}>
          X
        </Button>
        <Button className="btn-square btn-o" onClick={() => select(2)}>
          O
        </Button>
      </div>

      <p className="subtitle">Крестики ходят первыми</p>
    </section>
  )
}

interface PanelProps {
  game: ReturnType<typeof useGame>
  choose: (mode: Mode) => void
}

export function GamePanel({ game, choose }: PanelProps) {
  const { replay } = game
  const winners = replay ? winningCells(game.board) : []

  return (
    <section id="game" className="play-panel">
      {game.sign && (
        <span className="your-sign">
          Твой знак <b className={game.sign === 1 ? 'btn-x' : 'btn-o'}>{symbols[game.sign]}</b>
        </span>
      )}

      <p id="status" role="status" data-kind={game.kind}>
        {game.status}
      </p>

      <div id="board">
        {game.board.flatMap((line, row) =>
          line.map((cell, col) => (
            <button
              key={`${row}-${col}`}
              className={['cell', 'cell cell-x', 'cell cell-o'][cell]}
              data-winner={winners.includes(row * 3 + col)}
              aria-label={`Строка ${row + 1}, столбец ${col + 1}: ${symbols[cell] || 'пусто'}`}
              disabled={!game.canMove || cell !== 0}
              onClick={() => game.move(row, col)}
            >
              {cell !== 0 && <span>{symbols[cell]}</span>}
            </button>
          )),
        )}
      </div>

      {replay && (
        <Button id="play_again" variant="primary" onClick={() => choose(replay)}>
          Играть ещё раз
        </Button>
      )}
    </section>
  )
}
