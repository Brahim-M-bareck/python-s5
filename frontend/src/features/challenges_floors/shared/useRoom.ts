/**
 * Déroulement d'un tour, identique à tous les étages : marcher, envoyer l'action, jouer les
 * événements un par un, puis afficher l'état officiel du serveur.
 */

import { useCallback, useEffect, useRef, useState } from 'react'
import { ApiError, playTurn, readGame, savePending, type Session } from './api'
import type { Line } from './Dialogue'
import { isForAnotherControl } from './focus'
import { tr, type Sayable, type Text } from './language'
import { followStory, sounds, startAudio } from './sound'
import { personOf, type BaseView, type CharacterId, type GameEvent, type GameOption } from './types'

/** Ce que la page demande à une pièce animée. */
export interface Stage<V> {
  sync(view: V): void
  setFree(free: boolean): void
  highlight(option: GameOption | null): void
  approach(option: GameOption): Promise<void>
  speak(event: GameEvent): void
  hush(event: GameEvent): void
  perform(event: GameEvent): Promise<void>
  /** Attend la fin des trajets : personne ne parle en marchant. */
  settle(): Promise<void>
  /** Accélère les animations, ou les remet à leur vitesse normale. */
  hurry(fast?: boolean): void
  /** Hauteur d'écran occupée par les panneaux, pour garder les personnages visibles. */
  setCover(top: number, bottom: number): void
}

/** Courte phrase affichée à côté de l'action, sans arrêter le jeu. */
export interface Note { id: number; text: Sayable }

interface Config<V> {
  session: Session
  view: V
  opening: GameEvent[]
  /** `opening` vient d'une page rechargée : on relit les textes sans rejouer les gestes. */
  replay?: boolean
  /** Charge la pièce animée. La fonction doit être stable d'un rendu à l'autre. */
  load: (parent: HTMLElement) => Promise<{ destroy: () => void; ready: Promise<Stage<V>> }>
  /** Texte d'un événement important : le jeu attend que le joueur continue. */
  describe: (event: GameEvent, player: CharacterId) => Text | null
  /** Texte d'un fait simple : il s'affiche sans arrêter le jeu. */
  note?: (event: GameEvent, player: CharacterId) => Text | null
  /** Vrai si le joueur peut marcher librement dans cette phase. */
  canWalk: (view: V) => boolean
  /** Une image plein écran commence ou se termine avec cet événement. Les panneaux s'effacent. */
  cinema?: (event: GameEvent) => 'begin' | 'end' | null
  /** La partie est déjà à un autre étage, par exemple parce qu'un autre onglet a continué. */
  onMoved?: (view: V) => void
}

const NOTES_SHOWN = 3
/** Autre onglet, ou réponse du serveur perdue en route : l'action a déjà compté. */
export const ALREADY_PLAYED = 'Ce tour a déjà été joué. Voici où en est la partie.'

const pointsOf = (view: BaseView) =>
  Object.fromEntries(view.characters.map((c) => [c.id, c.points])) as Record<CharacterId, number>

