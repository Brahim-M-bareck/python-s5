import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { DOOR, EXIT, HOMES, PLAN, TERMINAL } from '../../../src/features/challenges_floors/floor_07/map'

describe('plan du Tribunal', () => {
  const places = [TERMINAL, ...Object.values(HOMES)]
  it('relie les quatre places et le terminal sans traverser les meubles', () => {
    expect(Object.keys(HOMES)).toEqual(['victor', 'lena', 'adrian', 'emma'])
    for (const from of places) for (const to of places) {
      const path = PLAN.findPath(from, to, false)
      expect(path.at(-1), JSON.stringify([from, to])).toEqual(to)
      expect(path.every((p) => PLAN.isWalkable(p, false))).toBe(true)
    }
  })
  it('respecte la porte fermée et la sortie ouverte', () => {
    for (const from of places) {
      expect(PLAN.findPath(from, EXIT, false).at(-1)).not.toEqual(EXIT)
      expect(PLAN.findPath(from, EXIT, true).at(-1), JSON.stringify(from)).toEqual(EXIT)
    }
  })
  it('fournit les images locales aux dimensions du plan', () => {
    const assets = join(import.meta.dirname, '../../../../assets/public/maps/floor_07')
    const room = readFileSync(join(assets, 'room.png'))
    const door = readFileSync(join(assets, 'door.png'))
    expect([room.readUInt32BE(16), room.readUInt32BE(20)]).toEqual([1376, 768])
    expect([door.readUInt32BE(16), door.readUInt32BE(20)]).toEqual([DOOR.width, DOOR.height])
  })
})
