/**
 * Base commune aux pièces du jeu : personnages, marche, caméra, lumière et gestes.
 * Chaque étage hérite de cette classe et n'ajoute que ses décors et ses scènes.
 */

import * as Phaser from 'phaser'
import { SERVER } from './server'
import type { Box, FloorPlan, Point } from './floor-plan'
import { language, onLanguageChange, say } from './language'
import { setDarkness, setHurried, sounds } from './sound'
import { FIRST_NAME, personOf, type CharacterId, type GameEvent, type GameOption } from './types'

export const WHO: CharacterId[] = ['victor', 'lena', 'adrian', 'emma']
export const SCALE = 3
const SPEED = 230 // pixels par seconde
const HURRY = 3 // vitesse des animations quand le joueur appuie sur Espace ou clique
const ELBOW_ROOM = 56 // distance minimale entre deux personnages arrêtés
export const LIGHT_LEVEL = 0.34 // assombrissement normal de la pièce
export const DARK_LEVEL = 0.965
export const DEPTH = { overlay: 5000, glow: 5100, front: 5200, label: 6000 }

type Facing = 'down' | 'left' | 'right' | 'up'
type Pose =
  | 'idle' | 'think' | 'talk' | 'interact' | 'take' | 'whisper'
  | 'joy' | 'anger' | 'fear' | 'betrayal' | 'fallen' | 'victory'

/** Première image de chaque animation dans la planche d'un personnage. */
const WALK_START: Record<Facing, number> = { down: 0, left: 4, right: 8, up: 12 }
const POSE_START: Record<Pose, number> = {
  idle: 16, think: 20, talk: 24, interact: 28, take: 32, whisper: 36,
  joy: 40, anger: 44, fear: 48, betrayal: 52, fallen: 56, victory: 60,
}
const MOOD_POSE: Record<string, Pose> = {
  neutral: 'talk', smile: 'joy', angry: 'anger', scared: 'fear',
  wary: 'think', sad: 'fear', betrayal: 'betrayal', resigned: 'think',
}
/** Le système demande moins de mouvements : ni secousse, ni long déplacement de caméra. */
export const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

interface Actor {
  sprite: Phaser.GameObjects.Sprite
  shadow: Phaser.GameObjects.Ellipse
  glow: Phaser.GameObjects.Image
  label: Phaser.GameObjects.Text
  facing: Facing
  walk: number // numéro du trajet en cours, pour annuler l'ancien
  release: (() => void) | null // termine l'attente du trajet annulé
  goal: Point // place actuelle, ou place vers laquelle il marche
  mood: number // numéro de la dernière posture, pour ne pas effacer une posture plus récente
  holdsAt: number | null // abscisse du levier tenu : c'est alors sa posture de repos
  hidden: boolean // étiquette, ombre et halo masqués (descente, escalier)
  lift: number // décalage de l'étiquette quand deux noms se touchent
  stepAt: number
}

/** Ce qui distingue une pièce d'une autre. */
export interface Room {
  key: string
  folder: string // dossier des images, sous assets/public/maps/
  plan: FloorPlan
  door: { left: number; top: number; width: number; height: number }
  lamps: { x: number; y: number; r: number }[]
  knockAt: Point // endroit de la vitre où l'on frappe
  descentAt: Point // endroit où s'ouvre le sol de verre
}

export abstract class RoomScene extends Phaser.Scene {
  protected actors = {} as Record<CharacterId, Actor>
  protected door!: Phaser.GameObjects.Image
  protected doorOpening = 0
  protected overlay!: Phaser.GameObjects.Rectangle
  protected lamps: Phaser.GameObjects.Image[] = []
  protected marker!: Phaser.GameObjects.Ellipse
  protected keys: Record<string, Phaser.Input.Keyboard.Key> = {}
  protected player: CharacterId = 'victor'
  protected free = false // le joueur peut-il marcher librement ?
  protected dark = false
  private trips = new Set<Promise<void>>() // trajets encore en cours
  private cover = { top: 0, bottom: 0 } // hauteur d'écran cachée par les panneaux
  private frame: Box | null = null // zone à garder visible pendant que le joueur choisit
  private strolling = false // le joueur se promène : la caméra le suit
  protected overflow = 0 // marge que la caméra peut montrer autour de la pièce
  protected cinema = false // image plein écran : la caméra ne bouge plus

