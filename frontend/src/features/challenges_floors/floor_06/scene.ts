/** Pièce de l'étage 6 : le vestiaire des protections, le poste de financement et le sas. */

import * as Phaser from 'phaser'
import type { Point } from '../shared/floor-plan'
import { DEPTH, LIGHT_LEVEL, RoomScene, WHO, startRoom } from '../shared/room-scene'
import { enterRoom, sounds } from '../shared/sound'
import { DOOR, EXIT, HOMES, LAMPS, LOCKER, PLAN, SLOTS, TERMINAL } from './map'
import { personOf, type CharacterId, type FloorSixView, type GameEvent, type GameOption } from './types'

const SHIELD = 0x58a8ff

export class FloorSixScene extends RoomScene {
  private shields = {} as Record<CharacterId, Phaser.GameObjects.Image> // halo des protégés
  private emptied: Phaser.GameObjects.Rectangle[] = [] // caches posés sur les cases vides

  constructor(onReady: () => void, onFailure: (file: string) => void) {
    super({
      key: 'floor-06', folder: 'floor_06', plan: PLAN, door: DOOR, lamps: LAMPS,
      knockAt: { x: EXIT.x, y: EXIT.y + 40 }, descentAt: EXIT,
    }, onReady, onFailure)
  }

  protected loadRoom(): void {}

  protected buildRoom(): void {
    // Derrière la grille : le noir de l'escalier, révélé quand elle se lève.
    this.add.rectangle(DOOR.left, DOOR.top, DOOR.width, DOOR.height, 0x050304).setOrigin(0).setDepth(-9)
    this.emptied = SLOTS.map((slot) => this.add.rectangle(slot.x, slot.y, 56, 66, 0x0b0806, 0.85)
      .setDepth(-5).setVisible(false))
    for (const who of WHO) {
      this.shields[who] = this.add.image(0, 0, 'light').setDisplaySize(110, 110)
        .setBlendMode(Phaser.BlendModes.ADD).setTint(SHIELD).setAlpha(0).setDepth(DEPTH.glow)
    }
  }

  override update(time: number, delta: number): void {
    super.update(time, delta)
    for (const who of WHO) {
      const sprite = this.actors[who]?.sprite
      if (sprite) this.shields[who].setPosition(sprite.x, sprite.y - 24)
    }
  }

  // ------------------------------------------------------------ interface publique

  /** Place tout le monde selon l'état officiel. */
  sync(view: FloorSixView): void {
    this.player = view.player
    for (const c of view.characters) {
      this.actors[c.id].sprite.setVisible(!c.eliminated)
      if (!c.eliminated) this.put(c.id, HOMES[c.id])
      this.shields[c.id].setAlpha(c.protected && !c.eliminated ? 0.55 : 0)
    }
    this.showStock(view.stock)
    const open = view.phase === 'finished' && view.summary?.success === true
    this.doorOpening = open ? 1 : 0
    this.showDoor(open ? 1 : 0)
    this.overlay.setAlpha(LIGHT_LEVEL)
    enterRoom(1, false)
    this.followPlayer()
  }

  protected spotOf({ place }: GameOption): Point | null {
    const [kind, who] = place.split(':')
    if (kind === 'locker') return LOCKER
    if (kind === 'terminal') return TERMINAL
    if (kind === 'person' && who in HOMES) return this.beside(who as CharacterId)
    return null
  }

  protected override homeOf = (who: CharacterId): Point | null => HOMES[who]

  async perform(event: GameEvent): Promise<void> {
    const actor = personOf(event)
    const who = actor && this.isHere(actor) ? actor : null
    const target = event.target && this.isHere(event.target) ? event.target : null
    switch (event.type) {
      case 'fund_contribution':
        if (who && who !== this.player) await this.walk(who, TERMINAL)
        if (who) this.floatText(who, `−${Number(event.data.amount)}`, '#ffd166')
        sounds.insert()
        await this.wait(350)
        if (who) void this.walk(who, HOMES[who])
        return
      case 'unit_funded':
        sounds.lockComplete()
        this.burst(TERMINAL, SHIELD)
        return this.wait(500)
      case 'protected': {
        const source = event.data.source
        if (who && who !== this.player) {
          await this.walk(who, source === 'stock' || source === 'extra' ? LOCKER : this.beside(target ?? who))
        }
        if (source === 'stock') this.takeFromLocker()
        if (who) this.emote(who, 'interact')
        if (target) {
          this.shields[target].setAlpha(0.55)
          this.burst({ x: this.actors[target].sprite.x, y: this.actors[target].sprite.y - 24 }, SHIELD)
        }
        if (source === 'gift' && who) this.shields[who].setAlpha(0)
        sounds.paper()
        await this.wait(450)
        if (who) void this.walk(who, HOMES[who])
        return
      }
      case 'protection_refused':
      case 'fund_refused':
        if (who) this.emote(who, 'anger')
        sounds.codeRefused()
        return this.wait(300)
      case 'all_protected':
        return this.openExit()
      case 'timeout':
        sounds.failed()
        this.shake(500, 0.006)
        return this.wait(600)
      case 'integrity_lost':
        if (who) this.floatText(who, `−${Number(event.data.amount)}`, '#ff8a73')
        sounds.loss()
        return this.wait(350)
      case 'eliminated':
        if (!who) return
        this.pose(who, 'fallen')
        this.shields[who].setAlpha(0)
        await this.tween({ targets: this.actors[who].sprite, alpha: 0, duration: 1200 })
        this.actors[who].sprite.setVisible(false)
        return
      default:
    }
  }

  // ------------------------------------------------------------ mise en scène

  /** Une place à côté d'un personnage, pour lui remettre une protection. */
  private beside(who: CharacterId): Point {
    const home = HOMES[who]
    return { x: home.x + (home.x < 688 ? 64 : -64), y: home.y }
  }

  /** Cache les cases du vestiaire déjà vidées ; seules `stock` protections restent visibles. */
  private showStock(stock: number): void {
    this.emptied.forEach((cover, index) => cover.setVisible(index >= stock))
  }

  private takeFromLocker(): void {
    const full = this.emptied.filter((cover) => !cover.visible).length
    if (full > 0) this.emptied[full - 1].setVisible(true)
  }

  /** La grille se lève et chacun rejoint le sas. */
  private async openExit(): Promise<void> {
    sounds.lockComplete()
    this.look(EXIT)
    await this.moveDoor(1)
    const present = WHO.filter((who) => this.isHere(who))
    await Promise.all(present.map((who, index) =>
      this.walk(who, { x: EXIT.x + (index - 1.5) * 44, y: EXIT.y + 60 + (index % 2) * 28 }, true)))
  }
}

export const startScene = (parent: HTMLElement) =>
  startRoom(parent, (onReady, onFailure) => new FloorSixScene(onReady, onFailure))
