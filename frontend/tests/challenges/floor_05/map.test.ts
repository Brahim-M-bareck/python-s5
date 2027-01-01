import { describe, expect, it } from 'vitest'
import { EXIT, HOMES, PLAN, SPOTS } from '../../../src/features/challenges_floors/floor_05/map'
import type { Zone } from '../../../src/features/challenges_floors/floor_05/types'

const placesOf = (zone: Zone) => [SPOTS.clue[zone], SPOTS.radio[zone], SPOTS.console[zone], ...HOMES[zone]]

describe('plan du labyrinthe', () => {
  it('relie tous les endroits d’une zone sans traverser un meuble', () => {
    for (const zone of ['A', 'B'] as Zone[]) {
      for (const from of placesOf(zone)) {
        for (const to of placesOf(zone)) {
          const path = PLAN.findPath(from, to, false)
          expect(path.at(-1), JSON.stringify([zone, from, to])).toEqual(to)
          expect(path.every((point) => PLAN.isWalkable(point, false))).toBe(true)
        }
      }
    }
  })

  it('sépare les deux zones tant que le passage est fermé', () => {
    const path = PLAN.findPath(HOMES.A[0], HOMES.B[0], false)
    expect(path.at(-1)).not.toEqual(HOMES.B[0])
  })

  it('ouvre le passage vers la sortie commune pour tout le monde', () => {
    for (const from of [...HOMES.A, ...HOMES.B]) {
      expect(PLAN.findPath(from, EXIT, true).at(-1), JSON.stringify(from)).toEqual(EXIT)
    }
  })
})
