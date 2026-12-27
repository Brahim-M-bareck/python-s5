/**
 * Pièce de l'étage 1 : coffres, porte, leviers, obscurité et escalier.
 * Elle ne calcule aucune règle et ne connaît que ce que le joueur a le droit de voir.
 */

import * as Phaser from 'phaser'
import { DARK_LEVEL, DEPTH, LIGHT_LEVEL, RoomScene, SCALE, WHO, startRoom } from '../shared/room-scene'
import type { Point } from '../shared/floor-plan'
import { clockPhase, enterRoom, sounds } from '../shared/sound'
import {
  DOOR, LANDING_SPOTS, LETTERS, LOCKER_LIDS, LOCKER_SPOTS, PLAN, SPOTS, THRESHOLD_SPOTS, WAITING_SPOTS,
} from './map'
import { personOf, type CharacterId, type GameEvent, type GameOption, type FloorOneView } from './types'

const LEVER_X = 548 // les deux leviers sont à la même abscisse, de part et d'autre du mur
const DOOR_LIP = 14 // bas de la porte encore visible en haut du passage quand elle est ouverte

const LANTERNS = [
  { x: 690, y: 1185 - 400, r: 520 }, { x: 370, y: 90, r: 330 }, { x: 955, y: 90, r: 330 },
  { x: 500, y: 420, r: 260 }, { x: 874, y: 420, r: 260 },
  { x: 84, y: 690, r: 230 }, { x: 1292, y: 690, r: 230 },
]

export class FloorOneScene extends RoomScene {
  private lids = {} as Record<CharacterId, Phaser.GameObjects.Image>
  private roomLever!: Phaser.GameObjects.Sprite
  private thresholdLever!: Phaser.GameObjects.Sprite
  private letters: Phaser.GameObjects.Text[] = []
  private spill!: Phaser.GameObjects.Image // lumière du palier qui entre par la porte ouverte
  private inside = new Set<CharacterId>() // déjà passés sur le palier
  private wrist = true // premier défi en cours : chacun habite devant son coffre
  private leaving = new Set<CharacterId>() // regagneront leur place après leur réplique

  constructor(onReady: () => void, onFailure: (file: string) => void) {
    super({
      key: 'floor-01', folder: 'floor_01', plan: PLAN, door: DOOR, lamps: LANTERNS,
      knockAt: { x: 650, y: 470 }, descentAt: { x: 688, y: 656 },
    }, onReady, onFailure)
  }

  protected loadRoom(folder: string): void {
    for (const lever of ['lever_room', 'lever_threshold']) {
      this.load.spritesheet(lever, `${folder}${lever}.png`, { frameWidth: 72, frameHeight: 110 })
    }
  }

  protected buildRoom(): void {
    this.createLockers()
    this.roomLever = this.add.sprite(LEVER_X, 634, 'lever_room').setOrigin(0.5, 1).setDepth(618)
    this.thresholdLever = this.add.sprite(LEVER_X, 378, 'lever_threshold').setOrigin(0.5, 1).setDepth(362)
    this.spill = this.add.image(688, 596, 'light').setDisplaySize(330, 230).setTint(0xffb066)
      .setBlendMode(Phaser.BlendModes.ADD).setDepth(DEPTH.glow).setAlpha(0)
    this.createClockHand()
    this.createLetters()
  }

  // ------------------------------------------------------------ construction

  /** Couvre l'intérieur peint des coffres avec leur propre façade tant qu'ils sont fermés. */
  private createLockers(): void {
    const texture = this.textures.get('room')
    for (const who of WHO) {
      const { x, y } = LOCKER_LIDS[who]
      texture.add(`lid-${who}`, 0, x, y + 35, 106, 35)
      this.lids[who] = this.add.image(x, y + 35, 'room', `lid-${who}`).setOrigin(0, 1).setDepth(-5)
    }
  }

  /** Lettre N du levier et du cinquième lit : invisible jusqu'à la révélation. */
  private createLetters(): void {
    this.letters = LETTERS.map(({ x, y }) =>
      this.add.text(x, y, 'N', { fontFamily: 'monospace', fontSize: '26px', fontStyle: 'bold', color: '#aef3ff' })
        .setOrigin(0.5).setDepth(DEPTH.front).setAlpha(0).setShadow(0, 0, '#4fd8ff', 14, true, true))
  }

