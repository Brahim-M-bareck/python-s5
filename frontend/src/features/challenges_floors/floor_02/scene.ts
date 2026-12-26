/** Pièce de l'étage 2 : lampes, dossiers, bureau de l'archiviste, broyeur et photographie. */

import * as Phaser from 'phaser'
import type { Point } from '../shared/floor-plan'
import { DARK_LEVEL, DEPTH, LIGHT_LEVEL, RoomScene, WHO, calm, startRoom } from '../shared/room-scene'
import { enterRoom, setMood, sounds } from '../shared/sound'
import { Cinema } from './cinema'
import { CHAIRS, CHAIR_OF, DESK_FRAME, DESK_SPOTS, DOOR, HOME_SPOTS, PLAN, QUEUE, SPOTS, TRAY_STEP } from './map'
import { personOf, type CharacterId, type FloorTwoView, type GameEvent, type GameOption } from './types'

const LAMPS = [
  { x: 92, y: 270, r: 340 }, { x: 1284, y: 270, r: 340 },
  { x: 822, y: 372, r: 380 }, { x: 1238, y: 100, r: 260 },
  { x: 108, y: 528, r: 230 }, { x: 1268, y: 528, r: 230 },
]
const DOOR_LIP = 14 // bas de la porte encore visible quand elle est ouverte
const PALM = { x: 122 / 236, y: 94 / 240 } // main de la silhouette, en proportion de l'image
const EMBER = { calm: 0xff8a3c, angry: 0xff2414 }

export class FloorTwoScene extends RoomScene {
  private ember!: Phaser.GameObjects.Image
  private spill!: Phaser.GameObjects.Image // lumière de l'escalier qui entre par la porte
  private papers = new Map<string, Phaser.GameObjects.Image>()
  private screen: Cinema | null = null // photographie ou souvenir affiché en plein écran
  private present: CharacterId[] = [...WHO]

  constructor(onReady: () => void, onFailure: (file: string) => void) {
    super({
      key: 'floor-02', folder: 'floor_02', plan: PLAN, door: DOOR, lamps: LAMPS,
      knockAt: { x: 250, y: 200 }, descentAt: { x: 688, y: 784 },
    }, onReady, onFailure)
  }

  protected loadRoom(folder: string): void {
    for (const name of ['chair', 'photo', 'paper', 'paper_flat', 'crate']) {
      this.load.image(name, `${folder}${name}.png`)
    }
    this.load.spritesheet('glass_door', `${folder}glass_door.png`, { frameWidth: 472, frameHeight: 480 })
  }

  protected buildRoom(): void {
    for (const { x, y } of CHAIRS) {
      this.add.image(x, y, 'chair').setOrigin(0).setDepth(y + 96)
    }
    this.spill = this.add.image(SPOTS.exit.x - 16, SPOTS.exit.y - 14, 'light').setDisplaySize(330, 200)
      .setTint(0xffb066).setBlendMode(Phaser.BlendModes.ADD).setDepth(DEPTH.glow).setAlpha(0)
    this.ember = this.add.image(SPOTS.machine.x, SPOTS.machine.y, 'light').setDisplaySize(210, 210)
      .setBlendMode(Phaser.BlendModes.ADD).setTint(EMBER.calm).setAlpha(0.35).setDepth(DEPTH.glow)
    this.tweens.add({
      targets: this.ember, scale: this.ember.scale * 1.12, duration: 1500, yoyo: true, repeat: -1, ease: 'Sine.inOut',
    })
    // Une seule des cinq tasses fume encore.
    this.add.particles(724, 408, 'light', {
      lifespan: 1700, frequency: 240, speedY: { min: -24, max: -14 }, speedX: { min: -4, max: 4 },
      scale: { start: 0.05, end: 0.16 }, alpha: { start: 0.35, end: 0 }, tint: 0xdfe6ea,
    }).setDepth(DEPTH.glow)
  }

  // ------------------------------------------------------------ interface publique

