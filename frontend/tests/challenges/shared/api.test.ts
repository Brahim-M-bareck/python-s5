import { afterEach, describe, expect, it, vi } from 'vitest'
import { createGame, pendingEvents, playTurn } from '../../../src/features/challenges_floors/shared/api'

const event = (type: string, text: string | null = null) =>
  ({ type, actor: null, target: null, text, data: {} })

/** Remplace le serveur et le stockage du navigateur. */
function fake(body: unknown) {
  const store = new Map<string, string>()
  vi.stubGlobal('sessionStorage', {
    getItem: (key: string) => store.get(key) ?? null,
    setItem: (key: string, value: string) => store.set(key, value),
    removeItem: (key: string) => store.delete(key),
  })
  vi.stubGlobal('fetch', async () => new Response(JSON.stringify(body), { status: 200 }))
}

afterEach(() => vi.unstubAllGlobals())

describe('événements en attente', () => {
  it('retient tout un tour dès la réponse, y compris les faits racontés par le jeu', async () => {
    const session = { gameId: 'g', token: 't' }
    const events = [event('file_kept'), event('line', 'Bonjour.'), event('scene', 'photo')]
    fake({ events, state: { version: 4 } })
    await playTurn(session, 'wait', 3)
    expect(pendingEvents(session, 4)).toEqual(events)
  })

  it('ignore ce qui appartient à un autre état ou à une autre partie', async () => {
    const session = { gameId: 'g', token: 't' }
    fake({ events: [event('line', 'Bonjour.')], state: { version: 4 } })
    await playTurn(session, 'wait', 3)
    expect(pendingEvents(session, 5)).toEqual([])
    expect(pendingEvents({ gameId: 'autre', token: 't' }, 4)).toEqual([])
  })

  it('retient aussi l’introduction d’une nouvelle partie', async () => {
    fake({ game_id: 'g', session_token: 't', events: [event('scene', 'dark')], state: { version: 1 } })
    const { session } = await createGame<{ version: number }>('victor')
    expect(pendingEvents(session, 1)).toHaveLength(1)
  })
})
