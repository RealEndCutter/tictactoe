import { api } from '@/api/client'
import { HttpError, post, request } from '@/api/http'
import { clearSession, currentSession, startSession } from './session'

export async function authenticate(signup: boolean, login: string, password: string) {
  const path = signup ? 'auth/sign-up' : 'auth/sign-in'
  const result = await request<{ success?: boolean }>(path, post({ login, password }))

  if (result?.success !== true) {
    throw new HttpError(502, 'Сервер не подтвердил вход через cookies. Проверьте версию сервера.')
  }

  await startSession()
}

export async function logout() {
  const account = currentSession()

  if (!account) return

  await api<void>('game/waiting', { method: 'DELETE' })

  if (currentSession()?.userId !== account.userId) return

  await api<void>('auth/logout', { method: 'POST' })

  const session = currentSession()

  if (session?.userId === account.userId) clearSession(session)
}
