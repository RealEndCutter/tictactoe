import type { ReactNode } from 'react'
import { RefreshCw } from 'lucide-react'
import { Button } from '@/components/ui/button'

interface GameListProps {
  title: string
  list: { message: string; isFetching: boolean; reload: () => void }
  error?: string
  onRefresh?: () => void
  children: ReactNode
}

export function GameList({ title, list, error, onRefresh, children }: GameListProps) {
  return (
    <section className="game-list" aria-label={title}>
      <div className="rooms-heading">
        <h3>{title}</h3>
        <Button
          variant="ghost"
          aria-label="Обновить"
          title="Обновить"
          disabled={list.isFetching}
          onClick={() => {
            onRefresh?.()
            list.reload()
          }}
        >
          <RefreshCw size={18} />
        </Button>
      </div>
      <p className="mode-message" role="status">
        {error || list.message}
      </p>
      <ul className="rooms-list scroll-list">{children}</ul>
    </section>
  )
}