  /** Place tout le monde selon l'état officiel. */
  sync(view: FloorTwoView): void {
    this.player = view.player
    this.present = view.characters.filter((c) => !c.eliminated).map((c) => c.id)
    for (const who of WHO) {
      const here = this.present.includes(who)
      // Pendant les tours du bureau, chacun reste devant : les cartes ne le cachent pas.
      this.put(who, (view.phase === 'desk' ? DESK_SPOTS : HOME_SPOTS)[who])
      this.actors[who].sprite.setVisible(here)
    }
    this.papers.forEach((paper) => paper.destroy())
    this.papers.clear()
    view.documents.filter((d) => d.status === 'proposed').forEach((d) => {
      this.papers.set(d.id, this.sheet(this.trayPlace(), true))
    })
    this.setFrame(view.phase === 'desk' ? DESK_FRAME : null)
    this.overlay.setAlpha(LIGHT_LEVEL)
    this.lightBracelets([])
    this.showDoor(0)
    enterRoom(2, false)
    this.followPlayer()
  }

  protected spotOf({ place, target }: GameOption): Point | null {
    if (place === 'character') return target && this.besides(this.player, target)
    if (place === 'shredder') return SPOTS.shredder
    if (place === 'desk') return DESK_SPOTS[this.player]
    return null
  }

  /** Celui qui gêne retourne à sa chaise. */
  protected override homeOf = (who: CharacterId): Point => HOME_SPOTS[who]

  /** La porte monte dans le linteau ; son bas reste visible et la lumière de l'escalier entre. */
  protected override showDoor(opening: number): void {
    this.doorOpening = opening
    const hidden = (DOOR.height - DOOR_LIP) * opening
    this.door.setCrop(0, hidden, DOOR.width, DOOR.height - hidden).setY(DOOR.top - hidden)
    this.spill.setAlpha(opening * 0.45)
  }

  /** L'archiviste n'a pas de corps mobile : seules ses braises réagissent. */
  override speak(event: GameEvent): void {
    if (event.actor !== 'archivist') return super.speak(event)
    this.look({ x: SPOTS.machine.x, y: SPOTS.machine.y + 120 }) // sans effet devant la photographie
    const angry = event.data.mood === 'forgery' || event.data.mood === 'timeout'
    this.glowEmber(angry)
    sounds.archivist(angry)
  }

  async perform(event: GameEvent): Promise<void> {
    const actor = personOf(event)
    const who = actor && this.isHere(actor) ? actor : null // un éliminé n'a plus de gestes
    const { target, data } = event
    const document = String(data.document)
    switch (event.type) {
      case 'scene':
        if (event.text === 'lamps') await this.lightLamps()
        else if (event.text === 'files') await this.findFiles()
        else if (event.text === 'desk') await this.wakeArchivist()
        else if (event.text === 'photo') await this.showPhoto()
        else if (event.text === 'flash') await this.flash()
        return
      case 'empty_chair':
        await this.showEmptyChair(target)
        return
      case 'points':
        await this.showPoints(event)
        return
      case 'file_read':
        if (!who) return
        this.look(who)
        this.pose(who, 'think')
        sounds.fileRead()
        await this.wait(900)
        this.rest(who)
        return
      case 'file_kept':
        if (!who) return
        this.look(who)
        this.emote(who, 'take', undefined, 700)
        sounds.paper()
        await this.wait(600)
        return
      case 'file_returned':
        if (who && target) await this.handOver(who, target)
        return
      case 'file_shredded':
        if (who) await this.shred(who)
        return
      case 'examined':
        if (!who) return
        this.look(DESK_SPOTS[who])
        await this.walk(who, DESK_SPOTS[who])
        this.pose(who, 'take')
        sounds.paper()
        await this.wait(520)
        this.emote(who, 'think', undefined, 900)
        await this.wait(260)
        return
      case 'announced':
        if (!who) return
        this.look(who)
        this.emote(who, data.as_true ? 'talk' : 'anger', undefined, 1100)
        await this.wait(500)
        return
      case 'gesture': // le petit geste de celui qui ment
        if (!who) return
        this.look(who)
        this.emote(who, who === 'adrian' ? 'think' : 'take', undefined, 1100)
        await this.wait(700)
        return
      case 'deposited':
        if (who) await this.deposit(who, document)
        return
      case 'withdrawn':
        if (who) await this.withdraw(who, document)
        return
      case 'action_lost': // seul le joueur voit son personnage arriver trop tard
        if (who === this.player) await this.arriveTooLate(who)
        return
      case 'claim_disproved':
        if (!who) return
        this.look(who)
        sounds.fear()
        this.emote(who, 'fear')
        await this.wait(500)
        return
      case 'archived':
        await this.archive(who, document, data.is_true === true)
        return
      case 'floor_solved':
        sounds.saved()
        await this.lookAtExit()
        await this.moveDoor(1)
        await this.wait(500)
        return
      case 'shadow_box': // la vérité oubliée tombe dans une boîte marquée 7
        await this.dropShadow()
        return
      case 'vote_opened':
        setMood('tense')
        this.setFrame(null)
        this.look({ x: 688, y: 640 })
        await this.gather()
        this.showVotes(data.votes) // voix déjà contre ceux qui ont touché au faux
        await this.wait(900)
        return
      case 'votes_counted':
        this.look({ x: 688, y: 640 })
        this.showVotes(data.votes)
        sounds.vote()
        await this.wait(2200)
        return
      case 'eliminated':
        if (who) await this.descend(who)
        this.present = this.present.filter((id) => id !== who)
        return
      case 'word_broken':
        if (!who) return
        this.look(who)
        sounds.fear()
        this.emote(who, 'fear')
        await this.wait(500)
        return
      case 'memory':
        sounds.memory()
        return
      case 'floor_finished':
        await this.leave()
        return
    }
  }