  constructor(
    protected readonly room: Room,
    private readonly onReady: () => void,
    private readonly onFailure: (file: string) => void,
  ) {
    super(room.key)
  }

  /** Images et objets propres à l'étage. */
  protected abstract loadRoom(folder: string): void
  protected abstract buildRoom(): void
  /** Endroit où se joue une action, ou null si elle se fait sur place. */
  protected abstract spotOf(option: GameOption): Point | null
  /** Met en scène un événement du serveur. */
  abstract perform(event: GameEvent): Promise<void>

  preload(): void {
    // Une image manquante ne doit jamais laisser un écran noir : la page propose de réessayer.
    this.load.on('loaderror', (file: Phaser.Loader.File) => this.onFailure(file.key))
    this.load.setCORS('anonymous')
    const maps = `${SERVER}/media/maps/`
    for (const who of WHO) {
      this.load.spritesheet(who, `${maps}floor_01/${who}.png`, { frameWidth: 48, frameHeight: 48 })
    }
    this.load.image('room', `${maps}${this.room.folder}/room.png`)
    this.load.image('door', `${maps}${this.room.folder}/door.png`)
    for (const part of ['pit', 'glass']) this.load.image(part, `${maps}floor_01/${part}.png`)
    this.loadRoom(`${maps}${this.room.folder}/`)
  }

  create(): void {
    const { plan, door } = this.room
    this.createTextures()
    this.add.image(0, 0, 'room').setOrigin(0).setDepth(-10)
    this.door = this.add.image(door.left, door.top, 'door').setOrigin(0).setDepth(door.top + door.height)
    this.marker = this.add.ellipse(0, 0, 74, 28).setStrokeStyle(4, 0xf3b65b).setVisible(false).setDepth(-1)
    this.tweens.add({ targets: this.marker, scale: 1.25, alpha: 0.35, duration: 650, yoyo: true, repeat: -1 })
    this.overlay = this.add
      .rectangle(-1200, -1200, plan.width + 2400, plan.height + 2400, 0x070409, 1)
      .setOrigin(0).setDepth(DEPTH.overlay).setAlpha(LIGHT_LEVEL)
    this.createLights()
    for (const who of WHO) this.createActor(who)
    this.createAnimations()
    this.buildRoom()

    this.cameras.main.setBackgroundColor('#0a0605')
    this.fitCamera()
    this.scale.on('resize', this.fitCamera, this)
    this.keys = this.input.keyboard!.addKeys('UP,DOWN,LEFT,RIGHT,Z,Q,S,D,W,A', false) as typeof this.keys
    this.input.on('pointerdown', (pointer: Phaser.Input.Pointer) => {
      // La porte reste fermée pour la promenade : on ne la franchit que par une action.
      if (!this.free) return
      this.stroll()
      void this.walk(this.player, { x: pointer.worldX, y: pointer.worldY }, false)
    })
    const stop = onLanguageChange(() => WHO.forEach((who) => this.writeName(who)))
    this.events.once(Phaser.Scenes.Events.DESTROY, stop)
    this.onReady()
  }

  /** Pose un personnage à sa place, sans animation. */
  protected put(who: CharacterId, place: Point): void {
    const actor = this.actors[who]
    this.stopWalk(actor)
    actor.goal = place
    actor.hidden = false
    actor.holdsAt = null
    actor.sprite.setPosition(place.x, place.y).setAlpha(1)
    this.writeName(who)
    this.pose(who, 'idle')
  }

  /** Écrit le prénom au-dessus d'un personnage, dans la langue choisie. */
  private writeName(who: CharacterId): void {
    const name = FIRST_NAME[who]
    const text = who === this.player ? say('{name} (vous)', { name }) : say(name)
    // En arabe, ces deux signes invisibles gardent les parenthèses du bon côté.
    this.actors[who].label.setText(language() === 'ar' ? `\u2067${text}\u2069` : text)
  }

