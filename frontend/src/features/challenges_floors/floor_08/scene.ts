/** Seules les activations publiques sont animées ; aucun geste de lecture d'autrui. */

import type { Point } from '../shared/floor-plan'
import { LIGHT_LEVEL, RoomScene, startRoom } from '../shared/room-scene'
import { DOOR, EXIT, HOMES, LAMPS, PLAN, STATIONS } from './map'
import { personOf, type CharacterId, type FloorEightView, type GameEvent, type GameOption } from './types'

export class FloorEightScene extends RoomScene {
  constructor(onReady: () => void, onFailure: (file: string) => void) {
    super({ key: 'floor-08', folder: 'floor_08', plan: PLAN, door: DOOR, lamps: LAMPS,
      knockAt: { x: EXIT.x, y: EXIT.y + 80 }, descentAt: EXIT }, onReady, onFailure)
  }

  protected loadRoom(): void {}

  protected buildRoom(): void {
    this.add.rectangle(DOOR.left, DOOR.top, DOOR.width, DOOR.height, 0x070b0d).setOrigin(0).setDepth(-9)
  }

  sync(view: FloorEightView): void {
    this.player = view.player
    for (const c of view.characters) {
      this.actors[c.id].sprite.setVisible(!c.eliminated)
      if (!c.eliminated) this.put(c.id, HOMES[c.id])
    }
    const open = view.phase === 'finished'
    this.doorOpening = open ? 1 : 0
    this.showDoor(this.doorOpening)
    this.overlay.setAlpha(LIGHT_LEVEL)
    this.followPlayer()
  }

  protected spotOf(option: GameOption): Point | null { return STATIONS[option.place] ?? null }
  protected override homeOf = (who: CharacterId): Point | null => HOMES[who]

  async perform(event: GameEvent): Promise<void> {
    const actor = personOf(event)
    const who = actor && this.isHere(actor) ? actor : null
    if (event.type === 'station_activated') {
      const spot = STATIONS[String(event.data.station_id)]
      if (!spot) return
      if (who && who !== this.player) await this.walk(who, spot)
      if (who) this.emote(who, 'interact')
      this.burst(spot, 0x58b8ff)
      await this.wait(250)
      if (who) void this.walk(who, HOMES[who])
    } else if (event.type === 'eliminated' && who) {
      this.pose(who, 'fallen')
      await this.tween({ targets: this.actors[who].sprite, alpha: 0, duration: 800 })
      this.actors[who].sprite.setVisible(false)
    } else if (event.type === 'doors_open') {
      this.look(EXIT)
      await this.moveDoor(1)
    }
  }
}

export const startScene = (parent: HTMLElement) =>
  startRoom(parent, (onReady, onFailure) => new FloorEightScene(onReady, onFailure))
