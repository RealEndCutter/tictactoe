import { Button as ButtonPrimitive } from '@base-ui/react/button'
import { cn } from '@/lib/utils'

interface ButtonProps extends Omit<ButtonPrimitive.Props, 'className'> {
  className?: string
  variant?: 'outline' | 'primary' | 'danger' | 'ghost' | 'link'
}

export function Button({ variant = 'outline', className, type = 'button', ...props }: ButtonProps) {
  return <ButtonPrimitive type={type} className={cn('button', `button-${variant}`, className)} {...props} />
}
