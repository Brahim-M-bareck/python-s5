/** Écran de l'étage 2 : relie la salle d'archives, les documents et le bilan. */

import { useCallback, useState } from 'react'
import { Actions } from '../shared/Actions'
import type { Session } from '../shared/api'
import { RoomFrame } from '../shared/RoomFrame'
import type { BaseView, CharacterId, GameEvent } from '../shared/types'
import { useRoom } from '../shared/useRoom'
import { describe, note } from './describe'
import { Desk } from './Desk'
import { PlayerCard, TopBar } from './Hud'
import { SummaryScreen } from './SummaryScreen'
import type { FloorTwoView } from './types'

const load = async (parent: HTMLElement) => (await import('./scene')).startScene(parent)
const canWalk = (view: FloorTwoView) => view.phase !== 'finished'

/** La photographie remplit l'écran jusqu'à la fin du souvenir. */
const cinema = (event: GameEvent) => {
  if (event.type !== 'scene') return null
  return event.text === 'photo' ? 'begin' : event.text === 'flash' ? 'end' : null
}

interface Props {
  session: Session
  view: FloorTwoView
  opening: GameEvent[]
  replay: boolean
  onMoved: (view: BaseView) => void
  onQuit: () => void
  onClimb?: (version: number) => Promise<void>
}

export function FloorTwo({ view: initial, onQuit, onClimb, ...game }: Props) {
  // Le compteur avance à chaque document archivé, sans attendre la fin du tour.
  const [counted, setCounted] = useState(initial.archived_count)
  const tell = useCallback((event: GameEvent, player: CharacterId) => {
    if (event.type === 'archived') setCounted(Number(event.data.count))
    return describe(event, player)
  }, [])
  const room = useRoom({ ...game, view: initial, load, describe: tell, note, canWalk, cinema })
  const { view, points } = room
  const archived = Math.max(counted, view.archived_count)
  const top = <TopBar view={view} points={points} archived={archived} notes={room.notes} />
  if (view.phase === 'finished' && !room.busy) {
    return <SummaryScreen view={view} onRestart={onQuit}
      onContinue={view.can_continue && onClimb ? () => onClimb(view.version) : undefined} />
  }
  return (
    <RoomFrame {...room} onNext={room.next} onQuit={onQuit} top={top}>
      <PlayerCard view={view} points={points[view.player]} />
      {view.phase === 'desk'
        ? <Desk key={view.version} view={view} onHover={room.highlight} onChoose={room.choose} />
        : <Actions options={view.options} onHover={room.highlight} onChoose={room.choose} />}
    </RoomFrame>
  )
}
