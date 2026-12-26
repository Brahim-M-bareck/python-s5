/**
 * Images plein écran de l'étage 2 : la photographie, puis le souvenir de la porte de verre.
 *
 * Elles sont placées par rapport à l'écran, jamais par rapport à la pièce. Ni la caméra, ni un
 * dialogue, ni un changement de taille de la fenêtre ne peuvent donc les couper.
 */

import * as Phaser from 'phaser'
import { DEPTH } from '../shared/room-scene'

const LAYER = DEPTH.label + 100 // devant tout, y compris les noms
const LARGEST = 1.35 // agrandissement maximal d'une image, pour garder des pixels fins

type Picture = Phaser.GameObjects.Image | Phaser.GameObjects.Sprite

export class Cinema {
  private readonly curtain: Phaser.GameObjects.Rectangle
  private picture: Picture | null = null
  /** Écart vertical, en pixels d'écran, animé à l'arrivée de l'image. */
  readonly offset = { y: 0 }

  constructor(private readonly scene: Phaser.Scene) {
    this.curtain = scene.add.rectangle(0, 0, 10, 10, 0x050304).setScrollFactor(0).setDepth(LAYER).setAlpha(0)
    scene.events.on(Phaser.Scenes.Events.PRE_RENDER, this.layout, this)
    this.layout()
  }

  /** Rideau sombre entre la pièce et l'image. */
  get veil(): Phaser.GameObjects.Rectangle {
    return this.curtain
  }

  /** Remplace l'image affichée. */
  show<T extends Picture>(picture: T): T {
    this.picture?.destroy()
    this.picture = picture.setScrollFactor(0).setDepth(LAYER + 1).setAlpha(0)
    this.layout()
    return picture
  }

  /** Point de l'image, donné en proportions, converti pour y poser un effet. */
  pointOn(x: number, y: number): { x: number; y: number; scale: number } {
    const { picture } = this
    if (!picture) return { x: 0, y: 0, scale: 1 }
    return {
      x: picture.x + (x - 0.5) * picture.displayWidth,
      y: picture.y + (y - 0.5) * picture.displayHeight,
      scale: picture.scaleX,
    }
  }

  close(): void {
    this.scene.events.off(Phaser.Scenes.Events.PRE_RENDER, this.layout, this)
    this.picture?.destroy()
    this.curtain.destroy()
  }

  /** Recalcule la place à chaque image : l'écran moins la bande réservée au dialogue. */
  private layout(): void {
    const { width, height } = this.scene.scale
    const { zoom } = this.scene.cameras.main
    const reserved = height < 520 ? 124 : 196
    // La caméra agrandit autour du centre de l'écran : on fait le calcul inverse.
    const place = (item: Picture | Phaser.GameObjects.Rectangle, x: number, y: number) =>
      item.setPosition((x - width / 2) / zoom + width / 2, (y - height / 2) / zoom + height / 2)

    place(this.curtain, width / 2, height / 2)
    this.curtain.setSize(width / zoom + 80, height / zoom + 80).setOrigin(0.5)
    if (!this.picture) return
    const top = height < 520 ? 6 : width > 900 ? 58 : 44 // sous les boutons du haut
    const room = height - reserved - top
    const fit = Math.min((width * 0.95) / this.picture.width, (room * 0.98) / this.picture.height, LARGEST)
    this.picture.setScale(fit / zoom)
    place(this.picture, width / 2, top + room / 2 + this.offset.y)
  }
}
