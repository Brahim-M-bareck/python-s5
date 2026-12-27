/** La partie entière : choix du personnage, étage 1, puis étage 2. */

import { useCallback, useEffect, useState } from 'react'
import { FloorOne } from './floor_01/FloorOne'
import type { FloorOneView } from './floor_01/types'
import { FloorTwo } from './floor_02/FloorTwo'
import type { FloorTwoView } from './floor_02/types'
import {
  ApiError, createGame, forgetSession, pendingEvents, playTurn, readGame, savedSession, type Session,
} from './shared/api'
import { CharacterSelect } from './shared/CharacterSelect'
import { LanguageSwitch } from './shared/LanguageSwitch'
import { useSay } from './shared/language'
import { startAudio, stopAudio } from './shared/sound'
import type { BaseView, CharacterId, GameEvent } from './shared/types'
import { ALREADY_PLAYED } from './shared/useRoom'
import './shared/game.css'

type View = FloorOneView | FloorTwoView
interface Playing {
  session: Session
  view: View
  opening: GameEvent[]
  replay: boolean // `opening` a déjà été joué en partie : on n'en relit que les textes
}

const notice = (text: string): GameEvent =>
  ({ type: 'line', actor: null, target: null, text, data: { mood: 'neutral' } })

export function Game() {
  const say = useSay()
  const [playing, setPlaying] = useState<Playing | null>(null)
  const [resuming, setResuming] = useState(savedSession)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  /** Reprend la partie de cet onglet. Une panne du serveur ne l'efface jamais. */
  const resume = useCallback(async (session: Session) => {
    try {
      const { state } = await readGame<View>(session)
      setPlaying({ session, view: state, opening: pendingEvents(session, state.version), replay: true })
      setResuming(null)
    } catch (reason) {
      const code = reason instanceof ApiError ? reason.code : 'ERROR'
      if (code === 'NOT_FOUND' || code === 'INVALID_SESSION') {
        forgetSession()
        setResuming(null)
      } else setError((reason as Error).message)
    }
  }, [])

  useEffect(() => {
    const session = savedSession()
    // La réponse du serveur arrive plus tard : aucun état n'est modifié pendant l'effet.
    if (session) void Promise.resolve().then(() => resume(session))
  }, [resume])

  const choose = async (who: CharacterId) => {
    startAudio(1)
    setBusy(true)
    setError(null)
    try {
      const { session, state, events } = await createGame<View>(who)
      setPlaying({ session, view: state, opening: events, replay: false })
    } catch (reason) {
      setError((reason as Error).message)
    }
    setBusy(false)
  }

  const quit = () => {
    forgetSession()
    stopAudio()
    setPlaying(null)
  }

  /** Monte à l'étage suivant avec les points, les amitiés et les mensonges de celui-ci. */
  const climb = async (version: number) => {
    if (!playing) return
    startAudio(2)
    const { session } = playing
    try {
      const { events, state } = await playTurn<View>(session, 'next_floor', version)
      setPlaying({ session, view: state, opening: events, replay: false })
    } catch (reason) {
      if (!(reason instanceof ApiError) || reason.code !== 'STATE_CONFLICT') throw reason
      moveTo(session, (await readGame<View>(session)).state)
    }
  }

  /** La partie a avancé sans cette page : on rejoint son étage et on le dit au joueur. */
  const moveTo = (session: Session, view: View) => {
    const opening = [notice(ALREADY_PLAYED), ...pendingEvents(session, view.version)]
    setPlaying({ session, view, opening, replay: true })
  }

  if (resuming && !playing) {
    return (
      <main className="select">
        <div className="tools"><LanguageSwitch /></div>
        <p role="status">{say(error ?? 'Reprise de la partie…')}</p>
        {error && (
          <button className="primary" onClick={() => { setError(null); void resume(resuming) }}>
            {say('Réessayer')}
          </button>
        )}
      </main>
    )
  }
  if (!playing) return <CharacterSelect busy={busy} error={error} onChoose={choose} />

  const { view, session, opening, replay } = playing
  const common = { session, opening, replay, onQuit: quit, onMoved: (next: BaseView) => moveTo(session, next as View) }
  return view.floor === 1
    ? <FloorOne key={session.gameId} {...common} view={view} onClimb={climb} />
    : <FloorTwo key={`${session.gameId}-2`} {...common} view={view} />
}
