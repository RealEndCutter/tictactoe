import { clearSession, currentSession, refresh, type Session } from '@/auth/session'
import { isUnauthorized, request } from './http'

// A refresh token is single-use. Concurrent 401s must share the same request.
const rotations = new WeakMap<Session, Promise<void>>()

export function rotate(session: Session) {
  const pending = rotations.get(session)

  if (pending) return pending

  const task = refresh(session).finally(() => rotations.delete(session))
  rotations.set(session, task)

  return task
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const session = currentSession()

  if (!session) throw new DOMException('Сеанс завершён', 'AbortError')

  const headers = new Headers(options.headers)
  headers.set('X-Player-Id', session.userId)

  const send = () => request<T>(path, { ...options, headers })
  let renewed: Session | null

  try {
    return await send()
  } catch (error) {
    if (!isUnauthorized(error) || options.signal?.aborted) throw error

    if (currentSession() === session) await rotate(session)

    renewed = currentSession()

    if (renewed?.userId !== session.userId || options.signal?.aborted) throw error
  }

  try {
    return await send()
  } catch (error) {
    if (isUnauthorized(error)) clearSession(renewed, true)

    throw error
  }
}
