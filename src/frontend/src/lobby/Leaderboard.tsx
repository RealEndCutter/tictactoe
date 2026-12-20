import type { FormEvent } from 'react'
import { Button } from '@/components/ui/button'
import { SpinBox } from '@/components/ui/SpinBox'
import { useLeaderboard } from './queries'

const ratio = new Intl.NumberFormat('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 })

interface Props {
  count: number
  setCount: (count: number) => void
}

export function Leaderboard({ count, setCount }: Props) {
  const list = useLeaderboard(count)

  function showPlayers(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const limit = Number(new FormData(event.currentTarget).get('n'))

    if (!Number.isSafeInteger(limit) || limit < 1) return

    if (limit === count) list.reload()
    else setCount(limit)
  }

  return (
    <section className="leaderboard">
      <h3 id="leaderboard_heading">Таблица лидеров</h3>

      <form id="leaderboard_form" onSubmit={showPlayers}>
        <label htmlFor="leaderboard_count">Количество игроков</label>
        <SpinBox id="leaderboard_count" name="n" label="количество игроков" min={1} defaultValue={count} />
        <Button type="submit" variant="primary">
          Показать
        </Button>
      </form>

      <p className="mode-message" role="status">
        {list.message}
      </p>

      {list.rows.length > 0 && (
        <div className="scroll-list">
          <table id="leaderboard_table" aria-labelledby="leaderboard_heading">
            <thead>
              <tr>
                <th>Место</th>
                <th>Логин</th>
                <th>Доля побед</th>
              </tr>
            </thead>

            <tbody>
              {list.rows.map((entry, index) => (
                <tr key={entry.login}>
                  <td>{index + 1}</td>
                  <td>{entry.login}</td>
                  <td>{ratio.format(entry.win_ratio)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