  /** La trotteuse bat sans jamais avancer : l'horloge reste à 3 h 17. */
  private createClockHand(): void {
    const hand = this.add.rectangle(1002, 448, 3, 24, 0x9c2f22).setOrigin(0.5, 1).setDepth(-4)
    // Elle suit l'heure du son : le geste et le tic tombent ensemble.
    this.events.on(Phaser.Scenes.Events.UPDATE, () => {
      hand.setAngle(7 * Math.max(0, 1 - Math.abs(clockPhase() - 0.07) / 0.09))
    })
  }

  // ------------------------------------------------------------ interface publique

  /** Place tout le monde selon l'état officiel : nouvelle partie ou rechargement. */
  sync(view: FloorOneView): void {
    this.player = view.player
    this.wrist = view.phase === 'wrist'
    this.inside = new Set(view.characters.filter((c) => c.inside).map((c) => c.id))
    this.leaving.clear()
    this.dark = view.phase === 'dark'
    view.characters.forEach((character) => {
      const { id } = character
      const holds = view.holder === id && view.door_open
      const place = holds ? SPOTS.lever : this.homeOf(id)
      this.put(id, place)
      if (holds) this.grip(id)
      this.actors[id].sprite.setVisible(!character.eliminated)
      this.lids[id].setVisible(!character.locker_open)
    })
    this.overlay.setAlpha(this.dark ? DARK_LEVEL : LIGHT_LEVEL)
    this.lamps.forEach((light) => light.setAlpha(this.dark ? 0 : 0.26))
    this.lightBracelets(this.dark && view.holder ? [view.holder, view.player] : [])
    enterRoom(1, this.dark)
    this.roomLever.setFrame(view.door_open ? 1 : 0)
    this.thresholdLever.setFrame(view.threshold_held ? 1 : 0)
    this.letters.forEach((letter) => letter.setAlpha(view.letter_lit ? 1 : 0))
    this.showDoor(view.door_open ? 1 : 0)
    this.followPlayer()
  }

  protected spotOf({ place, target }: GameOption): Point | null {
    if (place === 'none') return null
    if (place === 'locker') return target && LOCKER_SPOTS[target]
    if (place === 'character') return target && this.besides(this.player, target)
    return SPOTS[place as keyof typeof SPOTS] ?? null
  }

  /** Place habituelle : sur le palier, devant son coffre, ou devant la porte. */
  protected override homeOf = (who: CharacterId): Point => {
    if (this.inside.has(who)) return LANDING_SPOTS[who]
    return this.wrist ? LOCKER_SPOTS[who] : WAITING_SPOTS[who]
  }

  /** La porte se lève dans le mur ; son bas reste visible et la lumière entre. */
  protected override showDoor(opening: number): void {
    this.doorOpening = opening
    const hidden = (DOOR.height - DOOR_LIP) * opening
    this.door.setCrop(0, hidden, DOOR.width, DOOR.height - hidden).setY(DOOR.top - hidden)
    this.spill.setAlpha(this.spillLevel())
  }

  private spillLevel(): number {
    return this.dark ? 0 : this.doorOpening * 0.42
  }

  /** Les torches du palier s'éteignent aussi : plus aucune lumière sous la porte. */
  protected override async setDark(dark: boolean): Promise<void> {
    const change = super.setDark(dark)
    this.tweens.add({ targets: this.spill, alpha: this.spillLevel(), duration: dark ? 260 : 700 })
    await change
  }

  /** Garde la main sur un levier : cette posture devient celle de repos. */
  private grip(who: CharacterId): void {
    this.actors[who].holdsAt = LEVER_X
    this.rest(who)
  }

  private letGo(who: CharacterId): void {
    this.actors[who].holdsAt = null
  }

  /** Après sa réplique, celui qui a donné un code ou utilisé la serrure libère la place. */
  override hush(event: GameEvent): void {
    super.hush(event)
    this.sendHome()
  }

  private sendHome(): void {
    for (const who of this.leaving) void this.walk(who, this.homeOf(who))
    this.leaving.clear()
  }