  /** Une croix par voix, au-dessus de chaque nom. */
  private showVotes(votes: unknown): void {
    for (const [id, count] of Object.entries((votes ?? {}) as Record<CharacterId, number>)) {
      const who = id as CharacterId
      if (count && this.isHere(who)) this.floatText(who, '✖'.repeat(count), '#ff8a73', 1700)
    }
  }

  /** La lumière se pose un instant sur la chaise de la personne disparue. */
  private async showEmptyChair(missing: CharacterId | null): Promise<void> {
    const { x, y } = missing ? CHAIR_OF[missing] : CHAIRS[2]
    this.look({ x: 688, y: 680 })
    sounds.emptyChair()
    const halo = this.add.image(x + 36, y + 46, 'light').setDisplaySize(230, 230).setTint(0x9fe2f0)
      .setBlendMode(Phaser.BlendModes.ADD).setDepth(DEPTH.glow).setAlpha(0)
    await this.tween({ targets: halo, alpha: 0.6, duration: 700 })
    await this.wait(900)
    this.tweens.add({ targets: halo, alpha: 0, delay: 1500, duration: 900, onComplete: () => halo.destroy() })
  }

  // ------------------------------------------------------------ objets

  private glowEmber(angry: boolean): void {
    this.ember.setTint(angry ? EMBER.angry : EMBER.calm)
    this.tweens.add({ targets: this.ember, alpha: { from: 1, to: 0.35 }, duration: 1300 })
  }

  /** Une feuille : de face dans une main, à plat sur le bureau. */
  private sheet(at: Point, flat = false): Phaser.GameObjects.Image {
    const image = this.add.image(at.x, at.y, flat ? 'paper_flat' : 'paper')
    // À plat, elle fait partie du bureau : les personnages placés devant passent devant elle.
    if (flat) image.setDepth(0).setData('place', Math.round((at.x - SPOTS.tray.x) / TRAY_STEP))
    else image.setDepth(DEPTH.front)
    return image
  }

  /** Reprend une feuille posée sur le bureau : elle redevient une feuille tenue de face. */
  private pickUp(document: string): Phaser.GameObjects.Image | null {
    const flat = this.papers.get(document)
    this.papers.delete(document)
    if (!flat) return null
    const paper = this.sheet({ x: flat.x, y: flat.y })
    flat.destroy()
    return paper
  }

  private trayPlace(): Point {
    const taken = [...this.papers.values()].map((paper) => Number(paper.getData('place')))
    const place = [0, 1, 2].find((index) => !taken.includes(index)) ?? 0
    return { x: SPOTS.tray.x + place * TRAY_STEP, y: SPOTS.tray.y }
  }

  private handOf(who: CharacterId): Point {
    const { sprite } = this.actors[who]
    return { x: sprite.x, y: sprite.y - 66 }
  }

