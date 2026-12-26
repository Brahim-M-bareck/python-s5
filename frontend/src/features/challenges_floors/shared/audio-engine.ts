/**
 * Moteur sonore du jeu (Web Audio) : chargement, variantes, boucles, réverbération et niveaux.
 * Il ne connaît ni les règles ni l'histoire. Le vocabulaire du jeu est dans `sound.ts`.
 *
 * Trajet du son :
 *   effets ─────────────┬─> sortie ─> limiteur ─> haut-parleurs
 *   effets ─> pièce ────┤   (la pièce est la réverbération de l'étage)
 *   ambiance, musique ─> fond ┘   (le fond baisse sous les moments importants)
 *
 * Un fichier absent ou illisible reste muet : il n'interrompt jamais la partie.
 */

import {
  CUES, LOOPS, LOOP_START, ROOMS, fileOf, filesOf, loopFile, roomFile,
  type Cue, type CueId, type LoopId, type RoomId,
} from './audio-catalogue'
import { SERVER } from './server'

const OUTPUT = 3 // décibels ajoutés à l'ensemble, une fois l'équilibre réglé
const CLOCK_LEVEL = { off: 0, far: 1, near: 3.2 } // l'horloge est 10 dB plus forte dans le noir
const AHEAD = 0.6 // secondes d'horloge programmées d'avance
const STORAGE_KEY = 'axiome.muted'

export type ClockLevel = keyof typeof CLOCK_LEVEL

interface Playing { source: AudioBufferSourceNode; gain: GainNode; until: number }
interface Graph {
  context: AudioContext
  output: GainNode
  effects: GainNode
  room: ConvolverNode
  roomLevel: GainNode
  background: GainNode
}

let graph: Graph | null = null
let muted = readMuted()
let clock: ClockLevel = 'off'
let clockTimer: number | undefined
let nextBeat = 0 // heure audio du prochain battement
let hurried = false
let duckedUntil = 0
let duckedTo = 1

const files = new Map<string, Promise<ArrayBuffer | null>>()
const buffers = new Map<string, AudioBuffer>()
const lastVariant = new Map<CueId, number>()
const lastTime = new Map<CueId, number>()
const playing = new Map<CueId, Playing[]>()
const loops = new Map<LoopId, Playing>()
/** Boucles voulues. Elles démarrent dès que leur fichier est prêt. */
const wanted = new Map<LoopId, number>()
let wantedRoom: RoomId | null = null

export const decibels = (value: number): number => 10 ** (value / 20)

// ------------------------------------------------------------ démarrage et arrêt

/** Démarre le son. À appeler pendant un geste du joueur, comme l'exigent les navigateurs. */
export function wake(): void {
  if (graph) {
    if (graph.context.state !== 'running' && !document.hidden) void graph.context.resume().catch(() => {})
    return
  }
  if (typeof AudioContext === 'undefined') return
  try {
    graph = build(new AudioContext({ latencyHint: 'interactive' }))
  } catch {
    return // son refusé par le système : le jeu continue en silence
  }
  void graph.context.resume().catch(() => {})
  for (const [name] of files) void decode(name)
  if (clock !== 'off') setClockLevel(clock)
}

/** Crée les étages de volume et les relie. */
function build(context: AudioContext): Graph {
  const output = new GainNode(context, { gain: muted ? 0 : decibels(OUTPUT) })
  // Filet de sécurité contre les crêtes ; il ne travaille pas à volume normal.
  const limiter = new DynamicsCompressorNode(context, {
    threshold: -3, knee: 0, ratio: 20, attack: 0.002, release: 0.2,
  })
  const effects = new GainNode(context)
  const roomLevel = new GainNode(context)
  const room = new ConvolverNode(context, { disableNormalization: true })
  const background = new GainNode(context)
  effects.connect(output)
  room.connect(roomLevel).connect(output)
  background.connect(output)
  output.connect(limiter).connect(context.destination)
  return { context, output, effects, room, roomLevel, background }
}

/** Met le son en pause quand l'onglet est caché, et le reprend au retour. */
function followVisibility(): void {
  if (!graph) return
  if (document.hidden) void graph.context.suspend().catch(() => {})
  else void graph.context.resume().catch(() => {})
}

/** Un geste du joueur suffit à démarrer le son, par exemple après un rechargement de la page. */
function followGestures(): void {
  if (wantedRoom) wake() // seulement quand une pièce est ouverte
}

if (typeof document !== 'undefined') {
  document.addEventListener('visibilitychange', followVisibility)
  window.addEventListener('pointerdown', followGestures)
  window.addEventListener('keydown', followGestures)
}

// ------------------------------------------------------------ bouton du son

/** Lit le choix du joueur, gardé d'une visite à l'autre. */
function readMuted(): boolean {
  try {
    return localStorage.getItem(STORAGE_KEY) === '1'
  } catch {
    return false // stockage refusé par le navigateur
  }
}