  /** Réveil : la pièce est noire, seul le bracelet du joueur s'allume. */
  async wakeUp(): Promise<void> {
    this.dark = true
    sounds.wakeUp()
    this.overlay.setAlpha(1)
    this.lamps.forEach((light) => light.setAlpha(0))
    this.lightBracelets([this.player])
    this.floatText(this.player, '5', '#8fe6ff')
    this.pose(this.player, 'think')
    await this.wait(1500)
    await this.setDark(false)
    this.pose(this.player, 'idle')
    // Adrian frappe à la porte pendant que Lena compte ses pas le long du mur.
    const scenes: Promise<void>[] = []
    if (this.player !== 'adrian') scenes.push(this.adrianTriesTheDoor())
    if (this.player !== 'lena') scenes.push(this.walk('lena', { x: 432, y: 912 }))
    await Promise.all(scenes)
  }

  private async adrianTriesTheDoor(): Promise<void> {
    this.look('adrian')
    await this.walk('adrian', SPOTS.door)
    this.look(SPOTS.door)
    this.faceUp('adrian')
    await this.knock()
  }

  /** Tourne un personnage vers le mur du fond, à l'arrêt. */
  private faceUp(who: CharacterId): void {
    this.pose(who, 'idle')
    this.actors[who].sprite.play(`${who}-walk-up`).stop()
  }

  /** Met en scène un événement. La promesse se termine quand l'animation est finie. */
  async perform(event: GameEvent): Promise<void> {
    const who = personOf(event)
    const { target, data } = event
    this.sendHome()
    switch (event.type) {
      case 'scene':
        if (event.text === 'wake_up') await this.wakeUp()
        else if (event.text === 'door') await this.gatherAtDoor()
        else if (event.text === 'reveal_n') await this.revealLetter()
        return
      case 'points':
        await this.showPoints(event)
        return
      case 'wrist_shown':
      case 'whisper':
        if (who && target) await this.giveCode(who, target, event.type === 'whisper')
        return
      case 'locker_opened':
        if (who) await this.openLocker(who, String(data.how))
        return
      case 'code_failed':
        if (!who) return
        this.look(LOCKER_SPOTS[who])
        this.makeRoom(LOCKER_SPOTS[who], who)
        await this.walk(who, LOCKER_SPOTS[who])
        this.pose(who, 'interact')
        await this.wait(500)
        sounds.codeRefused()
        this.emote(who, 'betrayal')
        await this.wait(700)
        return
      case 'inspected':
        if (!who) return
        this.look(who)
        this.pose(who, 'take')
        await this.wait(850)
        this.pose(who, 'think')
        await this.wait(400)
        this.rest(who)
        return
      case 'lever_inspected':
        if (!who) return
        this.look(SPOTS.threshold)
        this.makeRoom(SPOTS.threshold, who)
        await this.walk(who, SPOTS.threshold)
        this.emote(who, 'interact', LEVER_X, 900)
        await this.wait(700)
        this.leaving.add(who)
        return
      case 'fragment_inserted':
      case 'fragment_rejected':
        if (who) await this.useLock(who, event.type === 'fragment_inserted')
        return
      case 'fragment_hidden':
        if (!who) return
        this.look(who)
        this.emote(who, 'fear')
        sounds.fear()
        await this.wait(500)
        return
      case 'lock_complete':
        this.look(SPOTS.lock)
        sounds.lockComplete()
        this.burst({ x: 688, y: 494 }, 0xffd27a)
        this.shake(180, 0.003)
        await this.wait(700)
        return
      case 'lever_taken':
        if (!who) return
        this.look(SPOTS.lever)
        this.makeRoom(SPOTS.lever, who)
        await this.walk(who, SPOTS.lever)
        await this.pullRoomLever(who)
        return
      case 'lever_retaken':
        if (!who) return
        this.look(SPOTS.lever)
        await this.walk(who, SPOTS.lever)
        await this.pullRoomLever(who)
        return
      case 'pass_refused':
      case 'lever_refused':
        if (!who) return
        this.look(who)
        this.emote(who, 'think')
        await this.wait(250)
        return
      case 'passed':
        if (!who) return
        await this.moveDoor(1)
        await this.crossDoor(who)
        return
      case 'darkness':
        if (!who) return
        this.look(who)
        await this.wait(400)
        await this.setDark(true)
        this.lightBracelets([who, this.player])
        sounds.footstepsBehindDoor()
        await this.wait(2700)
        return
      case 'lever_released':
        if (!who) return
        this.letGo(who)
        this.emote(who, 'fear', undefined, 1600)
        sounds.leverReleased()
        this.roomLever.setFrame(0)
        await this.moveDoor(0.5, 650)
        return
      case 'lever_kept':
        await this.wait(500)
        return
      case 'nobody_came':
        sounds.failed()
        this.look(SPOTS.threshold)
        await this.wait(900)
        return
      case 'came_back':
        if (who) await this.comeBack(who, data.with_n === true)
        return
      case 'returner_refused':
        if (!who) return
        this.look(SPOTS.threshold)
        this.letGo(who)
        this.pose(who, 'betrayal')
        this.thresholdLever.setFrame(0)
        this.letters[0].setAlpha(0) // N repart avec celui qui le portait
        await this.wait(700)
        await this.walk(who, LANDING_SPOTS[who], true)
        return
      case 'door_shut':
        sounds.slam()
        await this.moveDoor(0, 160)
        this.shake(320, 0.009)
        await this.wait(500)
        return
      case 'light_back':
        await this.setDark(false)
        if (this.doorOpening < 0.1) await this.knock()
        return
      case 'holder_saved':
        if (who) await this.saveHolder(who)
        return
      case 'last_call':
        if (who) this.look(who)
        await this.knock()
        return
      case 'stayed':
        if (who) this.emote(who, 'think')
        await this.wait(260)
        return
      case 'eliminated':
        this.roomLever.setFrame(0)
        WHO.forEach((id) => { this.letGo(id); this.rest(id) }) // plus rien à tenir
        if (who) await this.descend(who)
        return
      case 'memory':
        sounds.memory()
        return
      case 'floor_finished':
        if (data.success) await this.climbStairs()
        return
    }
  }

