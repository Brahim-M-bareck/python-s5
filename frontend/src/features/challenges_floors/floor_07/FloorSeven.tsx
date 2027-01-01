/** Écran du Tribunal : preuves connues, preuves publiées, scrutin et bilan. */

import { Actions } from '../shared/Actions'
import type { Session } from '../shared/api'
import { RoomFrame } from '../shared/RoomFrame'
import type { BaseView, GameEvent } from '../shared/types'
import { useRoom } from '../shared/useRoom'
import { describe, note } from './describe'
import { PlayerCard, TopBar } from './Hud'
import { SummaryScreen } from './SummaryScreen'
import type { FloorSevenView } from './types'

const load = async (parent: HTMLElement) => (await import('./scene')).startScene(parent)
const canWalk = () => false // les déplacements restent des animations d'actions

interface Props {
  session: Session
  view: FloorSevenView
  opening: GameEvent[]
  replay: boolean
  onMoved: (view: BaseView) => void
  onQuit: () => void
  onClimb?: (version: number) => Promise<void>
}

export function FloorSeven({ view: initial, onQuit, onClimb, ...game }: Props) {
  const room = useRoom({ ...game, view: initial, load, describe, note, canWalk })
  const { view } = room
  if (view.phase === 'finished' && !room.busy) {
    return <SummaryScreen view={view} onRestart={onQuit}
      onContinue={view.can_continue && onClimb ? () => onClimb(view.version) : undefined} />
  }
  return (
    <RoomFrame {...room} onNext={room.next} onQuit={onQuit} top={<TopBar view={view} notes={room.notes} />}>
      <PlayerCard view={view} />
      <Actions options={view.options} onHover={room.highlight} onChoose={room.choose} />
    </RoomFrame>
  )
}
