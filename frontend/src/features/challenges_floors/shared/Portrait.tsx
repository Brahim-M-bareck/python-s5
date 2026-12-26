import { SERVER } from './server'
import type { CharacterId } from './types'

const MOODS = ['neutral', 'smile', 'angry', 'scared', 'wary', 'sad', 'betrayal', 'resigned']

/** Portrait découpé dans la bande des huit expressions. */
export function Portrait({ who, mood = 'neutral' }: { who: CharacterId; mood?: string }) {
  const index = Math.max(0, MOODS.indexOf(mood))
  return (
    <span
      className="portrait"
      style={{
        backgroundImage: `url(${SERVER}/media/maps/floor_01/${who}_portraits.png)`,
        backgroundPosition: `${(index / 7) * 100}% 0`,
      }}
    />
  )
}