  // ------------------------------------------------------------ petites scènes

  private async gatherAtDoor(): Promise<void> {
    this.wrist = false
    this.leaving.clear()
    this.look(SPOTS.door)
    await Promise.all(WHO.map((who) => this.walk(who, WAITING_SPOTS[who])))
    WHO.forEach((who) => this.faceUp(who))
    await this.wait(300)
  }

  /** Abaisse le levier de la salle et soulève la porte. */
  private async pullRoomLever(who: CharacterId): Promise<void> {
    this.pose(who, 'interact', LEVER_X)
    await this.wait(220)
    sounds.lever()
    this.roomLever.setFrame(1)
    this.grip(who)
    await this.moveDoor(1)
  }

  /** Franchit la porte et gagne sa place sur le palier. */
  private async crossDoor(who: CharacterId): Promise<void> {
    this.look(SPOTS.door)
    this.makeRoom(SPOTS.door, who)
    await this.walk(who, SPOTS.door)
    this.look({ x: SPOTS.door.x, y: LANDING_SPOTS[who].y })
    await this.walk(who, LANDING_SPOTS[who], true)
    this.inside.add(who)
  }

  private async giveCode(who: CharacterId, target: CharacterId, whisper: boolean): Promise<void> {
    this.look(target)
    await this.walk(who, this.besides(who, target))
    const [from, to] = [this.actors[who].sprite, this.actors[target].sprite]
    this.pose(who, whisper ? 'whisper' : 'interact', to.x)
    this.pose(target, 'idle', from.x)
    if (whisper) sounds.whisper()
    else {
      sounds.showCode()
      this.burst({ x: (from.x + to.x) / 2, y: from.y - 62 }, 0x7fe3ff)
    }
    await this.wait(whisper ? 1000 : 800)
    this.rest(who)
    this.leaving.add(who)
  }

  private async openLocker(who: CharacterId, how: string): Promise<void> {
    if (how !== 'automatic') {
      this.look(LOCKER_SPOTS[who])
      this.makeRoom(LOCKER_SPOTS[who], who)
      await this.walk(who, LOCKER_SPOTS[who])
      this.pose(who, how === 'forced' ? 'anger' : 'interact')
      await this.wait(how === 'forced' ? 300 : 550)
    }
    if (how === 'forced') {
      sounds.smash()
      this.shake(260, 0.008)
    } else sounds.locker()
    const lid = this.lids[who]
    this.burst({ x: lid.x + 53, y: lid.y - 18 }, 0xffc46b)
    await this.tween({ targets: lid, alpha: 0, y: lid.y - 26, duration: how === 'automatic' ? 260 : 420 })
    lid.setVisible(false)
    if (how !== 'automatic') this.emote(who, 'joy')
    await this.wait(how === 'automatic' ? 120 : 350)
  }

