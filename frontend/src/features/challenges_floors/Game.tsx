/** La partie entière : choix du personnage, étages 1 et 2, étages 3 et 4, puis étage 5. */

import { useCallback, useEffect, useState, type ReactElement } from 'react'
import { FloorOne } from './floor_01/FloorOne'
import type { FloorOneView } from './floor_01/types'
import { FloorTwo } from './floor_02/FloorTwo'
import { FloorThree } from './floor_03/FloorThree'
import { FloorFour } from './floor_04/FloorFour'
import { FloorFive } from './floor_05/FloorFive'
import type { FloorFiveView } from './floor_05/types'
import { FloorSix } from './floor_06/FloorSix'
import type { FloorSixView } from './floor_06/types'
import { FloorSeven } from './floor_07/FloorSeven'
import type { FloorSevenView } from './floor_07/types'
import { FloorEight } from './floor_08/FloorEight'
import type { FloorEightView } from './floor_08/types'
import type { FloorTwoView } from './floor_02/types'
import {
  ApiError, createGame, forgetSession, pendingEvents, playPlan, playTurn, readGame, savedSession, type Session,
} from './shared/api'
import { CharacterSelect } from './shared/CharacterSelect'
import { LanguageSwitch } from './shared/LanguageSwitch'
import { useSay } from './shared/language'
import { startAudio, stopAudio } from './shared/sound'
import type { BaseView, CharacterId, GameEvent } from './shared/types'
import { ALREADY_PLAYED } from './shared/useRoom'
import type { PublicState, TalkReply } from './social/types'
import './shared/game.css'

