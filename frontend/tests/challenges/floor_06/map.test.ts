import { describe, expect, it } from 'vitest'
import { EXIT, HOMES, LOCKER, PLAN, TERMINAL } from '../../../src/features/challenges_floors/floor_06/map'

const places = [LOCKER, TERMINAL, ...Object.values(HOMES)]

describe('plan du vestiaire', () => {
  it('relie tous les endroits sans traverser un meuble', () => {
    for (const from of places) {
      for (const to of places) {
        const path = PLAN.findPath(from, to, false)
        expect(path.at(-1), JSON.stringify([from, to])).toEqual(to)
        expect(path.every((point) => PLAN.isWalkable(point, false))).toBe(true)
      }
    }
  })

  it('n’ouvre le sas que si la grille est levée', () => {
    for (const from of Object.values(HOMES)) {
      expect(PLAN.findPath(from, EXIT, false).at(-1)).not.toEqual(EXIT)
      expect(PLAN.findPath(from, EXIT, true).at(-1), JSON.stringify(from)).toEqual(EXIT)
    }
  })
})
