/** Animation du Tribunal : publication et verdict, aucun geste ne dévoile un bulletin. */

import type { Point } from '../shared/floor-plan'
import { LIGHT_LEVEL, RoomScene, startRoom } from '../shared/room-scene'
import { enterRoom, sounds } from '../shared/sound'
import { DOOR, EXIT, HOMES, LAMPS, PLAN, TERMINAL } from './map'
import { personOf, type CharacterId, type FloorSevenView, type GameEvent, type GameOption } from './types'

export class FloorSevenScene extends RoomScene {
  constructor(onReady: () => void, onFailure: (file: string) => void) {
    super({
      key: 'floor-07', folder: 'floor_07', plan: PLAN, door: DOOR, lamps: LAMPS,
      knockAt: { x: EXIT.x, y: EXIT.y + 40 }, descentAt: EXIT,
    }, onReady, onFailure)
  }

  protected loadRoom(): void {}

  protected buildRoom(): void {
    this.add.rectangle(DOOR.left, DOOR.top, DOOR.width, DOOR.height, 0x050304).setOrigin(0).setDepth(-9)
  }

  sync(view: FloorSevenView): void {
    this.player = view.player
    for (const c of view.characters) {
      this.actors[c.id].sprite.setVisible(!c.eliminated)
      if (!c.eliminated) this.put(c.id, HOMES[c.id])
    }
    const open = view.phase === 'finished'
    this.doorOpening = open ? 1 : 0
    this.showDoor(open ? 1 : 0)
    this.overlay.setAlpha(LIGHT_LEVEL)
    enterRoom(1, false)
    this.followPlayer()
  }

  protected spotOf(option: GameOption): Point | null {
    return option.place === 'terminal' ? TERMINAL : null
  }

  protected override homeOf = (who: CharacterId): Point | null => HOMES[who]

  async perform(event: GameEvent): Promise<void> {
    const actor = personOf(event)
    const who = actor && this.isHere(actor) ? actor : null
    switch (event.type) {
      case 'evidence_presented':
        if (who && who !== this.player) await this.walk(who, TERMINAL)
        if (who) this.emote(who, 'interact')
        this.burst(TERMINAL, 0x58a8ff)
        sounds.paper()
        await this.wait(400)
        if (who) void this.walk(who, HOMES[who])
        return
      case 'verdict':
        if (event.target) sounds.loss()
        return this.wait(400)
      case 'eliminated':
        if (!who) return
        this.pose(who, 'fallen')
        await this.tween({ targets: this.actors[who].sprite, alpha: 0, duration: 1200 })
        this.actors[who].sprite.setVisible(false)
        return
      case 'doors_open':
        sounds.lockComplete()
        this.look(EXIT)
        await this.moveDoor(1)
        return
      default:
    }
  }
}

export const startScene = (parent: HTMLElement) =>
  startRoom(parent, (onReady, onFailure) => new FloorSevenScene(onReady, onFailure))
