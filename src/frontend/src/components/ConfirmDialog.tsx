import { useId, type RefObject } from 'react'
import { Button } from './ui/button'

interface ConfirmDialogProps {
  ref: RefObject<HTMLDialogElement | null>
  question: string
  description?: string
  onConfirm: () => void
}

export function ConfirmDialog({ ref, question, description, onConfirm }: ConfirmDialogProps) {
  const titleId = useId()
  const descriptionId = useId()

  function confirm() {
    ref.current?.close()
    onConfirm()
  }

  return (
    <dialog
      ref={ref}
      className="confirm-dialog"
      aria-labelledby={titleId}
      aria-describedby={description ? descriptionId : undefined}
    >
      <h2 id={titleId}>{question}</h2>
      {description && (
        <p id={descriptionId} className="subtitle">
          {description}
        </p>
      )}
      <div className="confirm-actions">
        <Button variant="primary" onClick={() => ref.current?.close()}>
          Нет
        </Button>
        <Button onClick={confirm}>Да</Button>
      </div>
    </dialog>
  )
}