  /** Dessine la tache de lumière ronde utilisée par toutes les lampes. */
  protected createTextures(): void {
    if (this.textures.exists('light')) return
    const canvas = this.textures.createCanvas('light', 256, 256)!
    const gradient = canvas.context.createRadialGradient(128, 128, 0, 128, 128, 128)
    gradient.addColorStop(0, 'rgba(255,255,255,0.85)')
    gradient.addColorStop(0.35, 'rgba(255,255,255,0.3)')
    gradient.addColorStop(1, 'rgba(255,255,255,0)')
    canvas.context.fillStyle = gradient
    canvas.context.fillRect(0, 0, 256, 256)
    canvas.refresh()
  }

  protected createLights(): void {
    this.lamps = this.room.lamps.map(({ x, y, r }, index) => {
      const light = this.add.image(x, y, 'light').setBlendMode(Phaser.BlendModes.ADD)
        .setDisplaySize(r * 2, r * 2).setTint(0xff9a3c).setAlpha(0.26).setDepth(DEPTH.glow)
      if (calm()) return light
      this.tweens.add({
        targets: light, scale: light.scale * 1.05, duration: 340 + index * 57,
        yoyo: true, repeat: -1, ease: 'Sine.inOut',
      })
      return light
    })
    this.add.particles(0, 0, 'light', {
      x: { min: 60, max: this.room.plan.width - 60 }, y: { min: 60, max: this.room.plan.height },
      lifespan: 7000, frequency: 170, quantity: 1, speedY: { min: -14, max: -4 },
      speedX: { min: -7, max: 7 }, scale: { min: 0.012, max: 0.028 },
      alpha: { start: 0.55, end: 0 }, tint: 0xffc98a, blendMode: 'ADD',
    }).setDepth(DEPTH.glow)
  }

  protected createActor(who: CharacterId): void {
    const x = 0
    const y = 0
    const shadow = this.add.ellipse(x, y, 58, 18, 0x000000, 0.42)
    // Ancre (24, 46) : les pieds touchent exactement la position logique.
    const sprite = this.add.sprite(x, y, who, 16).setOrigin(0.5, 46 / 48).setScale(SCALE)
    const glow = this.add.image(x, y - 58, 'light').setDisplaySize(130, 130).setTint(0x58d2ee)
      .setBlendMode(Phaser.BlendModes.ADD).setAlpha(0.16)
    const label = this.add.text(x, y - 142, '', {
      fontFamily: 'Amiri, Georgia, serif', fontSize: '20px', color: '#f6e8cb', stroke: '#160d08', strokeThickness: 5,
    }).setOrigin(0.5, 1)
    this.actors[who] = {
      sprite, shadow, glow, label, facing: 'down', walk: 0, release: null, goal: { x, y },
      mood: 0, holdsAt: null, hidden: false, lift: 0, stepAt: 0,
    }
  }

  protected createAnimations(): void {
    for (const who of WHO) {
      const frames = (start: number) => this.anims.generateFrameNumbers(who, { start, end: start + 3 })
      for (const [facing, start] of Object.entries(WALK_START)) {
        this.anims.create({ key: `${who}-walk-${facing}`, frames: frames(start), frameRate: 8, repeat: -1 })
      }
      for (const [pose, start] of Object.entries(POSE_START)) {
        this.anims.create({
          key: `${who}-${pose}`, frames: frames(start),
          frameRate: pose === 'idle' ? 3 : 6, repeat: pose === 'fallen' ? 0 : -1,
        })
      }
      // Tenir un levier : le bras reste tendu, avec un léger mouvement.
      this.anims.create({
        key: `${who}-hold`, frameRate: 1.5, repeat: -1,
        frames: this.anims.generateFrameNumbers(who, { start: POSE_START.interact + 1, end: POSE_START.interact + 2 }),
      })
    }
  }

  /** Agrandissement : la pièce remplit la fenêtre, ou la zone cadrée tient entre les panneaux. */
  private get zoom(): number {
    const { width, height } = this.scale
    const { plan } = this.room
    const filled = Math.max(width / plan.width, height / 860, 0.62, height / plan.height)
    if (!this.frame) return filled
    const { left, top, right, bottom } = this.frame
    return Math.min(filled, (width * 0.96) / (right - left), (height * 0.34) / (bottom - top))
  }