type Floors34View = PublicState & { floor: 3 | 4; version: number; can_continue?: boolean }
type View = FloorOneView | FloorTwoView | Floors34View | FloorFiveView | FloorSixView | FloorSevenView | FloorEightView
type EarlyView = FloorOneView | FloorTwoView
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
      const opening = state.floor === 3 || state.floor === 4 ? [] : pendingEvents(session, state.version)
      setPlaying({ session, view: state, opening, replay: true })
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
      const { session, state, events } = await createGame<EarlyView>(who)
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

  /** La partie a avancé sans cette page : on rejoint son étage et on le dit au joueur. */
  const moveTo = (session: Session, view: View) => {
    const opening = view.floor === 3 || view.floor === 4 ? [] : [notice(ALREADY_PLAYED), ...pendingEvents(session, view.version)]
    setPlaying({ session, view, opening, replay: true })
  }

  /** Monte à l'étage suivant avec les points, les amitiés et les mensonges de celui-ci. */
  const climb = async (version: number) => {
    if (!playing) return
    startAudio(2)
    const { session } = playing
    try {
      const { events, state } = await playTurn<View>(session, 'next_floor', version)
      setPlaying({ session, view: state, opening: state.floor === 3 || state.floor === 4 ? [] : events, replay: false })
    } catch (reason) {
      if (!(reason instanceof ApiError) || reason.code !== 'STATE_CONFLICT') throw reason
      moveTo(session, (await readGame<View>(session)).state)
    }
  }

  /** Une intention structurée sur les étages 3-4, sous la même session et la même version. */
  const submitPlan = useCallback(async (plan: Record<string, unknown>, current: Floors34View) => {
    if (!playing) return null
    const { session } = playing
    stopAudio()
    try {
      const answer = await playPlan(session, plan, current.version)
      const next = answer.state as Floors34View
      setPlaying({ session, view: next, opening: [], replay: false })
      return answer
    } catch (reason) {
      if (reason instanceof ApiError && reason.code === 'STATE_CONFLICT') {
        moveTo(session, (await readGame<View>(session)).state)
        return null
      }
      throw reason
    }
  }, [playing])

  /** Serveur d'actions de dialogue branché sur `/plan` (le navigateur ne construit aucun état). */
  const talkViaPlan = useCallback(async (
    target: string, answer?: boolean, topic?: string,
  ): Promise<TalkReply> => {
    const current = playing?.view
    if (!playing || !current || current.floor < 3) throw new Error('تعذّر الوصول إلى الجلسة')
    const plan: Record<string, unknown> = { kind: 'talk', target }
    if (answer !== undefined) plan.answer = answer
    if (topic !== undefined) plan.topic = topic
    const response = await submitPlan(plan, current as Floors34View)
    const reply = response?.events.find((event) => event.type === 'TALK_REPLY')?.reply
    if (!reply) throw new Error('تعذّر الحصول على ردّ الشخصية')
    return { ...reply as TalkReply, projection: undefined }
  }, [playing, submitPlan])

  const submitFloor3 = async (
    choice: string,
    pledges: Array<Record<string, string>>,
    destination?: [number, number] | null,
    puzzle?: string[],
  ) => {
    const current = playing?.view
    if (!playing || !current || current.floor < 3) return
    setBusy(true)
    setError(null)
    try {
      const plan: Record<string, unknown> = { kind: 'floor3_turn', choice, pledges }
      if (destination) plan.destination = destination
      if (puzzle) plan.puzzle_guess = puzzle
      await submitPlan(plan, current as Floors34View)
    } catch {
      setError('تعذّر تنفيذ الدور. تحقّق من اختياراتك ثم أعد المحاولة.')
    }
    setBusy(false)
  }

  const submitFloor4 = async (actions: Array<Record<string, unknown>>, destination?: [number, number] | null) => {
    const current = playing?.view
    if (!playing || !current || current.floor < 4) return
    setBusy(true)
    setError(null)
    try {
      const plan: Record<string, unknown> = { kind: 'floor4_turn', actions }
      if (destination) plan.destination = destination
      await submitPlan(plan, current as Floors34View)
    } catch {
      setError('تعذّر تنفيذ الدور. تحقّق من اختياراتك ثم أعد المحاولة.')
    }
    setBusy(false)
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
  const room = { session, opening, replay, onQuit: quit, onMoved: (next: BaseView) => moveTo(session, next as View) }
  const social = {
    state: view as PublicState,
    busy,
    errorMessage: error,
    onClearError: () => setError(null),
    talk: talkViaPlan,
    onQuit: quit,
  }
  // Floors 3-4 follow the chosen language (R-07b); their styles are scoped to `.game-app`.
  const socialRoot = (screen: ReactElement) => <main className="app game-app">{screen}</main>
  // One line per floor: floor 5 adds its screen here (FLOOR-CONTRACT §2).
  const SCREENS: Record<number, () => ReactElement> = {
    1: () => <FloorOne key={session.gameId} {...room} view={view as FloorOneView} onClimb={climb} />,
    2: () => <FloorTwo key={`${session.gameId}-2`} {...room} view={view as FloorTwoView} onClimb={climb} />,
    3: () => socialRoot(<FloorThree key={`${session.gameId}-3`} {...social}
      onSubmit={(c, p, d, pz) => void submitFloor3(c, p, d, pz)} />),
    4: () => socialRoot(<FloorFour key={`${session.gameId}-4`} {...social}
      onSubmit={(a, d) => void submitFloor4(a, d)}
      onContinue={view.can_continue ? () => void climb(view.version) : undefined} />),
    5: () => <FloorFive key={`${session.gameId}-5`} {...room} view={view as FloorFiveView} onClimb={climb} />,
    6: () => <FloorSix key={`${session.gameId}-6`} {...room} view={view as FloorSixView} onClimb={climb} />,
    7: () => <FloorSeven key={`${session.gameId}-7`} {...room} view={view as FloorSevenView} onClimb={climb} />,
    8: () => <FloorEight key={`${session.gameId}-8`} {...room} view={view as FloorEightView} />,
  }
  const screen = SCREENS[view.floor]
  return screen ? screen() : <main className="select"><p role="alert">{say('Cet étage n’est pas encore jouable.')}</p></main>
}