  /** Fait voler une feuille en arc de cercle. */
  private async fly(paper: Phaser.GameObjects.Image, to: Point, duration = 520): Promise<void> {
    sounds.paperFlies()
    const from = { x: paper.x, y: paper.y }
    await this.tween({
      targets: paper, x: to.x, duration, ease: 'Sine.inOut', angle: { from: -14, to: 0 },
      onUpdate: (tween: Phaser.Tweens.Tween) => {
        const t = tween.progress
        paper.y = from.y + (to.y - from.y) * t - Math.sin(t * Math.PI) * 46
      },
    })
    paper.setPosition(to.x, to.y)
  }

  private async handOver(who: CharacterId, target: CharacterId): Promise<void> {
    this.look(target)
    await this.walk(who, this.besides(who, target))
    const toward = this.actors[target].sprite.x
    this.pose(who, 'interact', toward)
    this.pose(target, 'idle', this.actors[who].sprite.x)
    const file = this.sheet(this.handOf(who))
    await this.fly(file, this.handOf(target), 420)
    file.destroy()
    this.pose(who, 'idle')
    void this.walk(who, HOME_SPOTS[who])
  }

  private async shred(who: CharacterId): Promise<void> {
    this.look(SPOTS.shredder)
    await this.walk(who, SPOTS.shredder)
    this.pose(who, 'take')
    const file = this.sheet(this.handOf(who))
    await this.fly(file, { x: 1060, y: 110 })
    file.destroy()
    sounds.shred()
    this.shake(700, 0.003)
    for (let i = 0; i < 5; i++) {
      this.burst({ x: 1010 + i * 22, y: 330 }, 0xf0dfb8)
      await this.wait(170)
    }
    this.pose(who, 'idle')
    void this.walk(who, HOME_SPOTS[who])
  }

  private async deposit(who: CharacterId, document: string): Promise<void> {
    this.look(DESK_SPOTS[who])
    await this.walk(who, DESK_SPOTS[who])
    this.pose(who, 'take', SPOTS.tray.x)
    const to = this.trayPlace()
    const paper = this.sheet(this.handOf(who))
    await this.fly(paper, to)
    paper.destroy()
    this.papers.set(document, this.sheet(to, true)) // posée à plat sur le bureau
    this.glowEmber(false)
    this.pose(who, 'idle')
  }

  private async withdraw(who: CharacterId, document: string): Promise<void> {
    this.look(DESK_SPOTS[who])
    await this.walk(who, DESK_SPOTS[who])
    this.pose(who, 'take', SPOTS.tray.x)
    const paper = this.pickUp(document)
    if (paper) await this.fly(paper, this.handOf(who))
    paper?.destroy()
    this.pose(who, 'idle')
  }

  /** Le joueur tend la main vers le bureau, puis renonce. */
  private async arriveTooLate(who: CharacterId): Promise<void> {
    this.look(DESK_SPOTS[who])
    await this.walk(who, DESK_SPOTS[who])
    this.pose(who, 'take', SPOTS.tray.x)
    await this.wait(300)
    sounds.tooLate()
    this.pose(who, 'think')
    await this.wait(400)
    this.pose(who, 'idle')
  }

  /** Signature, silence, puis verdict : tiroir pour une vérité, flammes pour un faux. */
  private async archive(signer: CharacterId | null, document: string, isTrue: boolean): Promise<void> {
    if (signer) {
      this.look(DESK_SPOTS[signer])
      await this.walk(signer, DESK_SPOTS[signer])
      this.pose(signer, 'interact', SPOTS.tray.x)
      sounds.sign()
      await this.wait(500)
    }
    this.look({ x: SPOTS.machine.x, y: 380 })
    await this.wait(800)
    this.glowEmber(!isTrue)
    const paper = isTrue ? this.pickUp(document) : this.papers.get(document)
    this.papers.delete(document)
    if (isTrue) {
      sounds.stamp()
      if (paper) await this.fly(paper, SPOTS.drawers, 700)
      this.burst(SPOTS.drawers, 0xffd27a)
      sounds.drawer()
    } else {
      sounds.forgery()
      this.shake(380, 0.009)
      if (paper) {
        this.burst(paper, 0xff3a1c)
        await this.tween({ targets: paper, alpha: 0, scale: 0.3, duration: 700 })
      }
    }
    paper?.destroy()
    if (signer) this.pose(signer, 'idle')
    await this.wait(250)
  }

