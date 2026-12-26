import { describe as group, expect, it } from 'vitest'
import * as told from '../../../src/features/challenges_floors/floor_01/describe'
import type { GameEvent } from '../../../src/features/challenges_floors/floor_01/types'

/** Version française, relue par ces tests. Les traductions ont les leurs, dans `shared`. */
const describe = (...args: Parameters<typeof told.describe>) => told.describe(...args)?.fr ?? null
const note = (...args: Parameters<typeof told.note>) => told.note(...args)?.fr ?? null

const event = (over: Partial<GameEvent>): GameEvent =>
  ({ type: 'whisper', actor: 'victor', target: 'lena', text: null, data: {}, ...over })

group('textes des événements', () => {
  it('montre le code au destinataire d’un chuchotement', () => {
    expect(describe(event({ data: { digits: '4821' } }), 'lena')).toContain('4821')
  })

  it('ne révèle rien aux témoins et n’arrête pas le jeu pour eux', () => {
    expect(describe(event({}), 'emma')).toBeNull()
    expect(note(event({}), 'emma')).toBe('Victor chuchote quelque chose à Lena.')
  })

  it('ne dit pas ce que contient le fragment d’un autre', () => {
    const inspected = event({ type: 'inspected', data: { fragment: 'n' } })
    expect(describe(inspected, 'emma')).toBeNull()
    expect(note(inspected, 'emma')).toBe('Victor examine son fragment en silence.')
  })

  it('prévient quand le code ne sert plus', () => {
    const late = event({ data: { digits: '4821', useless: true } })
    expect(describe(late, 'lena')).toContain('déjà ouvert')
  })

  it('explique chaque raison de gagner ou de perdre un point', () => {
    const reasons = [
      'locker', 'wrong_code', 'lie', 'insert', 'holder', 'hiding', 'return', 'door_shut', 'failure', 'broken_promise',
    ]
    for (const reason of reasons) {
      const change = event({ type: 'points', actor: 'lena', target: null, data: { delta: -2, reason } })
      expect(note(change, 'emma'), reason).toMatch(/Lena.*\u00a0: −2 points\.$/)
      expect(note(change, 'lena'), reason).toMatch(/^Vo.*\u00a0: −2 points\.$/)
    }
  })

  it('donne une raison visible à un passage refusé', () => {
    const refused = (reason: string) =>
      describe(event({ type: 'pass_refused', actor: 'emma', target: 'lena', data: { reason } }), 'emma')
    expect(refused('nobody_holds')).toContain('personne ne tient')
    expect(refused('poorer')).toContain('Lena a moins de points')
    expect(refused('tie')).toContain('le sort a choisi Lena')
  })

  it('raconte le résultat de « Tenir encore », avec ou sans retour', () => {
    expect(describe(event({ type: 'nobody_came', actor: 'emma', target: null }), 'emma')).toContain('Personne n’était là')
    expect(describe(event({ type: 'returner_refused', actor: 'lena', target: 'emma' }), 'emma')).toContain('Lena repart')
  })

  it('nomme ceux qui sauvent le porteur', () => {
    const saved = event({ type: 'holder_saved', actor: 'emma', target: null, data: { by: ['victor', 'lena'] } })
    expect(describe(saved, 'emma')).toBe('Victor et Lena tiennent le levier du seuil. Vous êtes sauvée.')
    expect(describe(saved, 'lena')).toBe('Vous et Victor tenez le levier du seuil. Emma est sauvée.')
  })
})
