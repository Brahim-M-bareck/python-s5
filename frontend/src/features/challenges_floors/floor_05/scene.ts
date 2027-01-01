/** Pièce de l'étage 5 : deux zones séparées, deux consoles, deux radios et la sortie commune. */

import * as Phaser from 'phaser'
import type { Point } from '../shared/floor-plan'
import { DEPTH, LIGHT_LEVEL, RoomScene, WHO, startRoom } from '../shared/room-scene'
import { enterRoom, sounds } from '../shared/sound'
import { CONSOLE_AT, DOOR, EXIT, HOMES, LAMPS, PASSAGE, PLAN, SPOTS } from './map'
import { personOf, type CharacterId, type ConsoleId, type FloorFiveView, type GameEvent, type GameOption, type Zone } from './types'

const LIT = 0x58e0ff
const DIM = 0xff9a3c
const REFUSED = 0xff3a24

export class FloorFiveScene extends RoomScene {
  private glows = {} as Record<ConsoleId, Phaser.GameObjects.Image>
  private gate!: Phaser.GameObjects.Rectangle // le mur qui ferme le passage
  private zoneOf: Partial<Record<CharacterId, Zone>> = {}

  constructor(onReady: () => void, onFailure: (file: string) => void) {
    super({
      key: 'floor-05', folder: 'floor_05', plan: PLAN, door: DOOR, lamps: LAMPS,
      knockAt: { x: EXIT.x, y: EXIT.y - 40 }, descentAt: EXIT,
    }, onReady, onFailure)
  }

  protected loadRoom(): void {}

  protected buildRoom(): void {
    // Derrière la porte : le noir de l'escalier, révélé quand elle se lève.
    this.add.rectangle(DOOR.left, DOOR.top, DOOR.width, DOOR.height, 0x050304).setOrigin(0).setDepth(-9)
    for (const [id, at] of Object.entries(CONSOLE_AT) as [ConsoleId, Point][]) {
      this.glows[id] = this.add.image(at.x, at.y - 30, 'light').setDisplaySize(230, 230)
        .setBlendMode(Phaser.BlendModes.ADD).setTint(DIM).setAlpha(0.3).setDepth(DEPTH.glow)
    }
    const { left, top, right, bottom } = PASSAGE
    this.gate = this.add.rectangle(left, top - 90, right - left, bottom - top + 90, 0x080506, 0.92)
      .setOrigin(0).setDepth(bottom + 1)
  }

  // ------------------------------------------------------------ interface publique

  /** Place tout le monde dans sa zone, selon l'état officiel. */
  sync(view: FloorFiveView): void {
    this.player = view.player
    const counts: Record<Zone, number> = { A: 0, B: 0 }
    for (const c of view.characters) {
      const here = !c.eliminated && c.zone !== null
      this.actors[c.id].sprite.setVisible(here)
      if (!here || !c.zone) continue
      this.zoneOf[c.id] = c.zone
      this.put(c.id, HOMES[c.zone][counts[c.zone]++])
    }
    for (const console of view.consoles) this.light(console.id, console.lit_turn !== null, false)
    const open = view.solo || (view.phase === 'finished' && view.summary?.success === true)
    this.gate.setVisible(!open)
    this.doorOpening = open ? 1 : 0
    this.showDoor(view.summary?.success ? 1 : 0)
    this.overlay.setAlpha(LIGHT_LEVEL)
    enterRoom(1, false)
    this.followPlayer()
  }

  protected spotOf({ place }: GameOption): Point | null {
    const [kind, where] = place.split(':')
    if (kind === 'console') return SPOTS.console[where === 'console_a' ? 'A' : 'B']
    if (kind === 'clue' || kind === 'radio') return SPOTS[kind][where as Zone]
    return null
  }

  protected override homeOf = (who: CharacterId): Point | null => {
    const zone = this.zoneOf[who]
    if (!zone) return null
    const mates = WHO.filter((other) => this.zoneOf[other] === zone)
    return HOMES[zone][mates.indexOf(who)]
  }

  async perform(event: GameEvent): Promise<void> {
    const actor = personOf(event)
    const who = actor && this.isHere(actor) ? actor : null
    const console = event.data.console as ConsoleId | undefined
    switch (event.type) {
      case 'clue':
        if (who) this.emote(who, 'think')
        sounds.paper()
        return this.wait(300)
      case 'console_lit':
      case 'console_refused': {
        if (!console) return
        const zone: Zone = console === 'console_a' ? 'A' : 'B'
        if (who && who !== this.player) await this.walk(who, SPOTS.console[zone])
        if (who) this.emote(who, event.type === 'console_lit' ? 'interact' : 'anger')
        if (event.type === 'console_lit') {
          sounds.insert()
          this.light(console, true, true)
        } else {
          sounds.codeRefused()
          this.burst(CONSOLE_AT[console], REFUSED)
        }
        await this.wait(500)
        if (who) void this.walk(who, this.homeOf(who) ?? SPOTS.console[zone])
        return
      }
      case 'lie_discovered':
        if (event.target && this.isHere(event.target)) this.emote(event.target, 'betrayal', undefined, 1400)
        return this.wait(400)
      case 'doors_open':
        return this.openExit()
      case 'timeout':
        sounds.failed()
        this.shake(500, 0.006)
        for (const id of Object.keys(this.glows) as ConsoleId[]) this.light(id, false, false)
        return this.wait(600)
      case 'integrity_lost':
        if (who) this.floatText(who, `−${Number(event.data.amount)}`, '#ff8a73')
        sounds.loss()
        return this.wait(350)
      case 'eliminated':
        if (!who) return
        this.pose(who, 'fallen')
        await this.tween({ targets: this.actors[who].sprite, alpha: 0, duration: 1200 })
        this.actors[who].sprite.setVisible(false)
        return
      default:
    }
  }

  // ------------------------------------------------------------ mise en scène

  private light(console: ConsoleId, lit: boolean, flash: boolean): void {
    const glow = this.glows[console]
    glow.setTint(lit ? LIT : DIM)
    this.tweens.add({ targets: glow, alpha: lit ? 0.75 : 0.3, duration: flash ? 500 : 0 })
    if (flash) this.burst(CONSOLE_AT[console], LIT)
  }

  /** Le mur du passage se lève, la porte s'ouvre, et chacun rejoint la sortie. */
  private async openExit(): Promise<void> {
    sounds.lockComplete()
    await this.tween({ targets: this.gate, alpha: 0, duration: 700 })
    this.gate.setVisible(false)
    this.look(EXIT)
    await this.moveDoor(1)
    const present = WHO.filter((who) => this.isHere(who))
    await Promise.all(present.map((who, index) =>
      this.walk(who, { x: EXIT.x + (index - 1.5) * 50, y: EXIT.y + 30 + (index % 2) * 30 }, true)))
  }
}

export const startScene = (parent: HTMLElement) =>
  startRoom(parent, (onReady, onFailure) => new FloorFiveScene(onReady, onFailure))