  private async useLock(who: CharacterId, accepted: boolean): Promise<void> {
    this.look(SPOTS.lock)
    this.makeRoom(SPOTS.lock, who)
    await this.walk(who, SPOTS.lock)
    this.pose(who, 'take', 688)
    await this.wait(450)
    this.burst({ x: 688, y: 494 }, accepted ? 0xffd27a : 0xff5a3c)
    if (accepted) sounds.insert()
    else {
      sounds.lockRefused()
      this.shake(160, 0.004)
      this.emote(who, 'fear')
    }
    await this.wait(550)
    this.leaving.add(who) // on s'écarte ensuite pour laisser la place au suivant
  }

  private async comeBack(who: CharacterId, withLetter: boolean): Promise<void> {
    if (!this.dark) this.look(SPOTS.threshold)
    // Si plusieurs reviennent ensemble, chacun a sa place autour du levier.
    const place = THRESHOLD_SPOTS.find((spot) => this.isFree(spot, who)) ?? SPOTS.threshold
    await this.walk(who, place, true)
    this.grip(who)
    this.thresholdLever.setFrame(1)
    sounds.lever()
    if (withLetter) {
      this.burst(LETTERS[0], 0x7fe3ff)
      this.letters[0].setAlpha(1)
    }
    if (this.dark) {
      sounds.bracelet()
      const lit = WHO.filter((id) => this.actors[id].glow.getData('lit') === true)
      this.lightBracelets([...lit, who])
      this.look(SPOTS.threshold)
    }
    await this.wait(650)
  }

  private async saveHolder(who: CharacterId): Promise<void> {
    if (this.dark) await this.setDark(false)
    await this.moveDoor(1, 500)
    this.letGo(who)
    await this.crossDoor(who)
    this.roomLever.setFrame(0)
    this.emote(who, 'victory', undefined, 1500)
    sounds.saved()
    await this.moveDoor(0)
    await this.wait(400)
  }

  /** N s'allume dans le levier du seuil, puis dans le bois du cinquième lit. */
  private async revealLetter(): Promise<void> {
    sounds.letterRevealed()
    for (const letter of this.letters) {
      this.look({ x: letter.x, y: letter.y + 60 })
      await this.wait(500)
      this.burst(letter, 0x7fe3ff)
      await this.tween({ targets: letter, alpha: 1, duration: 600 })
      await this.wait(900)
    }
  }

  /** Chacun monte à son tour : le suivant part quand la première marche est libre. */
  private async climbStairs(): Promise<void> {
    this.look({ x: SPOTS.stairs.x, y: 260 })
    const people = WHO.filter((who) => this.actors[who].sprite.visible)
    // Le plus proche de l'escalier d'abord : personne ne traverse un autre.
    people.sort((a, b) => this.toStairs(a) - this.toStairs(b))
    const climbs: Promise<void>[] = []
    for (const who of people) {
      this.letGo(who)
      await this.walk(who, SPOTS.stairs, true)
      climbs.push(this.climb(who))
      await this.wait(320)
    }
    await Promise.all(climbs)
  }

  private toStairs(who: CharacterId): number {
    const { sprite } = this.actors[who]
    return Math.hypot(sprite.x - SPOTS.stairs.x, sprite.y - SPOTS.stairs.y)
  }

  private async climb(who: CharacterId): Promise<void> {
    const { sprite } = this.actors[who]
    this.actors[who].hidden = true // le nom ne reste pas en bas des marches
    sprite.play(`${who}-walk-up`, true)
    await this.tween({ targets: sprite, y: 120, alpha: 0, scale: SCALE * 0.7, duration: 850 })
    sprite.setVisible(false).setScale(SCALE)
  }
}

export const startScene = (parent: HTMLElement) =>
  startRoom(parent, (onReady, onFailure) => new FloorOneScene(onReady, onFailure))
