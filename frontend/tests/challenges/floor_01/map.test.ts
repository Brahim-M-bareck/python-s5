import { describe, expect, it } from 'vitest'
import {
  LANDING_SPOTS, LOCKER_SPOTS, PLAN, SPOTS, THRESHOLD_SPOTS, WAITING_SPOTS,
} from '../../../src/features/challenges_floors/floor_01/map'

const DORM = [SPOTS.lever, SPOTS.lock, SPOTS.door, SPOTS.table, ...Object.values(LOCKER_SPOTS), ...Object.values(WAITING_SPOTS)]
const LANDING = [SPOTS.threshold, SPOTS.stairs, ...THRESHOLD_SPOTS, ...Object.values(LANDING_SPOTS)]

describe('plan de l’étage', () => {
  it('place chaque action sur une case praticable', () => {
    for (const spot of [...DORM, ...LANDING]) expect(PLAN.isWalkable(spot, false), JSON.stringify(spot)).toBe(true)
  })

  it('relie tous les endroits du dortoir sans traverser un meuble', () => {
    for (const from of DORM) {
      for (const to of DORM) {
        const path = PLAN.findPath(from, to, false)
        expect(path.at(-1), JSON.stringify([from, to])).toEqual(to)
        expect(path.every((point) => PLAN.isWalkable(point, false))).toBe(true)
      }
    }
  })

  it('écarte assez les places pour que deux personnages ne se superposent jamais', () => {
    const groups = [
      Object.values(LOCKER_SPOTS), [...Object.values(WAITING_SPOTS), SPOTS.lever, SPOTS.lock],
      [...Object.values(LANDING_SPOTS), ...THRESHOLD_SPOTS],
    ]
    for (const spots of groups) {
      spots.forEach((a, index) => spots.slice(index + 1).forEach((b) => {
        expect(Math.hypot(a.x - b.x, a.y - b.y), JSON.stringify([a, b])).toBeGreaterThanOrEqual(56)
      }))
    }
  })

  it('ne franchit la porte que si elle est ouverte', () => {
    for (const to of LANDING) {
      expect(PLAN.findPath(SPOTS.door, to, false)).toEqual([])
      expect(PLAN.findPath(SPOTS.door, to, true).at(-1)).toEqual(to)
    }
  })
})
