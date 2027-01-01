import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { DOOR, EXIT, HOMES, PLAN, STATIONS } from '../../../src/features/challenges_floors/floor_08/map'

describe('salle de données', () => {
  const places = [...Object.values(HOMES), ...Object.values(STATIONS)]
  it('relie chaque place à chaque station, y compris en solo', () => {
    expect(Object.keys(HOMES)).toEqual(['victor', 'lena', 'adrian', 'emma'])
    expect(Object.keys(STATIONS)).toEqual(['station_victor', 'station_lena', 'station_adrian', 'station_emma'])
    for (const from of places) for (const to of places) {
      const path = PLAN.findPath(from, to, false)
      expect(path.at(-1), JSON.stringify([from, to])).toEqual(to)
      expect(path.every((p) => PLAN.isWalkable(p, false))).toBe(true)
    }
  })
  it('bloque la porte fermée et permet la sortie normale ou de secours', () => {
    for (const from of places) {
      expect(PLAN.findPath(from, EXIT, false).at(-1)).not.toEqual(EXIT)
      expect(PLAN.findPath(from, EXIT, true).at(-1)).toEqual(EXIT)
    }
  })
  it('utilise les images locales aux dimensions correctes', () => {
    const assets = join(import.meta.dirname, '../../../../assets/public/maps/floor_08')
    const room = readFileSync(join(assets, 'room.png'))
    const door = readFileSync(join(assets, 'door.png'))
    expect([room.readUInt32BE(16), room.readUInt32BE(20)]).toEqual([1376, 768])
    expect([door.readUInt32BE(16), door.readUInt32BE(20)]).toEqual([DOOR.width, DOOR.height])
  })
})
