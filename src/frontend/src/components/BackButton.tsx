import { ArrowLeft } from 'lucide-react'
import { Button } from './ui/button'

export function BackButton({ back }: { back: () => void }) {
  return (
    <Button autoFocus variant="ghost" onClick={back}>
      <ArrowLeft size={16} aria-hidden="true" />
      Назад
    </Button>
  )
}
