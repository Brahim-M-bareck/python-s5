import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { CUES, LOOPS, filesOf } from '../../../src/features/challenges_floors/shared/audio-catalogue'
import { pickVariant } from '../../../src/features/challenges_floors/shared/audio-engine'
import {
  enterRoom, isMuted, moodOf, setMuted, sounds, startAudio, stopAudio,
} from '../../../src/features/challenges_floors/shared/sound'

const AUDIO = join(import.meta.dirname, '../../../../assets/public/audio')
const SOURCES = join(import.meta.dirname, '../../../src/features/challenges_floors')
const source = (file: string) => readFileSync(join(SOURCES, file), 'utf8')
const every = [...new Set([...filesOf(1), ...filesOf(2)])]

describe('fichiers sonores', () => {
  it('possède chaque fichier du catalogue, et aucun fichier inutile', () => {
    expect(every.filter((file) => !existsSync(join(AUDIO, file)))).toEqual([])
    const onDisk = readdirSync(AUDIO, { recursive: true, encoding: 'utf8' }).filter((file) => /\.(mp3|wav)$/.test(file))
    expect(onDisk.sort()).toEqual([...every].sort())
  })

  it('crédite chaque fichier', () => {
    const credits = readFileSync(join(AUDIO, 'CREDITS.md'), 'utf8')
    expect(every.filter((file) => !credits.includes(`\`${file}\``))).toEqual([])
  })

  it('reste assez léger pour une page web', () => {
    for (const floor of [1, 2] as const) {
      const bytes = filesOf(floor).reduce((sum, file) => sum + statSync(join(AUDIO, file)).size, 0)
      expect(bytes).toBeLessThan(4_500_000)
    }
  })

  it('garde une seule version des pas derrière la porte', () => {
    expect(CUES.pas_derriere_porte.gains).toHaveLength(1)
  })

  it('donne la même durée aux deux musiques d’un étage', () => {
    expect(LOOPS.mus1_calme.length).toBe(LOOPS.mus1_tension.length)
    expect(LOOPS.mus2_calme.length).toBe(LOOPS.mus2_tension.length)
  })
})

describe('confidentialité', () => {
  it('charge tous les sons d’un étage ensemble, sans dépendre de la partie', () => {
    expect(filesOf(1)).toContain('etage_1/pas_derriere_porte.mp3')
    expect(filesOf(1)).toContain('etage_1/porte_claque.mp3')
    expect(filesOf(2)).toContain('etage_2/faux_brule.mp3')
  })

  it('ne donne à la scène de l’obscurité que des sons sans paramètre', () => {
    const scene = source('floor_01/scene.ts')
    const darkness = scene.slice(scene.indexOf("case 'darkness':"), scene.indexOf("case 'lever_released':"))
    expect(darkness.match(/sounds\.\w+\([^)]*\)/g)).toEqual(['sounds.footstepsBehindDoor()'])
  })

  it('ne signale jamais le geste de celui qui ment', () => {
    const scene = source('floor_02/scene.ts')
    const gesture = scene.slice(scene.indexOf("case 'gesture':"), scene.indexOf("case 'deposited':"))
    expect(gesture).not.toContain('sounds.')
  })

  it('ne passe aucune vérité cachée à un son', () => {
    const calls = ['floor_01/scene.ts', 'floor_02/scene.ts', 'shared/room-scene.ts']
      .flatMap((file) => source(file).match(/sounds\.\w+\([^)\n]+\)/g) ?? [])
    expect(calls.sort()).toEqual([
      'sounds.archivist(angry)',
      'sounds.door(opening > this.doorOpening)',
      'sounds.step(actor === this.actors[this.player])',
    ])
  })
})

describe('musique', () => {
  const at = (floor: number, phase: string, turn: number, max_turns = 8) => moodOf({ floor, phase, turn, max_turns })

  it('suit l’état public de la partie', () => {
    expect(at(1, 'wrist', 4, 4)).toBe('calm')
    expect(at(1, 'door', 1)).toBe('calm')
    expect(at(1, 'door', 5)).toBe('tense')
    expect(at(2, 'desk', 2, 7)).toBe('calm')
    expect(at(2, 'desk', 6, 7)).toBe('tense')
    expect(at(2, 'vote', 7, 7)).toBe('tense')
    expect(at(2, 'finished', 7, 7)).toBe('calm')
  })
})

describe('moteur', () => {
  it('ne répète jamais deux fois la même variante de suite', () => {
    let previous: number | undefined
    for (let i = 0; i < 200; i++) {
      const next = pickVariant(4, previous)
      expect(next).not.toBe(previous)
      expect(next).toBeGreaterThanOrEqual(0)
      expect(next).toBeLessThan(4)
      previous = next
    }
    expect(pickVariant(1, 0)).toBe(0)
  })
})

describe('sans son disponible', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('laisse le jeu continuer', () => {
    // Ici, ni AudioContext ni serveur : tous les sons doivent rester muets sans erreur.
    vi.stubGlobal('window', globalThis)
    vi.stubGlobal('fetch', () => Promise.reject(new Error('panne')))
    startAudio(1)
    enterRoom(1, true)
    for (const cue of Object.values(sounds) as ((value: never) => void)[]) expect(() => cue(true as never)).not.toThrow()
    setMuted(true)
    expect(isMuted()).toBe(true)
    setMuted(false)
    stopAudio()
  })
})