  protected fitCamera(): void {
    const { zoom } = this
    const { plan } = this.room
    this.cameras.main.setZoom(zoom)
    // La caméra peut dépasser la pièce de la hauteur des panneaux : personne ne reste caché.
    const above = this.cover.top / zoom + this.overflow
    const below = this.cover.bottom / zoom + this.overflow
    // Vue plus large que la pièce : la marge est partagée entre les deux côtés.
    const side = Math.max(this.overflow, (this.scale.width / zoom - plan.width) / 2)
    this.cameras.main.setBounds(-side, -above, plan.width + 2 * side, plan.height + above + below)
  }

  /** Garde une zone visible à chaque tour, sur tous les écrans. Null : on suit le joueur. */
  protected setFrame(frame: Box | null): void {
    if (frame === this.frame) return
    this.frame = frame
    this.fitCamera()
  }

  private stroll(): void {
    if (this.strolling) return
    this.strolling = true
    this.followPlayer()
  }

  /** La page indique la hauteur d'écran occupée par ses panneaux, en haut et en bas. */
  setCover(top: number, bottom: number): void {
    if (top === this.cover.top && bottom === this.cover.bottom) return
    this.cover = { top, bottom }
    if (this.cinema) return
    this.fitCamera()
    if (this.free) this.followPlayer()
  }

  /** Écart vertical entre un personnage et le centre de la caméra, pour le placer à découvert. */
  protected get aim(): number {
    return 60 - (this.cover.bottom - this.cover.top) / 2 / this.cameras.main.zoom
  }

  update(_time: number, delta: number): void {
    if (this.free) this.moveWithKeys(delta)
    for (const who of WHO) {
      const { sprite, shadow, glow, hidden } = this.actors[who]
      const lit = this.dark && glow.getData('lit') === true
      const shown = sprite.visible && !hidden
      sprite.setDepth(lit ? DEPTH.front : sprite.y)
      shadow.setPosition(sprite.x, sprite.y - 2).setDepth(sprite.y - 1).setVisible(shown)
      glow.setPosition(sprite.x, sprite.y - 58).setDepth(DEPTH.glow + 1).setVisible(shown)
      if (sprite.visible && sprite.anims.isPlaying && sprite.anims.getName().includes('-walk-')) this.playStep(this.actors[who])
    }
    this.placeLabels(delta)
  }

  /** Place les noms au-dessus des têtes. Si deux noms se touchent, le second monte. */
  private placeLabels(delta: number): void {
    const placed: { x: number; y: number; width: number }[] = []
    const order = [this.player, ...WHO.filter((who) => who !== this.player)]
    for (const who of order) {
      const actor = this.actors[who]
      const { sprite, label } = actor
      const visible = sprite.visible && !this.dark && !actor.hidden
      label.setVisible(visible)
      if (!visible) continue
      const base = sprite.y - 134
      let y = base
      const touches = () => placed.some((other) =>
        Math.abs(other.x - sprite.x) < (other.width + label.width) / 2 + 6 && Math.abs(other.y - y) < 24)
      while (touches()) y -= 26
      placed.push({ x: sprite.x, y, width: label.width })
      actor.lift += (base - y - actor.lift) * Math.min(1, delta / 90)
      label.setPosition(sprite.x, base - actor.lift).setDepth(DEPTH.label)
    }
  }

  protected moveWithKeys(delta: number): void {
    const down = (...names: string[]) => names.some((name) => this.keys[name]?.isDown)
    const dx = Number(down('RIGHT', 'D')) - Number(down('LEFT', 'Q', 'A'))
    const dy = Number(down('DOWN', 'S')) - Number(down('UP', 'Z', 'W'))
    const actor = this.actors[this.player]
    if (!dx && !dy) {
      if (actor.sprite.getData('keys')) this.rest(this.player)
      actor.sprite.setData('keys', false)
      return
    }
    this.stopWalk(actor)
    this.stroll()
    actor.sprite.setData('keys', true)
    const distance = (SPEED * Math.min(delta, 50)) / 1000 / Math.hypot(dx, dy)
    const { sprite } = actor
    const { plan } = this.room
    const open = false // on ne franchit jamais la porte en se promenant
    if (plan.isWalkable({ x: sprite.x + dx * distance, y: sprite.y }, open)) sprite.x += dx * distance
    if (plan.isWalkable({ x: sprite.x, y: sprite.y + dy * distance }, open)) sprite.y += dy * distance
    actor.goal = { x: sprite.x, y: sprite.y }
    this.face(this.player, dx, dy)
    this.playStep(actor)
  }

