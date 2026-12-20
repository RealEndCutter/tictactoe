// Keep the centre clear so the marks frame the game and forms.
const positions = [
  [6, 18],
  [24, 11],
  [48, 23],
  [69, 13],
  [90, 20],
  [14, 38],
  [95, 43],
  [4, 60],
  [87, 67],
  [10, 87],
  [35, 91],
  [52, 79],
  [78, 92],
  [96, 84],
]

export function Background() {
  return (
    <div className="background-marks" aria-hidden="true">
      {positions.map(([x, y], index) => (
        <span key={index} style={{ left: `${x}%`, top: `${y}%`, animationDelay: `${-index * 2.7}s` }}>
          {index % 2 ? 'O' : 'X'}
        </span>
      ))}
    </div>
  )
}
