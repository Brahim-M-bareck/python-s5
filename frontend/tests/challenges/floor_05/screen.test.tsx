import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { renderToStaticMarkup } from 'react-dom/server'
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest'
import { describe as told, note } from '../../../src/features/challenges_floors/floor_05/describe'
import { PlayerCard, TopBar } from '../../../src/features/challenges_floors/floor_05/Hud'
import { SummaryScreen } from '../../../src/features/challenges_floors/floor_05/SummaryScreen'
import type { FloorFiveView, GameEvent } from '../../../src/features/challenges_floors/floor_05/types'
import { knows, setLanguage, type Language } from '../../../src/features/challenges_floors/shared/language'

const text = (fr: string) => ({ fr, en: `[en] ${fr}`, ar: `[ar] ${fr}` })
const character = (id: 'victor' | 'lena' | 'adrian' | 'emma', zone: 'A' | 'B' | null) => ({
  id, name: text(id), zone, integrity: 100, points: 5, eliminated: zone === null, impression: id === 'lena' ? null : 'NEUTRAL' as const,
})

function view(finished = false): FloorFiveView {
  return {
    floor: 5, version: 41, phase: finished ? 'finished' : 'play', turn: 3, max_turns: 10, window: 1, solo: false,
    rule: text('Chaque zone affiche le code…'), stakes: text('Si la sortie reste fermée…'), player: 'lena', zone: 'B',
    characters: [character('victor', 'A'), character('lena', 'B'), character('adrian', null), character('emma', 'A')],
    consoles: [{ id: 'console_a', zone: 'A', lit_turn: 2 }, { id: 'console_b', zone: 'B', lit_turn: null }],
    clues: [{ console: 'console_a', code: 'ALPHA-7' }],
    received: [{ code: 'BETA-9', console: 'console_b', sender: 'victor', turn: 2, status: 'refused' }],
    sent: [{ turn: 2, code: 'ALPHA-7', truthful: true }],
    options: [], can_continue: false,
    summary: finished ? {
      title: text('Réussite'), facts: [text('La sortie s’est ouverte au tour 4.')], success: true, game_over: false,
      integrity: { victor: { before: 100, after: 100 }, lena: { before: 90, after: 90 } }, eliminated: [],
    } : null,
  }
}

beforeAll(() => {
  vi.stubGlobal('document', { documentElement: {}, fonts: { add: () => undefined } })
  vi.stubGlobal('FontFace', class { load() { return Promise.resolve(this) } })
  vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) })
})
afterAll(() => vi.unstubAllGlobals())

describe('écran de l’étage 5', () => {
  it.each<Language>(['fr', 'en', 'ar'])('montre zones, lampes et codes en %s', (language) => {
    setLanguage(language)
    const html = renderToStaticMarkup(<><TopBar view={view()} notes={[]} /><PlayerCard view={view()} /></>)
    expect(html).toContain('ALPHA-7')
    expect(html).toContain('BETA-9')
    if (language === 'en') expect(html).toContain('Console A: turn 2')
    if (language === 'ar') expect(html).toMatch(/[\u0600-\u06ff]/)
    if (language === 'fr') expect(html).toContain('refusé')
  })

  it('propose de monter à l’étage 6 seulement si le serveur le permet', () => {
    setLanguage('fr')
    const climb = async () => undefined
    const html = renderToStaticMarkup(<SummaryScreen view={view(true)} onRestart={() => undefined} onContinue={climb} />)
    expect(html).toContain('100 → 100')
    expect(html).toContain('Monter à l’étage 6')
    expect(renderToStaticMarkup(<SummaryScreen view={view(true)} onRestart={() => undefined} />))
      .not.toContain('Monter à l’étage 6')
  })

  it('attend le joueur sur les faits importants et note les autres', () => {
    const lit: GameEvent = { type: 'console_lit', actor: 'emma', target: null, text: text('La console A s’allume'), data: {} }
    const lost: GameEvent = { type: 'integrity_lost', actor: 'emma', target: null, text: null, data: { amount: 25 } }
    expect(told(lit)).toBeNull()
    expect(note(lit, 'lena')?.fr).toBe('La console A s’allume')
    expect(note(lost, 'lena')?.fr).toBe('Emma perd 25 d’intégrité.')
    expect(note(lost, 'emma')?.fr).toBe('Vous perdez 25 d’intégrité.')
    expect(told({ ...lit, type: 'console_refused' })?.fr).toBe('La console A s’allume')
  })
})

describe('catalogue de l’étage 5', () => {
  const SOURCES = join(import.meta.dirname, '../../../src/features/challenges_floors')
  const FILES = ['floor_05/Hud.tsx', 'floor_05/SummaryScreen.tsx', 'floor_05/describe.ts', 'floor_05/FloorFive.tsx']

  it('connaît chaque phrase française écrite par l’écran', () => {
    const missing = FILES.flatMap((file) => {
      const source = readFileSync(join(SOURCES, file), 'utf8')
      const calls = [...source.matchAll(/\b(?:say|tr)\(\s*'([^']+)'/g)].map((m) => m[1])
      // Les noms de classes et d'humeurs (`lamp lit`, `angry`) ne sont pas des phrases.
      const ternaries = [...source.matchAll(/\? '([^']+)' : '([^']+)'/g)]
        .flatMap((m) => [m[1], m[2]]).filter((word) => !/^[a-z ]+$/.test(word))
      const table = [...source.matchAll(/^\s+\w+: '([^']+)',?/gm)].map((m) => m[1])
      return [...calls, ...ternaries, ...table].filter((french) => !knows(french)).map((french) => `${file}: ${french}`)
    })
    expect(missing).toEqual([])
  })

  it('n’écrit pas d’arabe dans le code des écrans', () => {
    for (const file of FILES) expect(readFileSync(join(SOURCES, file), 'utf8'), file).not.toMatch(/[\u0600-\u06ff]/)
  })
})
