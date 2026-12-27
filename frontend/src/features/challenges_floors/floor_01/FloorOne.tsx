/** Écran de l'étage 1 : relie la pièce animée, les panneaux et le bilan. */

import { Actions } from '../shared/Actions'
import type { Session } from '../shared/api'
import { AutoTurn } from '../shared/AutoTurn'
import { tr } from '../shared/language'
import { RoomFrame } from '../shared/RoomFrame'
import type { BaseView, GameEvent } from '../shared/types'
import { useRoom } from '../shared/useRoom'
import { describe, note } from './describe'
import { PlayerCard, TopBar } from './Hud'
import { SummaryScreen } from './SummaryScreen'
import type { FloorOneView } from './types'

// Phaser est volumineux : il n'est chargé qu'à l'entrée dans la pièce.
const load = async (parent: HTMLElement) => (await import('./scene')).startScene(parent)
/** On se promène librement, sauf dans le noir et tant que l'on tient le levier. */
const canWalk = (view: FloorOneView) => {
  const holding = view.holder === view.player && view.door_open
  return view.phase !== 'finished' && view.phase !== 'dark' && !holding
}

interface Props {
  session: Session
  view: FloorOneView
  opening: GameEvent[]
  replay: boolean
  onMoved: (view: BaseView) => void
  onQuit: () => void
  onClimb: (version: number) => Promise<void>
}

export function FloorOne({ view: initial, onQuit, onClimb, ...game }: Props) {
  const room = useRoom({ ...game, view: initial, load, describe, note, canWalk })
  const { view, points } = room
  if (view.phase === 'finished' && !room.busy) {
    return <SummaryScreen view={view} onRestart={onQuit} onClimb={() => onClimb(view.version)} />
  }
  // Un tour sans choix se joue seul. Après une erreur, on rend la main au joueur.
  const lone = !room.error && view.options.length === 1 && view.options[0].automatic
    ? view.options[0] : null
  const top = <TopBar view={view} points={points} notes={room.notes} />
  return (
    <RoomFrame
      {...room} top={top} onNext={room.next} onQuit={onQuit}
      status={lone && !room.busy ? tr('{label}. {hint}', { label: lone.label, hint: lone.hint }) : undefined}
    >
      <PlayerCard view={view} points={points[view.player]} />
      {lone
        ? <AutoTurn key={view.version} option={lone} onDone={room.choose} />
        : <Actions key={view.version} options={view.options} onHover={room.highlight} onChoose={room.choose} />}
    </RoomFrame>
  )
}