export function useRoom<V extends BaseView>(config: Config<V>) {
  const { session, view: initial, opening, load, describe, note, canWalk } = config
  const { replay = false, cinema, onMoved } = config
  const [view, setView] = useState(initial)
  const [points, setPoints] = useState(() => pointsOf(initial))
  const [line, setLine] = useState<Line | null>(null)
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)
  const holder = useRef<HTMLDivElement>(null)
  const stage = useRef<Stage<V> | null>(null)
  const nextLine = useRef<(() => void) | null>(null)
  const lineId = useRef(0)
  const covered = useRef<[number, number]>([0, 0]) // mesuré parfois avant que la pièce soit prête
  const [notes, setNotes] = useState<Note[]>([])
  const [inCinema, setInCinema] = useState(false)

  /** Affiche une réplique et attend que le joueur continue. */
  const show = useCallback((speaker: Line['speaker'], text: Sayable, mood = 'neutral') =>
    new Promise<void>((resolve) => {
      stage.current?.hurry(false) // on lit à vitesse normale
      nextLine.current = resolve
      setLine({ id: ++lineId.current, speaker, text, mood })
    }), [])

  /** Joue les événements dans l'ordre décidé par le serveur. */
  const playEvents = useCallback(async (
    events: GameEvent[], player: CharacterId, version: number, textsOnly = false,
  ) => {
    let picture: GameEvent | null = null // image plein écran encore affichée
    for (const [index, event] of events.entries()) {
      const room = stage.current
      if (!room) return // le joueur a quitté la pièce
      const cue = cinema?.(event) ?? null
      if (cue) picture = null
      // Une page rechargée doit retrouver l'image que l'on commentait.
      savePending(session, version, picture ? [picture, ...events.slice(index)] : events.slice(index))
      if (cue === 'begin') picture = event
      if (cue) setInCinema(true)
      if (event.type === 'line') {
        await room.settle()
        room.speak(event)
        await show(event.actor, event.text ?? '…', String(event.data.mood))
        room.hush(event)
        continue
      }
      const who = personOf(event)
      if (event.type === 'points' && who && !textsOnly) {
        setPoints((current) => ({ ...current, [who]: Number(event.data.total) }))
      }
      const fact = note?.(event, player)
      if (fact) {
        const added = { id: ++lineId.current, text: fact }
        setNotes((current) => [...current, added].slice(-NOTES_SHOWN))
      }
      if (cue || !textsOnly) await room.perform(event)
      if (cue === 'end') setInCinema(false)
      const text = event.type === 'memory'
        ? tr('Un souvenir revient. {text}', { text: event.text ?? '' })
        : describe(event, player)
      if (text) await show(null, text)
    }
    savePending(session, version, [])
    await stage.current?.settle()
    stage.current?.hurry(false)
  }, [cinema, describe, note, session, show])

  useEffect(() => {
    let active = true
    let destroy = () => {}
    void (async () => {
      if (!holder.current) return
      let ready: Stage<V>
      try {
        const room = await load(holder.current)
        destroy = room.destroy
        if (!active) return destroy()
        ready = await room.ready
      } catch {
        destroy() // une pièce à moitié dessinée ne doit pas rester à l'écran
        destroy = () => {}
        if (active) setError(new ApiError('SCENE', 'La pièce n’a pas pu se charger. Votre partie est sauvegardée.'))
        return
      }
      if (!active) return
      stage.current = ready
      ready.setCover(...covered.current)
      ready.sync(initial)
      await playEvents(opening, initial.player, initial.version, replay)
      if (!active) return
      followStory(initial)
      setBusy(false)
      ready.setFree(canWalk(initial))
    })()
    return () => {
      active = false
      stage.current = null
      destroy()
    }
  }, [canWalk, initial, load, opening, playEvents, replay])

  const choose = useCallback(async (option: GameOption) => {
    const room = stage.current
    if (busy || !room) return
    startAudio()
    sounds.click()
    setBusy(true)
    setError(null)
    setNotes([])
    room.setFree(false)
    let current = view
    try {
      await room.approach(option)
      const { events, state } = await playTurn<V>(session, option.id, view.version)
      await playEvents(events, view.player, state.version)
      current = state
    } catch (reason) {
      const failure = reason instanceof ApiError
        ? reason : new ApiError('ERROR', 'Une animation a échoué. La partie est sauvegardée.')
      const isStale = failure.code === 'STATE_CONFLICT'
      setError(isStale ? new ApiError(failure.code, ALREADY_PLAYED) : failure)
      if (failure.code !== 'OFFLINE' && failure.code !== 'NOT_FOUND') {
        // Tour déjà joué ailleurs, ou scène interrompue : on se recale sur le serveur.
        const official = await readGame<V>(session).catch(() => null)
        if (official && official.state.floor !== view.floor && onMoved) return onMoved(official.state)
        if (official) {
          current = official.state
          stage.current?.sync(current)
        }
      }
    }
    setView(current)
    setPoints(pointsOf(current))
    followStory(current)
    setBusy(false)
    stage.current?.setFree(canWalk(current))
  }, [busy, canWalk, onMoved, playEvents, session, view])

  // Pendant une animation, Espace, Entrée ou un clic l'accélèrent.
  const waiting = busy && !line
  useEffect(() => {
    if (!waiting) return
    const press = (event: KeyboardEvent) => {
      if (event.repeat || isForAnotherControl(event)) return
      if (event.key === ' ' || event.key === 'Enter') stage.current?.hurry()
    }
    const click = (event: PointerEvent) => {
      if (event.target instanceof HTMLCanvasElement) stage.current?.hurry()
    }
    window.addEventListener('keydown', press)
    window.addEventListener('pointerdown', click)
    return () => {
      window.removeEventListener('keydown', press)
      window.removeEventListener('pointerdown', click)
    }
  }, [waiting])

  const cover = useCallback((top: number, bottom: number) => {
    covered.current = [top, bottom]
    stage.current?.setCover(top, bottom)
  }, [])

  const next = useCallback(() => {
    setLine(null)
    nextLine.current?.()
  }, [])

  const highlight = useCallback((option: GameOption | null) => stage.current?.highlight(option), [])

  return { view, points, line, notes, busy, error, holder, choose, next, highlight, cover, cinema: inCinema }
}