  /** Une boîte marquée 7 apparaît sur le sol dégagé, avale la feuille, puis s'efface. */
  private async dropShadow(): Promise<void> {
    const { x, y } = SPOTS.box
    this.setFrame(null)
    this.look({ x: PLAN.width / 2, y })
    const crate = this.add.image(x, y, 'crate').setOrigin(0.5, 1).setDepth(y - 12).setAlpha(0)
    await this.tween({ targets: crate, alpha: 1, duration: 520 })
    this.overflow = 0 // la vue est revenue dans la pièce après la porte de sortie
    this.fitCamera()
    await this.wait(400)
    const paper = this.sheet({ x, y: y - 260 })
    await this.tween({ targets: paper, y: y - 124, duration: 800, ease: 'Quad.in' })
    sounds.crate()
    await this.tween({ targets: paper, y: y - 106, scaleY: 0.1, alpha: 0.4, duration: 260 }) // dans la fente
    paper.destroy()
    this.burst({ x, y: y - 108 }, 0xe0b878)
    await this.wait(1600) // le temps de lire le 7
    this.tweens.add({ targets: crate, alpha: 0, delay: 2500, duration: 700, onComplete: () => crate.destroy() })
  }

  // ------------------------------------------------------------ scènes

  /** L'entrée : le noir, puis les lampes s'allument une à une. */
  private async lightLamps(): Promise<void> {
    this.dark = true
    this.overlay.setAlpha(1)
    this.tweens.killTweensOf(this.lamps)
    this.lamps.forEach((lamp) => lamp.setAlpha(0))
    this.lightBracelets(this.present)
    this.present.forEach((who, index) => {
      this.actors[who].sprite.setPosition(SPOTS.entrance.x + (index - (this.present.length - 1) / 2) * 70, SPOTS.entrance.y)
    })
    // Sur un écran bas, la vue descend pour garder tout le monde à l'image.
    const seen = this.scale.height / this.cameras.main.zoom
    this.look({ x: 688, y: Math.max(620, SPOTS.entrance.y + 40 - seen / 2 + this.aim) })
    await this.wait(700)
    for (const [index, lamp] of this.lamps.entries()) {
      sounds.lamp()
      this.tweens.add({ targets: lamp, alpha: 0.26, duration: 260 })
      this.tweens.add({
        targets: this.overlay, duration: 260,
        alpha: DARK_LEVEL - (DARK_LEVEL - LIGHT_LEVEL) * ((index + 1) / this.lamps.length),
      })
      await this.wait(300)
    }
    this.dark = false
    this.lightBracelets([])
    await this.gather()
  }

  private async gather(): Promise<void> {
    await Promise.all(this.present.map((who) => this.walk(who, HOME_SPOTS[who])))
  }

  /** Un dossier scellé quitte les rayonnages et arrive dans les mains de chacun. */
  private async findFiles(): Promise<void> {
    this.look({ x: 688, y: 620 })
    await Promise.all(this.present.map(async (who, index) => {
      await this.wait(200 + index * 160)
      const hand = this.handOf(who)
      const file = this.sheet({ x: hand.x + (688 - hand.x) * 0.4, y: 230 })
      this.emote(who, 'take', undefined, 1400)
      await this.fly(file, hand, 760)
      await this.wait(420)
      file.destroy()
    }))
  }

  private async wakeArchivist(): Promise<void> {
    await this.gather()
    this.setFrame(DESK_FRAME)
    this.followPlayer() // la vue se pose sur le bureau
    sounds.archivistWakes()
    this.glowEmber(false)
    await this.wait(700)
  }

  /** Fige la pièce derrière un rideau. L'image se place ensuite par rapport à l'écran. */
  private openScreen(): Cinema {
    this.cinema = true
    this.cameras.main.stopFollow()
    this.screen ??= new Cinema(this)
    return this.screen
  }

  private async closeScreen(): Promise<void> {
    if (!this.screen) return
    sounds.photoEnds()
    await this.tween({ targets: this.screen.veil, alpha: 0, duration: 600 })
    this.screen.close()
    this.screen = null
    this.cinema = false
    this.setFrame(null)
    this.fitCamera()
  }

