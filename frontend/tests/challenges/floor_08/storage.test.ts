import { afterEach, describe, expect, it, vi } from 'vitest'
import { pendingEvents, playTurn, readGame, savePending } from '../../../src/features/challenges_floors/shared/api'

afterEach(() => vi.unstubAllGlobals())

describe('dossiers privés et stockage des animations', () => {
  it('conserve les notifications uniquement, jamais la projection privée, même après reload', async () => {
    const saved = new Map<string, string>()
    vi.stubGlobal('sessionStorage', {
      getItem: (key: string) => saved.get(key) ?? null,
      setItem: (key: string, value: string) => saved.set(key, value),
      removeItem: (key: string) => saved.delete(key),
    })
    const session = { gameId: 'f08-test', token: 'test-token' }
    const state = { floor: 8, version: 80, files: [{ owner: 'emma',
      title: { fr: 'PRIVATE_TITLE_FR', en: 'PRIVATE_TITLE_EN', ar: 'PRIVATE_TITLE_AR' },
      paragraphs: [{ fr: 'PRIVATE_FR', en: 'PRIVATE_EN', ar: 'PRIVATE_AR' }], public: false }] }
    const events = [{ type: 'file_read', actor: 'emma' as const, target: null,
      text: { fr: 'Notice', en: 'Notice', ar: 'إشعار' }, data: {} }]
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => ({ state, events }) }))
    const result = await playTurn<typeof state>(session, 'read_file:emma', 79)
    expect(result.state.files).toEqual(state.files)
    expect(pendingEvents(session, 80)).toEqual(events)
    savePending(session, 80, events) // même chemin que la lecture des animations de useRoom
    expect(JSON.stringify([...saved.values()])).not.toContain('PRIVATE_')
    expect((await readGame<typeof state>(session)).state.files).toEqual(state.files)
    expect(JSON.stringify([...saved.values()])).not.toContain('PRIVATE_')
    savePending(session, 80, [])
    expect(pendingEvents(session, 80)).toEqual([])
  })
})