/** Coupe ou rétablit tout le son, et retient ce choix. */
export function setMuted(value: boolean): void {
  muted = value
  try {
    localStorage.setItem(STORAGE_KEY, value ? '1' : '0')
  } catch { /* le choix ne vaudra que pour cette page */ }
  if (graph) glide(graph.output.gain, value ? 0 : decibels(OUTPUT), 0.04)
}

export const isMuted = (): boolean => muted

// ------------------------------------------------------------ fichiers

/** Charge tous les sons d'un étage d'un coup. Appels répétés sans effet. */
export function preload(floor: 1 | 2): void {
  for (const name of filesOf(floor)) {
    if (files.has(name)) continue
    files.set(name, download(name))
    if (graph) void decode(name)
  }
}

/** Télécharge un fichier. Null en cas de panne : le son manquera, rien de plus. */
async function download(name: string): Promise<ArrayBuffer | null> {
  try {
    const response = await fetch(`${SERVER}/media/audio/${name}`)
    return response.ok ? await response.arrayBuffer() : null
  } catch {
    return null
  }
}

/** Prépare un fichier pour la lecture, puis lance ce qui l'attendait. */
async function decode(name: string): Promise<void> {
  const data = await files.get(name)
  if (!data || !graph || buffers.has(name)) return
  try {
    // La copie évite de vider l'original, qu'un second appel pourrait encore lire.
    buffers.set(name, await graph.context.decodeAudioData(data.slice(0)))
    files.set(name, Promise.resolve(null)) // l'original compressé ne sert plus
  } catch {
    return // fichier abîmé
  }
  startLoops()
  applyRoom()
}

// ------------------------------------------------------------ effets

export interface PlayOptions {
  /** Attente avant le son, en secondes. */
  delay?: number
  /** Écart de volume en décibels. */
  gain?: number
  /** Écart de hauteur au hasard, par exemple 0.03 pour 3 %. */
  drift?: number
  /** Temps minimal entre deux départs du même son, en secondes. */
  spacing?: number
  /** Coupe en douceur le même son s'il joue encore. */
  alone?: boolean
}

/** Joue un son, avec une variante différente de la précédente. Sans effet tant que le son dort. */
export function play(id: CueId, options: PlayOptions = {}): void {
  if (!graph || muted || graph.context.state !== 'running') return
  const { context, effects, room } = graph
  const { delay = 0, gain = 0, drift = 0, spacing = 0, alone = false } = options
  const at = context.currentTime + delay
  if (at - (lastTime.get(id) ?? -Infinity) < spacing) return
  const { gains, room: send }: Cue = CUES[id]
  const variant = pickVariant(gains.length, lastVariant.get(id))
  const buffer = buffers.get(fileOf(id, variant))
  if (!buffer) return
  lastVariant.set(id, variant)
  lastTime.set(id, at)

  if (alone) stop(id, 0.12)
  const source = new AudioBufferSourceNode(context, {
    buffer, playbackRate: 1 + (Math.random() * 2 - 1) * drift,
  })
  const level = new GainNode(context, { gain: decibels(gains[variant] + gain) })
  source.connect(level).connect(effects)
  if (send > 0) level.connect(new GainNode(context, { gain: send })).connect(room)
  source.start(at)
  const entry: Playing = { source, gain: level, until: at + buffer.duration }
  playing.set(id, [...(playing.get(id) ?? []), entry])
  source.onended = () => {
    level.disconnect()
    playing.set(id, (playing.get(id) ?? []).filter((other) => other !== entry))
  }
  if (hurried && !isMusical(id)) shorten(entry)
}

/** Choisit une variante au hasard, jamais deux fois la même de suite. */
export function pickVariant(count: number, previous: number | undefined): number {
  if (count < 2) return 0
  if (previous === undefined) return Math.floor(Math.random() * count)
  return (previous + 1 + Math.floor(Math.random() * (count - 1))) % count
}

/** Arrête un son en douceur. */
export function stop(id: CueId, fade = 0.25): void {
  for (const entry of playing.get(id) ?? []) fadeOut(entry, fade)
}

/** Les moments musicaux vont toujours à leur terme. */
const isMusical = (id: CueId): boolean => id.startsWith('st_')

/** Quand le joueur accélère la scène, les longs bruits s'effacent avec l'image. */
export function setHurried(value: boolean): void {
  if (value === hurried) return
  hurried = value
  if (value) for (const [id, entries] of playing) if (!isMusical(id)) entries.forEach(shorten)
}

/** Ne garde qu'un tiers de la durée restante. Les sons courts ne changent pas. */
function shorten(entry: Playing): void {
  if (!graph) return
  const now = graph.context.currentTime
  const left = entry.until - now
  if (left < 0.6) return
  entry.gain.gain.setTargetAtTime(0, now + left / 3, left / 12)
}

function fadeOut({ source, gain }: Playing, fade: number): void {
  if (!graph) return
  const now = graph.context.currentTime
  glide(gain.gain, 0, fade / 4)
  try {
    source.stop(now + fade * 1.5)
  } catch { /* déjà arrêté */ }
}