  protected playStep(actor: Actor): void {
    if (this.time.now - actor.stepAt < 290) return
    actor.stepAt = this.time.now
    if (!this.dark) sounds.step(actor === this.actors[this.player])
  }

  protected face(who: CharacterId, dx: number, dy: number): void {
    const actor = this.actors[who]
    if (Math.abs(dx) > Math.abs(dy)) actor.facing = dx > 0 ? 'right' : 'left'
    else actor.facing = dy > 0 ? 'down' : 'up'
    actor.sprite.setFlipX(false).play(`${who}-walk-${actor.facing}`, true)
  }

  /** Joue une posture. Les dessins regardent à droite : `toward` les retourne au besoin. */
  protected pose(who: CharacterId, pose: Pose, toward?: number): void {
    const actor = this.actors[who]
    actor.mood++
    actor.sprite.setFlipX(toward !== undefined && toward < actor.sprite.x).play(`${who}-${pose}`, true)
  }

  /** Posture de repos : immobile, ou la main sur le levier que l'on tient. */
  protected rest(who: CharacterId): void {
    const { holdsAt, sprite } = this.actors[who]
    this.pose(who, 'idle')
    if (holdsAt !== null) sprite.setFlipX(holdsAt < sprite.x).play(`${who}-hold`, true)
  }

  /** Émotion passagère : elle s'efface seule, sauf si une autre posture l'a remplacée. */
  protected emote(who: CharacterId, pose: Pose, toward?: number, ms = 1000): void {
    this.pose(who, pose, toward)
    const { mood } = this.actors[who]
    this.time.delayedCall(ms, () => { if (this.actors[who].mood === mood) this.rest(who) })
  }

  /** Secousse de l'écran, absente si le système demande moins de mouvements. */
  protected shake(ms: number, strength: number): void {
    if (!calm()) this.cameras.main.shake(ms, strength)
  }

  /** Accélère les trajets et les petites scènes jusqu'à la prochaine réplique. */
  hurry(fast = true): void {
    const pace = fast ? HURRY : 1
    this.tweens.timeScale = pace
    this.time.timeScale = pace
    this.anims.globalTimeScale = pace
    setHurried(fast)
  }

  /** Attend que tout le monde ait fini de marcher. */
  async settle(): Promise<void> {
    while (this.trips.size > 0) await Promise.all(this.trips)
  }

  protected wait(ms: number): Promise<void> {
    return new Promise((resolve) => { this.time.delayedCall(ms, resolve) })
  }

  protected tween(config: Phaser.Types.Tweens.TweenBuilderConfig): Promise<void> {
    return new Promise((resolve) => {
      this.tweens.add({ ...config, onComplete: () => resolve(), onStop: () => resolve() })
    })
  }

  /** Annule le trajet en cours et libère celui qui l'attendait. */
  private stopWalk(actor: Actor): void {
    actor.walk++
    this.tweens.killTweensOf(actor.sprite)
    actor.release?.()
    actor.release = null
  }

  /** Fait marcher un personnage jusqu'à un point en contournant les meubles. */
  protected walk(who: CharacterId, to: Point, doorOpen = this.doorOpening > 0.6): Promise<void> {
    const trip = this.travel(who, to, doorOpen).finally(() => this.trips.delete(trip))
    this.trips.add(trip)
    return trip
  }

  private async travel(who: CharacterId, to: Point, doorOpen: boolean): Promise<void> {
    const actor = this.actors[who]
    this.stopWalk(actor)
    const trip = actor.walk
    const path = this.room.plan.findPath(actor.sprite, to, doorOpen)
    actor.goal = path.at(-1) ?? { x: actor.sprite.x, y: actor.sprite.y }
    for (const point of path.slice(path.length > 1 ? 1 : 0)) {
      const dx = point.x - actor.sprite.x
      const dy = point.y - actor.sprite.y
      const distance = Math.hypot(dx, dy)
      if (distance < 1) continue
      this.face(who, dx, dy)
      this.playStep(actor)
      await new Promise<void>((resolve) => {
        actor.release = resolve
        this.tweens.add({
          targets: actor.sprite, x: point.x, y: point.y, duration: (distance / SPEED) * 1000,
          onComplete: () => resolve(),
        })
      })
      if (trip !== actor.walk) return // un nouveau trajet a remplacé celui-ci
    }
    this.rest(who)
  }

