import { afterEach, expect, it, vi } from 'vitest'
import { playPlan } from '../../../src/features/challenges_floors/shared/api'

afterEach(() => vi.unstubAllGlobals())

it('offers then requests using the same authenticated game and returned version', async () => {
  const fetch = vi.fn()
    .mockResolvedValueOnce(new Response(JSON.stringify({ events: [], state: { version: 11 } })))
    .mockResolvedValueOnce(new Response(JSON.stringify({
      events: [{ type: 'TALK_REPLY', reply: { clue: { text: 'تلميح خاص' } } }],
      state: { version: 12 },
    })))
  vi.stubGlobal('fetch', fetch)
  const setItem = vi.fn()
  vi.stubGlobal('sessionStorage', { setItem })
  const session = { gameId: 'continuous-game', token: 'session-token' }
  const offer = { kind: 'talk', target: 'adrian', topic: 'offer_clue' }
  const offered = await playPlan(session, offer, 10)
  const request = { kind: 'talk', target: 'adrian', topic: 'request_clue' }
  await playPlan(session, request, offered.state.version)
  for (const [index, plan] of [offer, request].entries()) {
    const [url, init] = fetch.mock.calls[index]
    expect(url).toBe('/api/v1/games/continuous-game/plan')
    expect(init.headers.Authorization).toBe('Bearer session-token')
    expect(JSON.parse(init.body)).toEqual({ plan, expected_state_version: 10 + index })
  }
  expect(setItem).not.toHaveBeenCalled()
})
