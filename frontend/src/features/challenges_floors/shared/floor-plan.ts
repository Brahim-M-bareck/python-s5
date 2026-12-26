/**
 * Plan d'une pièce : zones praticables, meubles et recherche de chemin.
 * Aucune dépendance à Phaser, donc testable seul. Chaque étage fournit ses rectangles.
 */

export const TILE = 32
const MARGIN = 10 // demi-largeur des pieds d'un personnage

export interface Point { x: number; y: number }
export interface Box { left: number; top: number; right: number; bottom: number }

export const box = (left: number, top: number, right: number, bottom: number): Box =>
  ({ left, top, right, bottom })

const center = (cell: number) => cell * TILE + TILE / 2

export class FloorPlan {
  /**
   * @param floors    zones où l'on peut poser les pieds
   * @param furniture meubles que l'on contourne
   * @param doorway   passage praticable seulement quand la porte est ouverte
   */
  constructor(
    readonly width: number,
    readonly height: number,
    private readonly floors: Box[],
    private readonly furniture: Box[],
    private readonly doorway: Box,
  ) {}

  /** Vrai si un personnage peut se tenir à cet endroit. */
  isWalkable({ x, y }: Point, doorOpen: boolean): boolean {
    const floors = doorOpen ? [...this.floors, this.doorway] : this.floors
    const onFloor = floors.some((f) => x >= f.left && x < f.right && y >= f.top && y < f.bottom)
    return onFloor && !this.furniture.some(
      (f) => x > f.left - MARGIN && x < f.right + MARGIN && y > f.top && y < f.bottom,
    )
  }

  /** Case praticable la plus proche, en élargissant la recherche en carré. */
  private nearestCell(point: Point, doorOpen: boolean): Point {
    const cx = Math.floor(point.x / TILE)
    const cy = Math.floor(point.y / TILE)
    for (let radius = 0; radius < 14; radius++) {
      let best: Point | null = null
      let bestDistance = Infinity
      for (let y = cy - radius; y <= cy + radius; y++) {
        for (let x = cx - radius; x <= cx + radius; x++) {
          if (!this.isWalkable({ x: center(x), y: center(y) }, doorOpen)) continue
          const distance = Math.hypot(center(x) - point.x, center(y) - point.y)
          if (distance < bestDistance) {
            best = { x, y }
            bestDistance = distance
          }
        }
      }
      if (best) return best
    }
    return { x: cx, y: cy }
  }

  /**
   * Chemin le plus court entre deux points, case par case (A* en quatre directions).
   * Retourne les centres des cases à traverser ; vide si le but est inaccessible.
   */
  findPath(from: Point, to: Point, doorOpen: boolean): Point[] {
    const columns = Math.ceil(this.width / TILE)
    const start = this.nearestCell(from, doorOpen)
    const goal = this.nearestCell(to, doorOpen)
    const id = (p: Point) => p.y * columns + p.x
    const estimate = (p: Point) => Math.abs(p.x - goal.x) + Math.abs(p.y - goal.y)
    const open = new Map<number, Point>([[id(start), start]])
    const cameFrom = new Map<number, Point>()
    const cost = new Map<number, number>([[id(start), 0]])

    while (open.size > 0) {
      let current: Point | null = null
      let best = Infinity
      for (const cell of open.values()) {
        const score = (cost.get(id(cell)) ?? 0) + estimate(cell)
        if (score < best) {
          best = score
          current = cell
        }
      }
      if (!current) break
      if (id(current) === id(goal)) {
        const path = [current]
        let previous = cameFrom.get(id(current))
        while (previous) {
          path.unshift(previous)
          previous = cameFrom.get(id(previous))
        }
        return path.map((cell) => ({ x: center(cell.x), y: center(cell.y) }))
      }
      open.delete(id(current))
      for (const [dx, dy] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
        const next = { x: current.x + dx, y: current.y + dy }
        if (!this.isWalkable({ x: center(next.x), y: center(next.y) }, doorOpen)) continue
        const newCost = (cost.get(id(current)) ?? 0) + 1
        if (newCost < (cost.get(id(next)) ?? Infinity)) {
          cost.set(id(next), newCost)
          cameFrom.set(id(next), current)
          open.set(id(next), next)
        }
      }
    }
    return []
  }
}
