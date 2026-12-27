import { describe as group, expect, it } from 'vitest'
import * as told from '../../../src/features/challenges_floors/floor_02/describe'
import type { GameEvent } from '../../../src/features/challenges_floors/floor_02/types'

/** Version française, relue par ces tests. Les traductions ont les leurs, dans `shared`. */
const describe = (...args: Parameters<typeof told.describe>) => told.describe(...args)?.fr ?? null
const note = (...args: Parameters<typeof told.note>) => told.note(...args)?.fr ?? null

const event = (over: Partial<GameEvent>): GameEvent =>
  ({ type: 'action_lost', actor: 'emma', target: null, text: null, data: {}, ...over })
const lost = event({ data: { title: 'Photographie', reason: 'Victor l’a déposée en premier.' } })

group('textes des événements de l’étage 2', () => {
  it('explique au joueur pourquoi son action n’a rien fait', () => {
    expect(describe(lost, 'emma')).toBe('Trop tard\u00a0: Photographie. Victor l’a déposée en premier.')
  })

  it('ne raconte pas les actions perdues des autres', () => {
    expect(describe(lost, 'lena')).toBeNull()
  })

  it('n’accorde jamais un verdict au mauvais genre', () => {
    const announced = event({ type: 'announced', data: { title: 'Photographie', as_true: false } })
    expect(describe(announced, 'lena')).toBe('Emma déclare\u00a0: «\u00a0Photographie\u00a0: un faux.\u00a0»')
  })

  it('affiche la légende de la photographie', () => {
    const caption = event({ type: 'caption', actor: null, text: 'Une horloge : 03:17.' })
    expect(describe(caption, 'emma')).toBe('Une horloge\u00a0: 03:17.')
  })

  it('ne montre pas ce qu’un autre a lu', () => {
    expect(describe(event({ type: 'examined', data: { title: 'Photographie' } }), 'lena')).toBeNull()
  })

  it('annonce une parole démentie par l’archiviste', () => {
    const disproved = event({ type: 'claim_disproved', data: { title: 'Photographie' } })
    expect(describe(disproved, 'emma')).toContain('vous contredire')
    expect(describe(disproved, 'lena')).toContain('contredire Emma')
  })

  it('dit qui signe et le verdict d’une vérité', () => {
    const data = { title: 'Photographie', text: 'Cinq personnes.', is_true: true }
    const archived = event({ type: 'archived', data })
    const verdict = 'Photographie. L’archiviste\u00a0: «\u00a0Authentique.\u00a0» Cinq personnes.'
    expect(describe(archived, 'lena')).toBe(`Emma signe\u00a0: ${verdict}`)
    expect(describe(archived, 'emma')).toBe(`Vous signez\u00a0: ${verdict}`)
    expect(describe({ ...archived, actor: null }, 'emma')).toBe(verdict)
  })

  it('laisse l’archiviste annoncer lui-même un faux', () => {
    const data = { title: 'Acte de décès', text: 'Quatre témoins.', is_true: false }
    expect(describe(event({ type: 'archived', data }), 'lena')).not.toContain('Authentique')
  })

  it('annonce les totaux du vote, du plus haut au plus bas', () => {
    const votes = { victor: 1, lena: 0, adrian: 3, emma: 2 }
    expect(describe(event({ type: 'votes_counted', actor: null, data: { votes } }), 'emma'))
      .toBe('Les voix sont comptées. Adrian\u00a0: 3 voix. Vous\u00a0: 2 voix. Victor\u00a0: 1 voix.')
  })

  it('affiche la déclaration publique avant le vote', () => {
    const opened = event({ type: 'vote_opened', actor: null, text: 'C’était un faux.' })
    expect(describe(opened, 'emma')).toBe('C’était un faux.')
  })

  it('nomme la personne absente, avec l’élision', () => {
    const chair = (target: 'emma' | 'victor') => describe(event({ type: 'empty_chair', actor: null, target }), 'lena')
    expect(chair('emma')).toContain('celle d’Emma')
    expect(chair('victor')).toContain('celle de Victor')
    const shredded = event({ type: 'file_shredded', actor: 'victor', target: 'adrian' })
    expect(describe(shredded, 'lena')).toContain('le dossier d’Adrian')
  })

  it('donne une raison à chaque variation de points', () => {
    for (const reason of ['deposit', 'sign', 'exposed', 'word', 'failure']) {
      const change = event({ type: 'points', data: { delta: -2, total: 3, reason } })
      expect(note(change, 'lena'), reason).toMatch(/Emma.*\u00a0: −2 points\.$/)
      expect(note(change, 'emma'), reason).toMatch(/^Vo.*\u00a0: −2 points\.$/)
    }
    expect(note(event({ type: 'points', data: { delta: 0, reason: 'sign' } }), 'emma')).toBeNull()
  })
})
