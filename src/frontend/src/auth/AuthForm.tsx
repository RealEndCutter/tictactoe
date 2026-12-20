import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { ArrowRight } from 'lucide-react'
import { HttpError } from '@/api/http'
import { Button } from '@/components/ui/button'
import { Window } from '@/components/Window'
import { BoardPreview } from './BoardPreview'
import { AuthField } from './AuthField'
import { authenticate } from './api'

interface Fields {
  login: string
  password: string
  repeat: string
}

const loginRule = {
  value: /^[A-Za-z][A-Za-z0-9_]{3,}$/,
  message: 'Минимум 4 символа. Начни с латинской буквы, затем используй латинские буквы, цифры и _.',
}
const passwordRule = {
  value: /^(?=\S*[A-Z])(?=\S*[a-z])(?=\S*[0-9])\S{8,}$/,
  message: 'Минимум 8 символов без пробелов, заглавная и строчная латинские буквы и цифра.',
}

function authError(error: unknown, signup: boolean) {
  if (!(error instanceof HttpError)) return 'Не удалось связаться с сервером.'

  if (signup || error.status === 502) return error.message
  if (error.status === 401) return 'Неверный логин или пароль.'
  if (error.status === 429) return 'Слишком много попыток. Попробуй через минуту.'

  return 'Не удалось войти. Попробуй позже.'
}

export function AuthForm({ initialMessage }: { initialMessage: string }) {
  const [signup, setSignup] = useState(false)
  const [message, setMessage] = useState(initialMessage)
  const submitLabel = signup ? 'Создать аккаунт' : 'Войти'

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<Fields>({
    shouldUnregister: true,
  })

  function switchForm() {
    reset()
    setMessage('')
    setSignup(!signup)
  }

  async function submit({ login, password }: Fields) {
    setMessage('')

    try {
      await authenticate(signup, login, password)
    } catch (error) {
      setMessage(authError(error, signup))
    }
  }

  return (
    <section className="auth-screen">
      <div className="poster" aria-hidden="true">
        <BoardPreview />
        <div>
          Твой ход!
          <span className="cursor" />
        </div>
      </div>

      <Window title={signup ? 'register.exe' : 'login.exe'}>
        <form key={String(signup)} noValidate onSubmit={handleSubmit(submit)} onChange={() => setMessage('')}>
          <h2>{signup ? 'Регистрация' : 'Вход'}</h2>
          <p className="subtitle">
            {signup ? 'Создай аккаунт, чтобы начать игру.' : 'Войди, чтобы начать игру.'}
          </p>

          <fieldset disabled={isSubmitting}>
            <AuthField
              autoComplete="username"
              error={errors.login?.message}
              field={register('login', { required: 'Введи логин.', pattern: signup ? loginRule : undefined })}
            />

            <AuthField
              autoComplete={signup ? 'new-password' : 'current-password'}
              error={errors.password?.message}
              field={register('password', {
                required: 'Введи пароль.',
                pattern: signup ? passwordRule : undefined,
                deps: signup ? ['repeat'] : [],
              })}
            />

            {signup && (
              <AuthField
                autoComplete="new-password"
                error={errors.repeat?.message}
                field={register('repeat', {
                  required: 'Повтори пароль.',
                  validate: (value, fields) => value === fields.password || 'Пароли не совпадают.',
                })}
              />
            )}

            <p className="message" role="status">
              {message}
            </p>

            <Button type="submit" variant="primary" className="auth-submit">
              {isSubmitting ? 'Подожди…' : submitLabel} <ArrowRight aria-hidden="true" />
            </Button>

            <p className="auth-switch">
              {signup ? 'Уже есть аккаунт?' : 'Нет аккаунта?'}{' '}
              <Button variant="link" onClick={switchForm}>
                {signup ? 'Войти' : 'Регистрация'}
              </Button>
            </p>
          </fieldset>
        </form>
      </Window>
    </section>
  )
}