  /** Faux pour une personne éliminée ou déjà partie : on ne la cadre ni ne l'anime. */
  protected isHere(who: CharacterId): boolean {
    return this.actors[who].sprite.visible
  }

  /** Vrai si personne d'autre ne se tient, ou ne va se tenir, à cet endroit. */
  protected isFree(spot: Point, who: CharacterId): boolean {
    return WHO.every((other) => {
      const { goal, sprite } = this.actors[other]
      return other === who || !sprite.visible || Math.hypot(goal.x - spot.x, goal.y - spot.y) >= ELBOW_ROOM
    })
  }

  /** Place habituelle d'un personnage, s'il doit céder la sienne. Null : il ne bouge pas. */
  protected homeOf: (who: CharacterId) => Point | null = () => null

  /** Libère un endroit : celui qui l'occupe retourne à sa place habituelle. */
  protected makeRoom(spot: Point, who: CharacterId): void {
    for (const other of WHO) {
      const home = this.homeOf(other)
      const { goal, sprite } = this.actors[other]
      const near = Math.hypot(goal.x - spot.x, goal.y - spot.y) < ELBOW_ROOM
      if (other !== who && sprite.visible && near && home) void this.walk(other, home)
    }
  }

  protected look(at: Point | CharacterId): void {
    if (this.cinema) return
    const point = typeof at === 'string' ? this.actors[at].sprite : at
    const camera = this.cameras.main
    camera.stopFollow()
    if (calm()) camera.centerOn(point.x, point.y - this.aim)
    else camera.pan(point.x, point.y - this.aim, 480, 'Sine.easeInOut', true)
  }

  /** Vue de repos : la zone cadrée, ou le joueur s'il n'y en a pas ou s'il se promène. */
  protected followPlayer(): void {
    if (this.cinema) return
    if (this.frame && !this.strolling) {
      const { left, top, right, bottom } = this.frame
      // Sur grand écran, la place libre va au bas de la zone, là où se tiennent les personnages.
      const lower = this.scale.width > 900 && this.scale.height > 700 ? 125 : 60
      return this.look({ x: (left + right) / 2, y: (top + bottom) / 2 + lower })
    }
    const pace = calm() ? 1 : 0.08
    this.cameras.main.panEffect.reset()
    this.cameras.main.startFollow(this.actors[this.player].sprite, false, pace, pace, 0, this.aim)
  }

  protected showDoor(opening: number): void {
    this.doorOpening = opening
    const hidden = this.room.door.height * opening
    this.door.setCrop(0, hidden, this.room.door.width, this.room.door.height - hidden).setY(this.room.door.top - hidden)
  }

  protected async moveDoor(opening: number, duration = 900): Promise<void> {
    if (Math.abs(this.doorOpening - opening) < 0.01) return
    if (duration > 400) sounds.door(opening > this.doorOpening)
    await new Promise<void>((resolve) => {
      this.tweens.addCounter({
        from: this.doorOpening, to: opening, duration,
        ease: opening > this.doorOpening ? 'Sine.inOut' : 'Quad.in',
        onUpdate: (tween) => this.showDoor(tween.getValue() ?? opening),
        onComplete: () => { this.showDoor(opening); resolve() },
      })
    })
  }

  protected async setDark(dark: boolean): Promise<void> {
    this.dark = dark
    setDarkness(dark)
    if (dark) sounds.dark()
    else sounds.light()
    this.tweens.killTweensOf(this.lamps)
    this.lamps.forEach((light, index) => {
      this.tweens.add({
        targets: light, alpha: dark ? 0 : 0.26, duration: dark ? 260 : 700,
        onComplete: () => {
          if (!dark && !calm()) {
            this.tweens.add({
              targets: light, alpha: 0.21, duration: 300 + index * 61, yoyo: true, repeat: -1,
            })
          }
        },
      })
    })
    if (!dark) this.lightBracelets([])
    await this.tween({ targets: this.overlay, alpha: dark ? DARK_LEVEL : LIGHT_LEVEL, duration: dark ? 420 : 800 })
  }

