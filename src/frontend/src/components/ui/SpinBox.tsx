import { NumberField } from '@base-ui/react/number-field'
import { Minus, Plus } from 'lucide-react'

interface SpinBoxProps {
  id: string
  name: string
  label: string
  defaultValue: number
  min: number
  max?: number
}

export function SpinBox({ id, name, label, defaultValue, min, max = Number.MAX_SAFE_INTEGER }: SpinBoxProps) {
  return (
    <NumberField.Root
      id={id}
      name={name}
      min={min}
      max={max}
      step={1}
      smallStep={1}
      defaultValue={defaultValue}
      required
      format={{ maximumFractionDigits: 0, useGrouping: false }}
    >
      <NumberField.Group className="spinbox">
        <NumberField.Decrement className="button" aria-label={`Уменьшить ${label}`}>
          <Minus size={18} />
      </NumberField.Decrement>
        <NumberField.Input inputMode="numeric" />
        <NumberField.Increment className="button" aria-label={`Увеличить ${label}`}>
          <Plus size={18} />
        </NumberField.Increment>
      </NumberField.Group>
    </NumberField.Root>
  )
}
