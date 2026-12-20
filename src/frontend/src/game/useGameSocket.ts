import { useEffect, useState } from 'react'
import { rotate } from '@/api/client'
import { currentSession } from '@/auth/session'
import type { Game } from './model'

const closeMessages: Record<number, string> = {
  4403: 'Нет доступа к партии.',
  4404: 'Комната удалена.',
  4429: 'Достигнут лимит подключений. Закрой другую игровую вкладку и открой партию снова.',
}

export function useGameSocket(id: string | undefined, onGame: (game: Game) => void) {
  const [connection, setConnection] = useState({ id: '', message: '' })

  useEffect(() => {
    if (!id) return

    const url = new URL(`ws/game/${id}`, document.baseURI)
    url.protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'

    let active = true
    let socket: WebSocket
    let timer: number
    let delay = 1_000

    function connect() {
      if (!active || !id) return

      const session = currentSession()
      socket = new WebSocket(url)
      timer = window.setTimeout(() => socket.close(), 10_000)

      socket.onmessage = ({ data }) => {
        if (!active) return

        const game: Game = JSON.parse(data)
        if (game.id !== id || !session) return

        if (game.player_x !== session.userId && game.player_o !== session.userId) {
          socket.close()
          return
        }

        window.clearTimeout(timer)
        delay = 1_000
        setConnection({ id, message: '' })
        onGame(game)
      }

      socket.onclose = async ({ code }) => {
        if (!active) return

        window.clearTimeout(timer)

        if (closeMessages[code]) {
          setConnection({ id, message: closeMessages[code] })
          return
        }

        setConnection({ id, message: 'Восстанавливаем соединение…' })

        if (code === 4401 && session && currentSession() === session) {
          try {
            await rotate(session)
          } catch {
            if (!currentSession()) return
          }
        }

        if (!active) return

        timer = window.setTimeout(connect, delay)
        delay = Math.min(delay * 2, 15_000)
      }
    }

    connect()

    return () => {
      active = false
      window.clearTimeout(timer)
      socket.close()
    }
  }, [id, onGame])

  if (!id) return ''

  return connection.id === id ? connection.message : 'Подключаемся…'
}
