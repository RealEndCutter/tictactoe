export class HttpError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export function isUnauthorized(error: unknown) {
  return error instanceof HttpError && error.status === 401
}

export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const timeout = AbortSignal.timeout(10_000)
  const signal = options.signal ? AbortSignal.any([options.signal, timeout]) : timeout

  const headers = new Headers(options.headers)
  headers.set('X-Auth-Mode', 'cookie')

  const response = await fetch(path, {
    ...options,
    headers,
    signal,
    cache: 'no-store',
    credentials: 'same-origin',
  })

  if (!response.ok) {
    const data = await response.json().catch(() => null)

    throw new HttpError(response.status, data?.error ?? response.statusText)
  }

  if (response.status === 204) return undefined as T

  return response.json()
}

export function post(data: unknown): RequestInit {
  return {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  }
}
