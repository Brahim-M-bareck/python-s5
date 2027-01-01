/** Appels au serveur et mémorisation de la partie en cours dans l'onglet. */

import { SERVER } from './server'
import type { CharacterId, GameEvent, Profile } from './types'

const SESSION_KEY = 'axiome.session'
const PENDING_KEY = 'axiome.pending' // événements reçus mais pas encore racontés

export interface Session { gameId: string; token: string }

export class ApiError extends Error {
  constructor(readonly code: string, message: string) {
    super(message)
  }
}

async function request<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  let response: Response
  try {
    response = await fetch(`${SERVER}/api/v1${path}`, { ...options, headers })
  } catch {
    throw new ApiError('OFFLINE', 'Le serveur du jeu ne répond pas. Vérifiez qu’il est lancé.')
  }
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    throw new ApiError(body?.error?.code ?? 'ERROR', body?.error?.message ?? 'Erreur du serveur.')
  }
  return body as T
}

export const loadProfiles = async () =>
  (await request<{ characters: Profile[] }>('/characters')).characters

export async function createGame<V extends { version: number }>(character: CharacterId) {
  const body = await request<{
    game_id: string; session_token: string; events: GameEvent[]; state: V
  }>('/games', { method: 'POST', body: JSON.stringify({ character_id: character }) })
  const session = { gameId: body.game_id, token: body.session_token }
  sessionStorage.setItem(SESSION_KEY, JSON.stringify(session))
  savePending(session, body.state.version, body.events)
  return { session, events: body.events, state: body.state }
}

export const readGame = <V>(session: Session) =>
  request<{ state: V }>(`/games/${session.gameId}`, {}, session.token)

/** Joue un tour. Ses événements sont retenus aussitôt : un rechargement n'en perd aucun. */
export async function playTurn<V extends { version: number }>(
  session: Session, action: string, version: number,
) {
  const answer = await request<{ events: GameEvent[]; state: V }>(
    `/games/${session.gameId}/turns`,
    { method: 'POST', body: JSON.stringify({ action, expected_state_version: version }) },
    session.token,
  )
  savePending(session, answer.state.version, answer.events)
  return answer
}

/** Joue une intention structurée sur les étages 3-4 (même partie, même version). */
export async function playPlan(
  session: Session, plan: Record<string, unknown>, version: number,
): Promise<{ events: Array<Record<string, unknown>>; state: { version: number } }> {
  return request(
    `/games/${session.gameId}/plan`,
    { method: 'POST', body: JSON.stringify({ plan, expected_state_version: version }) },
    session.token,
  )
}

export function savedSession(): Session | null {
  try {
    return JSON.parse(sessionStorage.getItem(SESSION_KEY) ?? 'null') as Session | null
  } catch {
    return null
  }
}

export const forgetSession = () => {
  sessionStorage.removeItem(SESSION_KEY)
  sessionStorage.removeItem(PENDING_KEY)
}

/** Retient ce qu'il reste à raconter, pour ne rien perdre si la page est rechargée. */
export function savePending(session: Session, version: number, events: GameEvent[]): void {
  if (events.length === 0) sessionStorage.removeItem(PENDING_KEY)
  else sessionStorage.setItem(PENDING_KEY, JSON.stringify({ gameId: session.gameId, version, events }))
}

/** Événements encore à raconter pour cet état exact de la partie. */
export function pendingEvents(session: Session, version: number): GameEvent[] {
  try {
    const saved = JSON.parse(sessionStorage.getItem(PENDING_KEY) ?? 'null') as
      { gameId: string; version: number; events?: GameEvent[] } | null
    return saved?.gameId === session.gameId && saved.version === version ? saved.events ?? [] : []
  } catch {
    return []
  }
}