/** Amène un volume vers sa valeur sans claquement. */
function glide(param: AudioParam, value: number, time: number): void {
  if (!graph) return
  const now = graph.context.currentTime
  param.cancelScheduledValues(now)
  param.setTargetAtTime(value, now, time)
}

// ------------------------------------------------------------ fond : ambiance et musique

/**
 * Règle les boucles à entendre et leur force en décibels. Celles qui ne sont pas nommées
 * s'effacent. Les boucles restent en marche, à volume nul, pour ne jamais se décaler.
 */
export function setBackground(levels: Partial<Record<LoopId, number>>, room: RoomId | null, fade = 1.2): void {
  const previous = wantedRoom
  wantedRoom = room
  if (room !== previous) {
    for (const id of loops.keys()) if (!(id in levels)) dropLoop(id)
    applyRoom()
  }
  wanted.clear()
  for (const [id, level] of Object.entries(levels) as [LoopId, number][]) wanted.set(id, decibels(level))
  startLoops()
  if (!graph) return
  for (const [id, { gain }] of loops) glide(gain.gain, wanted.get(id) ?? 0, fade / 3)
}

/** Lance les boucles prêtes. Les deux musiques d'un étage partent ensemble, sur un battement. */
function startLoops(): void {
  if (!graph) return
  const { context, background } = graph
  const pending = [...wanted.keys()].filter((id) => !loops.has(id))
  const music = pending.filter((id) => id.startsWith('mus'))
  const ready = (id: LoopId) => buffers.has(loopFile(id))
  for (const id of pending) {
    if (!ready(id) || (music.includes(id) && !music.every(ready))) continue
    const { gain, length } = LOOPS[id]
    const source = new AudioBufferSourceNode(context, {
      buffer: buffers.get(loopFile(id)), loop: true, loopStart: LOOP_START, loopEnd: LOOP_START + length,
    })
    const trim = new GainNode(context, { gain: decibels(gain) })
    const level = new GainNode(context, { gain: 0 })
    source.connect(trim).connect(level).connect(background)
    source.start(nextWholeBeat(), LOOP_START)
    loops.set(id, { source, gain: level, until: Infinity })
    glide(level.gain, wanted.get(id) ?? 0, 0.6)
  }
}

function dropLoop(id: LoopId): void {
  const entry = loops.get(id)
  if (!entry) return
  loops.delete(id)
  fadeOut(entry, 1.6)
}

/** Installe la réverbération de l'étage. */
function applyRoom(): void {
  if (!graph || !wantedRoom) return
  const buffer = buffers.get(roomFile(wantedRoom))
  if (!buffer || graph.room.buffer === buffer) return
  graph.room.buffer = buffer
  graph.roomLevel.gain.value = decibels(ROOMS[wantedRoom].gain)
}

/** Baisse l'ambiance et la musique de `amount` décibels pendant un moment important. */
export function duck(amount: number, seconds: number): void {
  if (!graph) return
  const now = graph.context.currentTime
  const { gain } = graph.background
  const active = duckedUntil > now
  duckedTo = active ? Math.min(duckedTo, decibels(-amount)) : decibels(-amount)
  duckedUntil = active ? Math.max(duckedUntil, now + seconds) : now + seconds
  gain.cancelScheduledValues(now)
  gain.setTargetAtTime(duckedTo, now, 0.06)
  gain.setTargetAtTime(1, duckedUntil, 0.5)
}

/** Vrai pendant un moment important : aucun détail ne doit s'y ajouter. */
export const isDucked = (): boolean => duckedUntil > (graph?.context.currentTime ?? 0)

// ------------------------------------------------------------ horloge

/** Règle la présence de l'horloge. Elle bat une fois par seconde, sur l'heure audio. */
export function setClockLevel(level: ClockLevel): void {
  clock = level
  if (level === 'off') {
    window.clearInterval(clockTimer)
    clockTimer = undefined
  } else if (graph && clockTimer === undefined) {
    nextBeat = nextWholeBeat()
    clockTimer = window.setInterval(scheduleBeats, 200)
    scheduleBeats()
  }
}

/** Programme les prochains battements : tic, puis toc. */
function scheduleBeats(): void {
  if (!graph || graph.context.state !== 'running') return
  const { currentTime } = graph.context
  if (nextBeat < currentTime) nextBeat = nextWholeBeat()
  while (nextBeat < currentTime + AHEAD) {
    const id = Math.round(nextBeat) % 2 ? 'horloge_tic' : 'horloge_toc'
    play(id, { delay: nextBeat - currentTime, gain: 20 * Math.log10(CLOCK_LEVEL[clock] || 0.001) })
    nextBeat += 1
  }
}

/** Prochaine seconde ronde de l'heure audio : l'horloge et la musique s'y retrouvent. */
const nextWholeBeat = (): number => Math.ceil((graph?.context.currentTime ?? 0) + 0.05)

/** Fraction de seconde écoulée depuis le dernier battement, pour animer l'aiguille. */
export function clockPhase(): number {
  const now = graph?.context.state === 'running' ? graph.context.currentTime : performance.now() / 1000
  return now % 1
}