  /** Dans le noir, seuls les bracelets allumés révèlent quelqu'un. */
  protected lightBracelets(who: CharacterId[]): void {
    for (const id of WHO) {
      const { glow, sprite } = this.actors[id]
      const lit = who.includes(id)
      glow.setData('lit', lit)
      this.tweens.add({ targets: glow, alpha: this.dark ? (lit ? 0.85 : 0) : 0.16, duration: 300 })
      if (lit) sprite.setTint(0x6fb4dc)
      else sprite.clearTint()
    }
  }

  /** Texte qui s'élève au-dessus du nom, jamais dessus. `hold` : durée avant de s'effacer. */
  protected floatText(who: CharacterId, text: string, color: string, hold = 500): void {
    const { sprite, lift } = this.actors[who]
    const label = this.add.text(sprite.x, sprite.y - 186 - lift, text, {
      fontFamily: 'Georgia, serif', fontSize: '40px', fontStyle: 'bold', color, stroke: '#160d08', strokeThickness: 7,
    }).setOrigin(0.5).setDepth(DEPTH.label + 1).setScale(0.4)
    this.tweens.add({ targets: label, scale: 1, duration: 200, ease: 'Back.out' })
    this.tweens.add({
      targets: label, y: label.y - 60, alpha: 0, delay: hold, duration: 800,
      onComplete: () => label.destroy(),
    })
  }

  /** Affiche le gain ou la perte au-dessus du personnage. */
  protected async showPoints(event: GameEvent): Promise<void> {
    const who = personOf(event)
    const delta = Number(event.data.delta)
    if (!who || delta === 0 || !this.isHere(who)) return
    this.floatText(who, delta > 0 ? `+${delta}` : `−${-delta}`, delta > 0 ? '#ffd27a' : '#ff8a73')
    if (delta > 0) sounds.gain()
    else sounds.loss()
    await this.wait(520)
  }

  protected burst(at: Point, tint: number): void {
    const particles = this.add.particles(at.x, at.y, 'light', {
      speed: { min: 50, max: 190 }, lifespan: 700, scale: { start: 0.12, end: 0 },
      tint, blendMode: 'ADD', emitting: false,
    }).setDepth(DEPTH.front)
    particles.explode(22)
    this.time.delayedCall(900, () => particles.destroy())
  }

  /** Autorise ou bloque la marche libre du joueur. */
  setFree(free: boolean): void {
    this.free = free
    this.strolling = false
    if (!this.dark) this.followPlayer()
    if (!free) this.actors[this.player].sprite.setData('keys', false)
  }

  /** Montre au sol où se jouera l'action survolée. */
  highlight(option: GameOption | null): void {
    const spot = option && this.spotOf(option)
    this.marker.setVisible(Boolean(spot))
    if (spot) this.marker.setPosition(spot.x, spot.y)
  }

  /** Conduit le joueur à l'endroit de son action avant de l'envoyer au serveur. */
  async approach(option: GameOption): Promise<void> {
    this.highlight(null)
    const spot = this.spotOf(option)
    if (!spot || this.dark) return
    this.followPlayer()
    this.makeRoom(spot, this.player)
    await this.walk(this.player, spot)
  }

  /** Place libre à côté d'un personnage, d'abord du côté d'où l'on vient. */
  protected besides(who: CharacterId, target: CharacterId): Point {
    const { sprite } = this.actors[target]
    const open = this.doorOpening > 0.6
    const side = this.actors[who].sprite.x < sprite.x ? -1 : 1
    const spots = [0, 40, -40, 72].flatMap((dy) =>
      [side, -side].map((s) => ({ x: sprite.x + s * 76, y: sprite.y + dy })))
    return spots.find((spot) => this.room.plan.isWalkable(spot, open) && this.isFree(spot, who)) ?? spots[0]
  }

