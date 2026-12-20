import { useState } from 'react'
import type { UseFormRegisterReturn } from 'react-hook-form'
import { Eye, EyeOff, LockKeyhole, UserRound } from 'lucide-react'
import { Button } from '@/components/ui/button'

interface FieldProps {
  field: UseFormRegisterReturn<'login' | 'password' | 'repeat'>
  autoComplete: 'username' | 'new-password' | 'current-password'
  error?: string
}

const labels = {
  login: 'Логин',
  password: 'Пароль',
  repeat: 'Повтор пароля',
}

export function AuthField({ field, autoComplete, error }: FieldProps) {
  const [visible, setVisible] = useState(false)
  const { name } = field

  const password = name !== 'login'
  const Icon = password ? LockKeyhole : UserRound
  const ToggleIcon = visible ? EyeOff : Eye

  return (
    <div className="auth-field">
      <label htmlFor={name}>{labels[name]}</label>

      <div className="input-wrap">
        <Icon aria-hidden="true" />
        <input
          {...field}
          id={name}
          required
          maxLength={password ? 256 : 128}
          type={password && !visible ? 'password' : 'text'}
          autoComplete={autoComplete}
          placeholder={name === 'repeat' ? 'Повтори пароль' : `Введи ${labels[name].toLowerCase()}`}
          aria-invalid={!!error}
          aria-describedby={`${name}_error`}
        />

        {password && (
          <Button
            variant="ghost"
            aria-pressed={visible}
            aria-controls={name}
            aria-label={visible ? 'Скрыть пароль' : 'Показать пароль'}
            onClick={() => setVisible(!visible)}
          >
            <ToggleIcon aria-hidden="true" />
          </Button>
        )}
      </div>

      <p className="message" id={`${name}_error`} aria-live="polite">
        {error}
      </p>
    </div>
  )
}
