import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { renderToStaticMarkup } from 'react-dom/server'
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest'
import { describe as told, note } from '../../../src/features/challenges_floors/floor_06/describe'
import { PlayerCard, TopBar } from '../../../src/features/challenges_floors/floor_06/Hud'
import { SummaryScreen } from '../../../src/features/challenges_floors/floor_06/SummaryScreen'
import type { FloorSixView, GameEvent } from '../../../src/features/challenges_floors/floor_06/types'
import { knows, setLanguage, type Language } from '../../../src/features/challenges_floors/shared/language'

const text = (fr: string) => ({ fr, en: `[en] ${fr}`, ar: `[ar] ${fr}` })
const character = (id: 'victor' | 'lena' | 'adrian' | 'emma', shielded: boolean, gone = false) => ({
  id, name: text(id), integrity: 100, points: 3, eliminated: gone, protected: shielded,
  impression: id === 'emma' ? null : 'NEUTRAL' as const,
})

function view(finished = false): FloorSixView {
  return {
    floor: 6, version: 71, phase: finished ? 'finished' : 'play', turn: 2, max_turns: 6, solo: false,
    rule: text('Il y a une protection de moins…'), stakes: text('Après 6 tours…'), player: 'emma',
    characters: [character('victor', true), character('lena', false), character('adrian', false, true), character('emma', true)],
    stock: 1,
    fund: { amount: 4, price: 6, funded: 0, max: 1, left: 0, contributions: [{ id: 'lena', amount: 4 }] },
    protections: [{ id: 'victor', by: 'victor', source: 'stock', turn: 1 }, { id: 'emma', by: 'lena', source: 'stock', turn: 1 }],
    claimed: true, tokens: 1, credits: 3, options: [], can_continue: false,
    summary: finished ? {
      title: text('Réussite'), facts: [text('Le sas s’est ouvert au tour 3.')], success: true, game_over: false,
      integrity: { emma: { before: 100, after: 100 } }, eliminated: [],
    } : null,
  }
}

beforeAll(() => {
  vi.stubGlobal('document', { documentElement: {}, fonts: { add: () => undefined } })
  vi.stubGlobal('FontFace', class { load() { return Promise.resolve(this) } })
  vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) })
})
afterAll(() => vi.unstubAllGlobals())

describe('écran de l’étage 6', () => {
  it.each<Language>(['fr', 'en', 'ar'])('montre stock, fonds et protections en %s', (language) => {
    setLanguage(language)
    const html = renderToStaticMarkup(<><TopBar view={view()} notes={[]} /><PlayerCard view={view()} /></>)
    if (language === 'fr') {
      expect(html).toMatch(/Distributeur\s:\s1/)
      expect(html).toMatch(/Fonds\s:\s4 sur 6/)
      expect(html).toContain('Protégée par Lena')
    }
    if (language === 'en') expect(html).toContain('Fund: 4 of 6')
    if (language === 'ar') {
      expect(html).toMatch(/[\u0600-\u06ff]/)
      expect(html).toContain('محميّة') // Emma : accord féminin
    }
  })

  it('affiche le bilan et ne permet de monter que sur autorisation du serveur', () => {
    setLanguage('fr')
    const v = view(true)
    const climb = async () => undefined
    v.can_continue = true
    const html = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} onContinue={climb} />)
    expect(html).toContain('100 → 100')
    expect(html).toContain('Monter à l’étage 7')
    v.can_continue = false
    expect(renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} onContinue={climb} />))
      .not.toContain('Monter à l’étage 7')
    v.can_continue = true
    v.summary!.game_over = true
    expect(renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} onContinue={climb} />))
      .not.toContain('Monter à l’étage 7')
  })

  it('attend le joueur sur les faits importants et note les autres', () => {
    const paid: GameEvent = { type: 'fund_contribution', actor: 'lena', target: null, text: text('Lena verse 4'), data: {} }
    const lost: GameEvent = { type: 'integrity_lost', actor: 'lena', target: null, text: null, data: { amount: 35 } }
    expect(told(paid)).toBeNull()
    expect(note(paid, 'emma')?.fr).toBe('Lena verse 4')
    expect(note(lost, 'emma')?.fr).toBe('Lena perd 35 d’intégrité.')
    expect(told({ ...paid, type: 'protected' })?.fr).toBe('Lena verse 4')
  })
})

describe('catalogue de l’étage 6', () => {
  const SOURCES = join(import.meta.dirname, '../../../src/features/challenges_floors')
  const FILES = ['floor_06/Hud.tsx', 'floor_06/SummaryScreen.tsx', 'floor_06/describe.ts', 'floor_06/FloorSix.tsx',
    'floor_05/SummaryScreen.tsx']

  it('connaît chaque phrase française écrite par l’écran', () => {
    const missing = FILES.flatMap((file) => {
      const source = readFileSync(join(SOURCES, file), 'utf8')
      const calls = [...source.matchAll(/\b(?:say|tr)\(\s*'([^']+)'/g)].map((m) => m[1])
      // Les noms de classes et d'humeurs (`lamp lit`, `angry`) ne sont pas des phrases.
      const choices = [...source.matchAll(/[?:] '([^']+)'/g)].map((m) => m[1]).filter((word) => !/^[a-z ]+$/.test(word))
      const table = [...source.matchAll(/^\s+\w+: '([^']+)',?/gm)].map((m) => m[1])
      return [...calls, ...choices, ...table].filter((french) => !knows(french)).map((french) => `${file}: ${french}`)
    })
    expect(missing).toEqual([])
  })

  it('n’écrit pas d’arabe dans le code des écrans', () => {
    for (const file of FILES) expect(readFileSync(join(SOURCES, file), 'utf8'), file).not.toMatch(/[\u0600-\u06ff]/)
  })
})