  /** Oriente la caméra et la posture de celui qui parle. */
  speak(event: GameEvent): void {
    if (event.actor === 'axiome') sounds.axiome()
    const who = personOf(event)
    if (!who || this.cinema || !this.isHere(who)) return
    if (!this.dark) this.look(who)
    const toward = event.target ? this.actors[event.target].sprite.x : undefined
    this.pose(who, MOOD_POSE[String(event.data.mood)] ?? 'talk', toward)
  }

  /** Remet le personnage au repos après sa réplique. */
  hush(event: GameEvent): void {
    const who = personOf(event)
    if (who && !this.cinema && this.isHere(who)) this.rest(who)
  }

  /** Trois coups contre la vitre. */
  protected async knock(): Promise<void> {
    for (let i = 0; i < 3; i++) {
      sounds.knock()
      this.burst(this.room.knockAt, 0x9fd9e6)
      await this.wait(450)
    }
  }

  /** Le sol devient une vitre et emporte la personne restée dehors. */
  protected async descend(who: CharacterId): Promise<void> {
    const actor = this.actors[who]
    const { sprite } = actor
    actor.holdsAt = null
    void this.moveDoor(0, 500)
    await this.walk(who, this.room.descentAt)
    this.look(who)
    this.pose(who, 'fear')
    await this.knock()

    const floor = { x: sprite.x, y: sprite.y - 10 } // la dalle est centrée sous les pieds
    const pit = this.add.image(floor.x, floor.y, 'pit').setDepth(-3).setVisible(false)
    const glass = this.add.image(floor.x, floor.y, 'glass').setDepth(-2).setAlpha(0)
    await this.tween({ targets: glass, alpha: 1, duration: 600 })
    await this.wait(350)
    sounds.descent()
    this.pose(who, 'fallen')
    pit.setVisible(true)
    actor.hidden = true // le nom, l'ombre et le halo ne descendent pas avec la vitre
    await this.sink(sprite, glass)
    sprite.setVisible(false).setCrop().clearTint()
    glass.setCrop().clearTint().setY(floor.y).setAlpha(0)
    await this.tween({ targets: glass, alpha: 1, duration: 500 }) // le sol se referme
    pit.destroy()
    await this.tween({ targets: glass, alpha: 0, duration: 700 })
    glass.destroy()
  }

  /** Fait descendre la vitre et la personne ensemble, coupées par le bord avant du puits. */
  private sink(sprite: Phaser.GameObjects.Sprite, glass: Phaser.GameObjects.Image): Promise<void> {
    const [top, glassTop] = [sprite.y, glass.y]
    const edge = glassTop + glass.height / 2 - 6 // bord avant : rien ne se voit plus bas
    return new Promise((resolve) => {
      this.tweens.addCounter({
        from: 0, to: 48 * SCALE + 40, duration: 3000, ease: 'Sine.in',
        onUpdate: (tween) => {
          const depth = tween.getValue() ?? 0
          const shade = Math.round(255 * Math.max(0.15, 1 - depth / 170))
          const tint = (shade << 16) | (shade << 8) | shade
          const buried = Math.max(0, top + depth + 2 * SCALE - edge) / SCALE
          sprite.setY(top + depth).setCrop(0, 0, 48, Math.max(0, 48 - buried)).setTint(tint)
          glass.setY(glassTop + depth).setTint(tint)
            .setCrop(0, 0, glass.width, Math.max(0, glass.height - depth - 6))
        },
        onComplete: () => resolve(),
      })
    })
  }
}

/** Crée le jeu dans un élément de la page et attend que la pièce soit prête. */
export function startRoom<T extends RoomScene>(
  parent: HTMLElement, build: (onReady: () => void, onFailure: (file: string) => void) => T,
): { destroy: () => void; ready: Promise<T> } {
  let game!: Phaser.Game
  const ready = new Promise<T>((resolve, reject) => {
    const scene: T = build(() => resolve(scene), (file) => reject(new Error(`Image absente : ${file}`)))
    game = new Phaser.Game({
      type: Phaser.AUTO, parent, pixelArt: true, backgroundColor: '#0a0605', banner: false,
      audio: { noAudio: true }, // le son est géré par sound.ts
      scale: { mode: Phaser.Scale.RESIZE, width: '100%', height: '100%' },
      scene,
    })
  })
  return { destroy: () => game.destroy(true), ready }
}
