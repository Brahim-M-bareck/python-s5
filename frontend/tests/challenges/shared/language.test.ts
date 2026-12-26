import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import * as floorOne from '../../../src/features/challenges_floors/floor_01/describe'
import * as floorTwo from '../../../src/features/challenges_floors/floor_02/describe'
import { knows, listing, tr, type Text } from '../../../src/features/challenges_floors/shared/language'
import type { CharacterId, GameEvent } from '../../../src/features/challenges_floors/shared/types'
import { DICTIONARIES } from '../../../src/features/challenges_floors/translations'

const SOURCES = join(import.meta.dirname, '../../../src/features/challenges_floors')
const WHO: CharacterId[] = ['victor', 'lena', 'adrian', 'emma']
const FRENCH_ONLY = ['Français', 'd’'] // nom d'une langue, et élision absente des autres langues
const blanks = (text: string) => new Set([...text.matchAll(/[{[](\w+)/g)].map((match) => match[1]))

/** Code de la page sans ses commentaires, sauf les dictionnaires. */
const code = readdirSync(SOURCES, { recursive: true, encoding: 'utf8' })
  .filter((file) => /\.tsx?$/.test(file) && !file.startsWith('translations'))
  .map((file) => ({
    file,
    text: readFileSync(join(SOURCES, file), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|\s)\/\/.*$/gm, ''),
  }))

describe('traductions de la page', () => {
  it('connaît chaque phrase française écrite dans le code', () => {
    const missing = code.flatMap(({ file, text }) => [...text.matchAll(/'([^'\n]+)'/g)]
      .map(([, literal]) => literal)
      .filter((literal) => /[À-ÿ’«]|^[A-Z][a-z]+ [a-z]|\{\w+\}/.test(literal) && !knows(literal) && !FRENCH_ONLY.includes(literal))
      .map((literal) => `${file} : ${literal}`))
    expect(missing).toEqual([])
  })

  it('n’écrit aucune phrase directement dans la mise en page', () => {
    for (const { file, text } of code.filter(({ file }) => file.endsWith('.tsx'))) {
      expect([...text.matchAll(/>[^<>{}=]*[À-ÿ’][^<>{}]*</g)].map(([found]) => found), file).toEqual([])
    }
  })

  it('n’utilise que des mots que la phrase française connaît', () => {
    const extra = new Set(['name', 'you', 'who', 'target'])
    for (const [french, others] of DICTIONARIES.flatMap((texts) => Object.entries(texts))) {
      for (const text of others) {
        for (const blank of blanks(text)) expect(blanks(french).has(blank) || extra.has(blank), text).toBe(true)
      }
    }
  })

  it('accorde, compte et énumère dans les trois langues', () => {
    expect(tr('{name} est [name:sauvé|sauvée].', { name: 'Emma' })).toEqual({
      fr: 'Emma est sauvée.', en: 'Emma is saved.', ar: 'نجت إيما.',
    })
    expect(listing(['Vous', 'Lena', 'Victor'])).toEqual({
      fr: 'Vous, Lena et Victor', en: 'You, Lena and Victor', ar: 'أنت، لينا وفيكتور',
    })
  })
})

/** Tous les événements que la page raconte, avec toutes leurs variantes utiles. */
const title = { fr: 'Photographie', en: 'Photograph', ar: 'صورة فوتوغرافية' }
const TYPES = [
  'whisper', 'wrist_shown', 'inspected', 'fragment_hidden', 'lock_complete', 'pass_refused', 'lever_refused', 'darkness',
  'door_shut', 'nobody_came', 'returner_refused', 'holder_saved', 'last_call', 'eliminated', 'points', 'locker_opened',
  'lever_inspected', 'fragment_rejected', 'passed', 'lever_retaken', 'came_back', 'stayed', 'empty_chair', 'file_read',
  'file_kept', 'file_returned', 'file_shredded', 'examined', 'announced', 'gesture', 'deposited', 'withdrawn', 'action_lost',
  'claim_disproved', 'archived', 'floor_solved', 'shadow_box', 'votes_counted', 'word_broken',
]
const REASONS = [
  'nobody_holds', 'tie', 'locker', 'wrong_code', 'lie', 'insert', 'holder', 'hiding', 'return', 'door_shut', 'failure',
  'broken_promise', 'deposit', 'sign', 'exposed', 'word',
]

describe('événements racontés en trois langues', () => {
  it('ne laisse ni trou, ni phrase française', () => {
    const seen: Text[] = []
    for (const type of TYPES) for (const actor of WHO) for (const target of WHO) for (const reason of REASONS) {
      if (actor === target) continue
      for (const flag of [true, false]) {
        const data = {
          reason: type === 'action_lost' ? title : reason, title, text: title, digits: '4821', delta: flag ? 2 : -1,
          by: flag ? ['lena', 'victor'] : ['adrian'], votes: { victor: 1, emma: 3 }, how: 'automatic', fragment: 'n',
          useless: flag, sealed: flag, is_true: flag, as_true: flag, with_n: true,
        }
        // Ces deux événements n'ont pas d'auteur : aucune phrase ne doit compter dessus.
        const author = type === 'empty_chair' || type === 'votes_counted' ? null : actor
        const event: GameEvent = { type, actor: author, target, text: type === 'lever_inspected' ? null : title, data }
        for (const tell of [floorOne.describe, floorOne.note, floorTwo.describe, floorTwo.note]) {
          const text = tell(event, 'emma')
          if (text) seen.push(text)
        }
      }
    }
    expect(seen.length).toBeGreaterThan(1000)
    for (const text of new Map(seen.map((text) => [text.fr, text])).values()) {
      expect(Object.values(text).join(''), text.fr).not.toMatch(/[{}[\]|]|undefined/)
      for (const written of Object.values(text)) expect(written, text.fr).not.toMatch(/(^| )[ .’,،:]/)
      expect(text.ar, text.fr).toMatch(/[\u0600-\u06ff]/)
      expect(text.ar.replaceAll(' N', ''), text.fr).not.toMatch(/[a-zA-Z]/)
      expect(text.en, text.fr).not.toBe(text.fr)
      expect(text.en, text.fr).not.toMatch(/[À-ÿ]/)
    }
  })
})
