/**
 * Les trois langues de la page : français, anglais et arabe.
 *
 * Une phrase existe toujours dans les trois langues à la fois : le serveur l'envoie ainsi, et
 * `tr` fabrique de même celles de la page à partir des dictionnaires de `translations/`. La
 * langue n'est choisie qu'à l'affichage, par `say`. On peut donc la changer au milieu d'un
 * dialogue sans rien redemander au serveur.
 *
 * Un modèle s'écrit comme dans `common/text.py` : « {nom} » est remplacé par une valeur,
 * « [nom:venu|venue] » s'accorde avec un prénom, « [count=1:un|plusieurs] » avec un nombre.
 */

import { useCallback, useSyncExternalStore } from 'react'
import { DICTIONARIES } from '../translations'
import { SERVER } from './server'

export type Language = 'fr' | 'en' | 'ar'
/** Une phrase dans les trois langues. */
export type Text = Record<Language, string>
/** Ce que l'on peut afficher : une phrase complète, ou sa version française. */
export type Sayable = Text | string
export type Params = Record<string, Sayable | number>

export const LANGUAGES: { id: Language; name: string; short: string }[] = [
  { id: 'ar', name: 'العربية', short: 'عربي' },
  { id: 'fr', name: 'Français', short: 'FR' },
  { id: 'en', name: 'English', short: 'EN' },
]

// ------------------------------------------------------------------- phrases

const NO_BREAK = '\u00a0'

/**
 * Typographie française : l'espace devient insécable avant « ? ! : ; » et à l'intérieur des
 * guillemets, et l'apostrophe devient courbe. Le serveur fait de même (`common/text.py`).
 */
export const typeset = (text: string): string =>
  text.replace(/'/g, '’').replace(/ ([?!:;»])/g, `${NO_BREAK}$1`).replace(/« /g, `«${NO_BREAK}`)

const TEXTS = new Map(DICTIONARIES.flatMap((texts) =>
  Object.entries(texts).map(([french, others]) => [typeset(french), others] as const)))
const FEMININE = ['Lena', 'Emma']

/** Vrai si la page sait traduire cette phrase française. */
export const knows = (french: string) => TEXTS.has(typeset(french))

/** Remplit un modèle déjà écrit dans une langue. Les valeurs sont traduites aussi. */
function fill(template: string, params: Params, language: Language): string {
  return template
    .replace(/\[(\w+)(?:=(\w+))?:([^|\]]*)\|([^\]]*)\]/g, (_, key, expected, first, second) => {
      const value = String(params[key] ?? '')
      return (expected ? value === expected : !FEMININE.includes(value)) ? first : second
    })
    .replace(/\{(\w+)\}/g, (_, key) => {
      const value = params[key]
      return typeof value === 'number' ? String(value) : tr(value ?? '')[language]
    })
}

/** Fabrique une phrase : `tr('{name} passe.', { name: 'Emma' })`. */
export function tr(text: Sayable, params: Params = {}): Text {
  if (typeof text !== 'string') return text
  const french = typeset(text)
  const [english, arabic] = TEXTS.get(french) ?? [french, french]
  return {
    fr: typeset(fill(french, params, 'fr')), en: fill(english, params, 'en'), ar: fill(arabic, params, 'ar'),
  }
}

/** Écrit « Emma, Lena et Victor ». */
export function listing(items: Sayable[]): Text {
  const last = items.at(-1) ?? ''
  if (items.length < 2) return tr(last)
  const first = items.slice(0, -1).reduce((list, item) => tr('{list}, {item}', { list, item }))
  return tr('{list} et {last}', { list: first, last })
}

/** Met des phrases bout à bout. */
export const together = (sentences: Sayable[]): Text =>
  sentences.slice(1).reduce<Text>((a, b) => tr('{a} {b}', { a, b }), tr(sentences[0] ?? ''))

/** En arabe, « +2 » s'écrirait « 2+ » : on isole le nombre et son signe. */
const isolate = (text: string) => text.replace(/[+−]\d+/g, '\u2066$&\u2069')

// ------------------------------------------------------------- langue choisie

const STORAGE_KEY = 'axiome.language'
const listeners = new Set<() => void>()
let current: Language = saved()

function saved(): Language {
  try {
    const choice = localStorage.getItem(STORAGE_KEY)
    return LANGUAGES.find(({ id }) => id === choice)?.id ?? 'fr'
  } catch {
    return 'fr' // stockage refusé par le navigateur : le jeu marche quand même
  }
}

export const language = (): Language => current

/** Prévient à chaque changement de langue. Retourne de quoi arrêter. */
export function onLanguageChange(listener: () => void): () => void {
  listeners.add(listener)
  return () => { listeners.delete(listener) }
}

export function setLanguage(choice: Language): void {
  current = choice
  try {
    localStorage.setItem(STORAGE_KEY, choice)
  } catch { /* le choix ne vaudra que pour cette page */ }
  applyLanguage()
  listeners.forEach((listener) => listener())
}

/** Indique au navigateur la langue et le sens de lecture de la page. */
export function applyLanguage(): void {
  document.documentElement.lang = current
  document.documentElement.dir = current === 'ar' ? 'rtl' : 'ltr'
  if (current === 'ar') loadArabicFont()
}

let fontAsked = false

/** L'écriture arabe n'est chargée que si on la demande. Les noms de la pièce sont alors redessinés. */
function loadArabicFont(): void {
  if (fontAsked) return
  fontAsked = true
  const files = [['400', 'regular'], ['700', 'bold']]
  const faces = files.map(([weight, file]) => new FontFace(
    'Amiri', `url(${SERVER}/media/fonts/amiri-arabic-${file}.woff2)`,
    { weight, unicodeRange: 'U+0600-06FF, U+200C-200F, U+FB50-FDFF, U+FE70-FEFC' },
  ))
  faces.forEach((face) => document.fonts.add(face))
  void Promise.all(faces.map((face) => face.load()))
    .then(() => listeners.forEach((listener) => listener()))
    .catch(() => { fontAsked = false }) // l'écriture arabe de l'appareil suffit en attendant
}

/** Écrit une phrase dans la langue choisie. */
export function say(text: Sayable, params?: Params): string {
  const written = tr(text, params)[current]
  return current === 'ar' ? isolate(written) : written
}

export const useLanguage = () => useSyncExternalStore(onLanguageChange, language, language)

/** Comme `say`, pour un composant : il se redessine quand la langue change. */
export function useSay(): typeof say {
  const chosen = useLanguage()
  // `chosen` est ici exprès : la fonction change avec la langue.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  return useCallback((text, params) => say(text, params), [chosen])
}
