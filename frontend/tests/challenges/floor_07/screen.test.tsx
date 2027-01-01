import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { renderToStaticMarkup } from 'react-dom/server'
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest'
import { describe as told } from '../../../src/features/challenges_floors/floor_07/describe'
import { PlayerCard, TopBar } from '../../../src/features/challenges_floors/floor_07/Hud'
import { SummaryScreen } from '../../../src/features/challenges_floors/floor_07/SummaryScreen'
import type { FloorSevenView, GameEvent } from '../../../src/features/challenges_floors/floor_07/types'
import { Actions } from '../../../src/features/challenges_floors/shared/Actions'
import { knows, setLanguage, type Language } from '../../../src/features/challenges_floors/shared/language'

const text = (fr: string, en = fr, ar = fr) => ({ fr, en, ar })
const proof = text('Un faux code vérifié.', 'A verified false code.', 'رمز زائف تم التحقق منه.')

function view(finished = false): FloorSevenView {
  return {
    floor: 7, version: 76, phase: finished ? 'finished' : 'play', period: 'deliberation',
    turn: 1, max_turns: 6, solo: false, player: 'emma', credits: 5, can_continue: false,
    rule: text('Règle', 'Rule', 'القاعدة'), stakes: text('Sanction', 'Penalty', 'العقوبة'),
    characters: (['victor', 'lena', 'adrian', 'emma'] as const).map((id) => ({
      id, name: text(id), integrity: 100, points: 5, eliminated: false, impression: null,
    })),
    known_evidence: [{ id: 'f5ve', description: proof }], public_evidence: [],
    options: [{ id: 'present_evidence:f5ve', label: text('Présenter', 'Present', 'عرض'),
      hint: proof, place: 'terminal', target: null }],
    summary: finished ? {
      title: text('Aucun verdict.', 'No verdict.', 'لا حكم.'), facts: [], success: true, game_over: false,
      convicted: null, eliminated: [], integrity: { emma: { before: 100, after: 100 } },
    } : null,
  }
}

beforeAll(() => {
  vi.stubGlobal('document', { documentElement: {}, fonts: { add: () => undefined } })
  vi.stubGlobal('FontFace', class { load() { return Promise.resolve(this) } })
  vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) })
})
afterAll(() => vi.unstubAllGlobals())

describe('écran du Tribunal', () => {
  it.each<Language>(['fr', 'en', 'ar'])('affiche uniquement les preuves reçues en %s', (language) => {
    setLanguage(language)
    const v = view()
    const html = renderToStaticMarkup(<>
      <TopBar view={v} notes={[]} /><PlayerCard view={v} />
      <Actions options={v.options} onHover={() => undefined} onChoose={async () => undefined} />
    </>)
    expect(html).toContain(proof[language])
    if (language === 'fr') expect(html).toMatch(/Preuves publiques\s:\s0/)
    if (language === 'en') expect(html).toContain('Public evidence: 0')
    if (language === 'ar') {
      expect(html).toContain('الأدلة المعلنة: 0')
      expect(document.documentElement.dir).toBe('rtl')
    } else expect(document.documentElement.dir).toBe('ltr')
    const empty = { ...v, known_evidence: [], options: [] }
    expect(renderToStaticMarkup(<PlayerCard view={empty} />)).not.toContain(proof[language])
  })

  it.each<Language>(['fr', 'en', 'ar'])('affiche la publication, puis le scrutin en %s', (language) => {
    setLanguage(language)
    const v = view()
    v.period = 'ballot'
    v.turn = 6
    v.known_evidence = []
    v.public_evidence = [{ id: 'f5ve', description: proof, target_id: 'victor' }]
    const html = renderToStaticMarkup(<TopBar view={v} notes={[]} />)
    expect(html).toContain(proof[language])
    expect(html).toContain({ fr: 'Scrutin secret', en: 'Secret ballot', ar: 'اقتراع سري' }[language])
  })

  it.each<Language>(['fr', 'en', 'ar'])('affiche le verdict et respecte l’autorisation 7→8 en %s', (language) => {
    setLanguage(language)
    const v = view(true)
    const html = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} />)
    expect(html).toContain(v.summary!.title[language])
    expect(html).toContain('100 → 100')
    expect(html.match(/<button/g)).toHaveLength(4) // trois langues et recommencer
    expect(html).not.toContain('f5ve')
    v.can_continue = true
    const allowed = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} onContinue={async () => undefined} />)
    expect(allowed.match(/<button/g)).toHaveLength(5)
    expect(allowed).toContain({ fr: 'Monter à l’étage 8', en: 'Go up to floor 8', ar: 'الصعود إلى الطابق الثامن' }[language])
    v.summary!.game_over = true
    const eliminated = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} onContinue={async () => undefined} />)
    expect(eliminated.match(/<button/g)).toHaveLength(4)
  })

  it('accorde le verdict féminin et signale la fin pour le joueur éliminé', () => {
    setLanguage('ar')
    const v = view(true)
    v.summary!.convicted = 'emma'
    expect(renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} />)).toContain('مُدانة')
    v.summary!.game_over = true
    v.characters[3].eliminated = true
    const html = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} />)
    expect(html).toContain('انتهت مشاركتك في التجربة.')
    expect(html).not.toContain('الطابق الثامن لم')
  })

  it('ne raconte que les événements publics autorisés', () => {
    const event: GameEvent = { type: 'verdict', actor: null, target: null, text: proof, data: {} }
    expect(told(event)).toEqual(proof)
    expect(told({ ...event, type: 'vote' })).toBeNull()
    expect(told({ ...event, type: 'evidence_presented' })).toEqual(proof)
  })
})

describe('catalogue du Tribunal', () => {
  const root = join(import.meta.dirname, '../../../src/features/challenges_floors/floor_07')
  const files = ['FloorSeven.tsx', 'Hud.tsx', 'SummaryScreen.tsx', 'describe.ts']
  it('traduit chaque texte français de l’écran', () => {
    const missing = files.flatMap((file) => {
      const source = readFileSync(join(root, file), 'utf8')
      const calls = [...source.matchAll(/\b(?:say|tr)\(\s*'([^']+)'/g)].map((m) => m[1])
      const choices = [...source.matchAll(/[?:] '([^']+)'/g)].map((m) => m[1]).filter((s) => !/^[a-z ]+$/.test(s))
      return [...calls, ...choices].filter((s) => !knows(s))
    })
    expect(missing).toEqual([])
    expect(knows('Le Tribunal')).toBe(true)
  })
  it('garde l’arabe dans les catalogues', () => {
    for (const file of files) expect(readFileSync(join(root, file), 'utf8')).not.toMatch(/[\u0600-\u06ff]/)
  })
})
