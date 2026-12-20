import { useState } from 'react'

function randomPosition() {
  const cells = Array<string>(9).fill('')
  const available = cells.map((_, index) => index)
  const count = 2 + Math.floor(Math.random() * 3)

  for (let i = 0; i < count; i++) {
    const [cell] = available.splice(Math.floor(Math.random() * available.length), 1)
    cells[cell] = i % 2 === 0 ? 'X' : 'O'
  }

  return cells
}

export function BoardPreview() {
  const [cells, setCells] = useState(randomPosition)

  return (
    <div className="board-preview">
      <div className="preview-marks" onAnimationIteration={() => setCells(randomPosition())}>
        {cells.map((mark, index) => (
          <span key={index} className={mark === 'O' ? 'btn-o' : 'btn-x'}>
            {mark}
          </span>
        ))}
      </div>
    </div>
  )
}
