import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { renderToStaticMarkup } from 'react-dom/server'
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest'
import { describe as told, note } from '../../../src/features/challenges_floors/floor_08/describe'
import { ReadingArea, TopBar } from '../../../src/features/challenges_floors/floor_08/Hud'
import { SummaryScreen } from '../../../src/features/challenges_floors/floor_08/SummaryScreen'
import type { FloorEightView, GameEvent } from '../../../src/features/challenges_floors/floor_08/types'
import { knows, setLanguage, type Language } from '../../../src/features/challenges_floors/shared/language'

const text = (fr: string, en = fr, ar = fr) => ({ fr, en, ar })

function view(): FloorEightView {
  return {
    floor: 8, version: 80, phase: 'play', turn: 2, max_turns: 8, solo: false, player: 'emma',
    credits: 5, can_continue: false, rule: text('Règle'), stakes: text('Pénalité'),
    characters: (['victor', 'lena', 'adrian', 'emma'] as const).map((id) => ({
      id, name: text(id), integrity: 100, points: 5, eliminated: false, impression: null,
    })),
    stations: [{ id: 'station_emma', owner: 'emma', activated: true, fragment: text('FRAGMENT_PUBLIC') }],
    required_activations: 3, grants: [], files: [], options: [], summary: null,
  }
}

beforeAll(() => {
  vi.stubGlobal('document', { documentElement: {}, fonts: { add: () => undefined } })
  vi.stubGlobal('FontFace', class { load() { return Promise.resolve(this) } })
  vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) })
})
afterAll(() => vi.unstubAllGlobals())

describe('La Vérité', () => {
  it.each<Language>(['fr', 'en', 'ar'])('affiche uniquement les dossiers reçus en %s', (language) => {
    setLanguage(language)
    const v = view()
    v.files = [{ owner: 'emma', title: text('Titre', 'Title', 'عنوان'), public: false,
      paragraphs: [text('AUTORISÉ_FR', 'AUTHORIZED_EN', 'مصرح_بالعرض')] }]
    const html = renderToStaticMarkup(<ReadingArea view={v} />)
    expect(html).toContain(v.files[0].paragraphs[0][language])
    expect(html).toContain({ fr: 'Lecture privée', en: 'Private reading', ar: 'قراءة خاصة' }[language])
    expect(document.documentElement.dir).toBe(language === 'ar' ? 'rtl' : 'ltr')
    v.files = []
    const sealed = renderToStaticMarkup(<ReadingArea view={v} />)
    expect(sealed).not.toContain('AUTORISÉ_FR')
    expect(sealed).not.toContain('AUTHORIZED_EN')
    expect(sealed).not.toContain('مصرح_بالعرض')
    expect(sealed).toContain({ fr: 'Aucun dossier', en: 'No read or published dossiers', ar: 'لا دوسيهات' }[language])
  })

  it.each<Language>(['fr', 'en', 'ar'])('affiche les fragments et les publications sans inventer un dossier en %s', (language) => {
    setLanguage(language)
    const v = view()
    expect(renderToStaticMarkup(<TopBar view={v} notes={[]} />)).toContain('FRAGMENT_PUBLIC')
    expect(renderToStaticMarkup(<ReadingArea view={v} />)).not.toContain('FRAGMENT_PUBLIC')
    v.files = [{ owner: 'victor', title: text('TITRE_PUBLIC'), public: true, paragraphs: [text('CONTENU_PUBLIC')] }]
    v.grants = [{ owner: 'emma', grantee: 'lena' }]
    const html = renderToStaticMarkup(<ReadingArea view={v} />)
    expect(html).toContain('CONTENU_PUBLIC')
    expect(html).toContain(language === 'ar' ? 'معلن' : 'Public')
    if (language === 'ar') expect(html).toContain('تسمح')
  })

  it('échappe les contenus reçus plutôt que de les interpréter comme HTML', () => {
    setLanguage('fr')
    const v = view()
    v.files = [{ owner: 'emma', title: text('<script>'), public: false, paragraphs: [text('<img onerror="secret()">')] }]
    const html = renderToStaticMarkup(<ReadingArea view={v} />)
    expect(html).toContain('&lt;script&gt;')
    expect(html).toContain('&lt;img')
    expect(html).not.toContain('<script>')
  })

  it.each([true, false])('garde le bilan lisible, sans étage 9 fictif (succès=%s)', (success) => {
    setLanguage('ar')
    const v = view()
    v.phase = 'finished'
    v.summary = { title: text('Bilan'), success, game_over: false, eliminated: [],
      integrity: { emma: { before: 100, after: success ? 100 : 80 } } }
    v.files = [{ owner: 'emma', title: text('AUTORISÉ'), public: false, paragraphs: [text('LECTURE_CONSERVÉE')] }]
    const html = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} />)
    expect(html).toContain('LECTURE_CONSERVÉE')
    expect(html).toContain('الطابق التاسع لم')
    expect(html.match(/<button/g)).toHaveLength(4)
    v.summary.game_over = true
    v.files = [] // projection serveur : dossier désormais scellé
    const eliminated = renderToStaticMarkup(<SummaryScreen view={v} onRestart={() => undefined} />)
    expect(eliminated).toContain('انتهت مشاركتك')
    expect(eliminated).not.toContain('الطابق التاسع لم')
    expect(eliminated).not.toContain('LECTURE_CONSERVÉE')
  })

  it('raconte les activations mais ne transforme pas une lecture en dialogue public', () => {
    const event: GameEvent = { type: 'file_read', actor: 'emma', target: null, text: text('NOTICE'), data: {} }
    expect(told(event)).toBeNull()
    expect(note(event)).toEqual(text('NOTICE'))
    expect(told({ ...event, type: 'station_activated' })).toEqual(text('NOTICE'))
    expect(told({ ...event, type: 'unknown' })).toBeNull()
  })

  it('traduit les textes UI sans arabe ou dossier codé dans les composants', () => {
    const root = join(import.meta.dirname, '../../../src/features/challenges_floors/floor_08')
    for (const file of ['FloorEight.tsx', 'Hud.tsx', 'SummaryScreen.tsx', 'describe.ts']) {
      const source = readFileSync(join(root, file), 'utf8')
      expect(source).not.toMatch(/[\u0600-\u06ff]/)
      const calls = [...source.matchAll(/\bsay\(\s*'([^']+)'/g)].map((m) => m[1])
      const choices = [...source.matchAll(/[?:]\s+'([^']+)'/g)].map((m) => m[1]).filter((s) => !/^[a-z ]+$/.test(s))
      expect([...calls, ...choices].filter((s) => !knows(s))).toEqual([])
    }
    expect(knows('La Vérité')).toBe(true)
  })
})
