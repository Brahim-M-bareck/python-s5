export interface SceneLayout { x: number; y: number; tile: number; w: number; h: number }
export const WORLD_W = 960;
export const WORLD_H = 528;
export const COLS = 20;
export const ROWS = 11;
export const DEFAULT_LAYOUT: SceneLayout = { x: 0, y: 0, tile: 48, w: WORLD_W, h: WORLD_H };
export const tileToPx = (tile: [number, number], l: SceneLayout) =>
  ({ x: l.x + (tile[0] + 0.5) * l.tile, y: l.y + (tile[1] + 0.5) * l.tile });
