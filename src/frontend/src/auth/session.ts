import { create } from 'zustand'
import { HttpError, isUnauthorized, request } from '@/api/http'

export interface Session {
  login: string
  userId: string
}

interface AuthState {
  session: Session | null
  message: string
  restoring: boolean
}

export const useAuth = create<AuthState>(() => ({ session: null, message: '', restoring: true }))
export const currentSession = () => useAuth.getState().session

async function readProfile(): Promise<Session> {
  const { id, login } = await request<{ id: string; login: string }>('user/me')

  if (!id || !login) throw new HttpError(502, 'Сервер вернул некорректные данные сеанса.')

  return { userId: id, login }
}

export async function startSession() {
  try {
    useAuth.setState({ session: await readProfile(), message: '' })
  } catch (error) {
    if (isUnauthorized(error)) {
      throw new HttpError(
        502,
        'Не удалось подтвердить сеанс. Проверьте настройки cookies и подключение к сайту.',
      )
    }

    throw error
  }
}

// Another tab may already have rotated the single-use refresh token.
async function resume() {
  try {
    return await readProfile()
  } catch (error) {
    if (!isUnauthorized(error)) throw error
  }

  await request('auth/refresh', { method: 'POST' })

  return readProfile()
}

function resumeSession() {
  if (!navigator.locks) return resume()

  return navigator.locks.request('tictactoe:refresh', resume)
}

export async function refresh(session: Session | null) {
  try {
    const next = await resumeSession()

    if (currentSession() !== session) return
    if (session && next.userId !== session.userId) return clearSession(session, true)

    useAuth.setState({ session: next, message: '' })
  } catch (error) {
    if (session && isUnauthorized(error)) clearSession(session, true)

    throw error
  }
}

export function clearSession(session: Session, hasExpired = false) {
  if (currentSession() === session) {
    useAuth.setState({ session: null, message: hasExpired ? 'Войдите снова, чтобы продолжить игру.' : '' })
  }
}

function removeLegacySession() {
  try {
    const key = `tictactoe:session:${location.pathname}`

    localStorage.removeItem(key)
    sessionStorage.removeItem(key)
  } catch {
    /* Storage may be disabled. */
  }
}

export async function restoreSession() {
  removeLegacySession()

  try {
    await refresh(null)
  } catch (error) {
    if (!isUnauthorized(error)) {
      useAuth.setState({ message: 'Не удалось восстановить сеанс. Попробуйте обновить страницу.' })
    }
  } finally {
    useAuth.setState({ restoring: false })
  }
}
