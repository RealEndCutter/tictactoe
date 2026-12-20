import type { ReactNode } from 'react'
import { Terminal } from 'lucide-react'

interface WindowProps {
  title: ReactNode
  action?: ReactNode
  children: ReactNode
}

export function Window({ title, action, children }: WindowProps) {
  return (
    <div className="window">
      <div className="title-bar">
        {typeof title === 'string' ? (
          <>
            <Terminal size={19} strokeWidth={3} aria-hidden="true" />
            <span className="window-title" title={title}>
              {title}
            </span>
          </>
        ) : (
          title
        )}
        <span className="title-spacer" aria-hidden="true" />
        {action ?? (
          <>
            <i />
            <i />
            <i />
          </>
        )}
      </div>
      <div className="window-body">{children}</div>
    </div>
  )
}