  /** La photographie de cinq personnes. Elle reste affichée pendant tout le dialogue. */
  private async showPhoto(): Promise<void> {
    const screen = this.openScreen()
    await this.tween({ targets: screen.veil, alpha: 0.93, duration: 600 })
    const photo = screen.show(this.add.image(0, 0, 'photo'))
    sounds.photo()
    if (!calm()) {
      screen.offset.y = 50
      photo.setAngle(-3)
      this.tweens.add({ targets: screen.offset, y: 0, duration: 1100, ease: 'Sine.out' })
      this.tweens.add({ targets: photo, angle: 0, duration: 1100, ease: 'Sine.out' })
    }
    await this.tween({ targets: photo, alpha: 1, duration: 1000 })
    await this.wait(1000)
  }

  /** Trois coups contre une porte de verre, vus par ceux qui sont du bon côté. */
  private async flash(): Promise<void> {
    const screen = this.openScreen()
    await this.tween({ targets: screen.veil, alpha: 1, duration: 450 })
    const glass = screen.show(this.add.sprite(0, 0, 'glass_door', 0))
    await this.tween({ targets: glass, alpha: 1, duration: 420 })
    await this.wait(700) // on reconnaît d'abord la silhouette
    for (let i = 0; i < 3; i++) {
      sounds.knock()
      glass.setFrame(1)
      this.ripple(screen)
      this.shake(90, 0.005)
      await this.wait(240)
      glass.setFrame(0)
      await this.wait(210)
    }
    glass.setFrame(1) // la main reste contre la vitre
    await this.wait(1100)
    await this.tween({ targets: glass, alpha: 0, duration: 700 })
    await this.closeScreen()
  }

  /** Onde claire sur le verre, à l'endroit du coup. */
  private ripple(screen: Cinema): void {
    const { x, y, scale } = screen.pointOn(PALM.x, PALM.y)
    const depth = screen.veil.depth + 2
    for (const [index, size] of [1, 1.7].entries()) {
      const ring = this.add.ellipse(x, y, 70 * scale, 70 * scale).setStrokeStyle(5 * scale, 0xf2feff)
        .setScrollFactor(0).setDepth(depth)
      this.tweens.add({
        targets: ring, scale: 2.4 * size, alpha: 0, delay: index * 70, duration: 420, ease: 'Quad.out',
        onComplete: () => ring.destroy(),
      })
    }
  }

  /** Cadre la sortie : la vue déborde un peu de la pièce pour éviter les panneaux. */
  private async lookAtExit(): Promise<void> {
    this.setFrame(null)
    this.overflow = 230 // assez pour sortir de derrière le panneau du défi
    this.fitCamera()
    this.look(SPOTS.exit)
    await this.wait(300)
  }

  /** Chacun rejoint la file ; le suivant part dès que la porte est dégagée. */
  private async leave(): Promise<void> {
    await this.lookAtExit()
    void this.moveDoor(1)
    const distance = (who: CharacterId) => {
      const { sprite } = this.actors[who]
      return Math.hypot(sprite.x - SPOTS.exit.x, sprite.y - SPOTS.exit.y)
    }
    const people = this.present.filter((who) => this.isHere(who)).sort((a, b) => distance(a) - distance(b))
    let clear: Promise<void> = this.wait(700) // le temps que la porte se lève
    const departures = people.map((who, index) => {
      const inLine = this.walk(who, QUEUE[index])
      const before = clear
      let release = () => {}
      clear = new Promise((resolve) => { release = resolve })
      return (async () => {
        await Promise.all([inLine, before])
        await this.passExit(who, index > 0, release)
      })()
    })
    await Promise.all(departures)
  }

  /** Franchit la porte. `onClear` est appelé quand le seuil est libre pour le suivant. */
  private async passExit(who: CharacterId, fromLine: boolean, onClear: () => void): Promise<void> {
    const actor = this.actors[who]
    if (fromLine) await this.walk(who, SPOTS.exit)
    this.time.delayedCall(260, onClear)
    await this.walk(who, SPOTS.beyond, true)
    actor.hidden = true // ni nom, ni ombre dans l'escalier
    await this.tween({ targets: actor.sprite, alpha: 0, y: actor.sprite.y - 36, duration: 420 })
    actor.sprite.setVisible(false)
  }
}

export const startScene = (parent: HTMLElement) =>
  startRoom(parent, (onReady, onFailure) => new FloorTwoScene(onReady, onFailure))
