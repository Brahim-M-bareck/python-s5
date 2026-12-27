import { describe, expect, it } from 'vitest'
import { DESK_FRAME, DESK_SPOTS, HOME_SPOTS, PLAN, QUEUE, SPOTS } from '../../../src/features/challenges_floors/floor_02/map'

const PLACES = [SPOTS.shredder, SPOTS.exit, ...QUEUE, ...Object.values(DESK_SPOTS), ...Object.values(HOME_SPOTS)]

describe('plan des archives', () => {
  it('relie tous les endroits utiles sans traverser un meuble', () => {
    for (const from of [SPOTS.entrance, ...PLACES]) {
      for (const to of PLACES) {
        const path = PLAN.findPath(from, to, false)
        expect(path.at(-1), JSON.stringify([from, to])).toEqual(to)
        expect(path.every((point) => PLAN.isWalkable(point, false))).toBe(true)
      }
    }
  })

  it('laisse les documents visibles derrière ceux qui sont au bureau', () => {
    const headAndName = 150 // hauteur d'un personnage avec son nom
    for (const spot of Object.values(DESK_SPOTS)) expect(spot.y - headAndName).toBeGreaterThan(SPOTS.tray.y)
    expect(SPOTS.tray.y).toBeLessThan(DESK_FRAME.bottom)
  })

  it('garde la sortie fermée', () => {
    expect(PLAN.isWalkable(SPOTS.beyond, false)).toBe(false)
    expect(PLAN.findPath(SPOTS.exit, SPOTS.beyond, true).at(-1)).toEqual(SPOTS.beyond)
  })
})
