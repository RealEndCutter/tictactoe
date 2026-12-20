import { useState } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthForm } from './auth/AuthForm'
import { useAuth, type Session } from './auth/session'
import { GamePanel, SymbolPicker } from './game/GamePanel'
import { useGame } from './game/useGame'
import { Leaderboard } from './lobby/Leaderboard'
import { History, Rooms } from './lobby/Lists'
import { Menu, type MenuOption } from './lobby/Menu'
import { Header, Rules } from './components/Header'
import { Background } from './components/Background'
import { Window } from './components/Window'
import { BackButton } from './components/BackButton'

function createQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: { retry: false, refetchOnWindowFocus: false, gcTime: 0 },
    },
  })
}

function GameScreen({ userId, login }: Session) {
  const [client] = useState(createQueryClient)
  const [view, setView] = useState<MenuOption | 'menu' | 'game'>('menu')
  const [count, setCount] = useState(10)

  const game = useGame(userId)

  function back() {
    game.cancel()
    setView('menu')
  }

  const start: typeof game.start = (options) => {
    setView('game')

    return game.start(options)
  }

  function renderPanel() {
    switch (view) {
      case 'history':
        return <History />
      case 'leaders':
        return <Leaderboard count={count} setCount={setCount} />
      case 'rooms':
        return <Rooms join={(id) => start({ action: 'join', id })} />
      case 'human':
      case 'computer':
        return <SymbolPicker mode={view} select={(sign) => start({ action: 'create', mode: view, sign })} />
      case 'game':
        return <GamePanel game={game} choose={setView} />
    }
  }

  return (
    <QueryClientProvider client={client}>
      <Header onHome={back} />

      <main>
        {view === 'menu' ? (
          <Menu login={login} choose={setView} resume={(id) => start({ action: 'resume', id })} />
        ) : (
          <Window title={<BackButton back={back} />}>{renderPanel()}</Window>
        )}
      </main>
    </QueryClientProvider>
  )
}

export default function App() {
  const { session, message, restoring } = useAuth()

  if (restoring) return <main role="status">Загрузка…</main>

  return (
    <>
      <Background />

      {session ? (
        <GameScreen userId={session.userId} login={session.login} />
      ) : (
        <>
          <Header />
          <main>
            <AuthForm initialMessage={message} />
          </main>
        </>
      )}

      <Rules />
    </>
  )
}
