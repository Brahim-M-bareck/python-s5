import { useEffect, useRef } from "react";
import { say, useLanguage } from "../shared/language";
import { characterName } from "./labels";
import type { SceneLayout } from "./sceneLayout";

const CHARS = ["victor", "lena", "adrian", "emma"] as const;
const COLS = 20, ROWS = 11;
// Bump when the Phaser config/sizing logic changes: Fast Refresh preserves
// effect deps, so without this an old Game instance (e.g. previous FIT mode)
// would keep running in long-lived tabs and never pick up the new sizing.
const SCENE_VERSION = 3;
type Pos = Record<string, [number, number]>;

/**
 * Full-viewport scene (Scale.RESIZE): the 20x11 tile grid always fills the
 * available screen. The background is cover-cropped (never stretched), the
 * tile size adapts to the viewport, and sprites/names are repositioned on
 * every resize. Character names follow their sprites every frame.
 * Clicking a character (sprite or name) calls onCharacterClick.
 * DOM overlays anchor via onLayout({x: playfield left, y: top, tile: px/tile}).
 */
export default function MapScene({ bg, floor, humanId, positions, eliminated, onHumanTile, onCharacterClick, onLayout }: {
  bg: string; floor: number; humanId: string;
  positions: Pos; eliminated?: Record<string, boolean>;
  onHumanTile?: (tile: [number, number]) => void;
  onCharacterClick?: (id: string) => void;
  onLayout?: (l: SceneLayout) => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const gameRef = useRef<Phaser.Game | null>(null);
  const apiRef = useRef<{ moveAi: (id: string, tile: [number, number]) => void } | null>(null);
  const tileCbRef = useRef(onHumanTile); tileCbRef.current = onHumanTile;
  const clickCbRef = useRef(onCharacterClick); clickCbRef.current = onCharacterClick;
  const layoutCbRef = useRef(onLayout); layoutCbRef.current = onLayout;
  const firstRender = useRef(true);
  const lastServerPos = useRef<Record<string, string>>({});
  const namesRef = useRef<Map<string, Phaser.GameObjects.Text> | null>(null);
  const chosen = useLanguage();

  useEffect(() => {
    if (!ref.current || gameRef.current) return;
    let cancelled = false;

    void (async () => {
      const PhaserLib = (await import("phaser")).default;
      if (cancelled || !ref.current) return;
      const sprites = new Map<string, Phaser.GameObjects.Sprite>();
      const names = new Map<string, Phaser.GameObjects.Text>();
      namesRef.current = names;
      const tiles = new Map<string, [number, number]>();
      let bgImg: Phaser.GameObjects.Image | null = null;
      let ox = 0, oy = 0, tile = 48;
      let keys: unknown = {};
      let lastTile = "";
      let walkTarget: [number, number] | null = null;

      const centerOf = (t: [number, number]): [number, number] =>
        [ox + (t[0] + 0.5) * tile, oy + (t[1] + 0.5) * tile];
      const emitLayout = () => layoutCbRef.current?.({ x: ox, y: oy, tile, w: tile * COLS, h: tile * ROWS });
      const followName = (c: string) => {
        const sp = sprites.get(c), nm = names.get(c);
        if (sp && nm) nm.setPosition(sp.x, sp.y - tile * 1.05).setDepth(sp.y + 2);
      };
      const layoutScene = (w: number, h: number) => {
        tile = Math.min(w / COLS, h / ROWS);
        ox = (w - tile * COLS) / 2;
        oy = (h - tile * ROWS) / 2;
        if (bgImg) {
          const tex = bgImg.texture.getSourceImage() as { width: number; height: number };
          // Pure cover-crop of the border-trimmed artwork (uniform scale, no
          // distortion, complete playable room preserved).
          const cover = Math.max(w / tex.width, h / tex.height);
          bgImg.setDisplaySize(tex.width * cover, tex.height * cover).setPosition(w / 2, h / 2);
        }
        for (const c of CHARS) {
          const t = tiles.get(c); const sp = sprites.get(c);
          if (t && sp) {
            const [x, y] = centerOf(t);
            sp.x = x; sp.y = y; sp.setScale((tile / 48) * 1.8); sp.setDepth(y);
            followName(c);
          }
        }
        emitLayout();
      };

      const animFor = (c: string, dx: number, dy: number) =>
        Math.abs(dy) >= Math.abs(dx) ? `${c}-${dy > 0 ? "down" : "up"}` : `${c}-side`;
      const walkSprite = (scene: Phaser.Scene, sp: Phaser.GameObjects.Sprite, c: string,
        destTile: [number, number]) => {
        tiles.set(c, destTile);
        const [x, y] = centerOf(destTile);
        const dx = x - sp.x, dy = y - sp.y;
        if (Math.hypot(dx, dy) < 4) { followName(c); return; }
        const key = animFor(c, dx, dy);
        sp.setFlipX(key.endsWith("side") && dx < 0);
        sp.play(key, true);
        scene.tweens.killTweensOf(sp);
        scene.tweens.add({
          targets: sp, x, y, duration: Math.max(350, Math.hypot(dx, dy) * 3.2),
          onUpdate: () => { sp.setDepth(sp.y); followName(c); },
          onComplete: () => { sp.stop(); sp.setFrame(key.endsWith("up") ? 12 : key.endsWith("side") ? 6 : 0); followName(c); },
        });
      };

      apiRef.current = {
        moveAi: (id, destTile) => {
          const g = gameRef.current; const sp = sprites.get(id);
          if (!g || !sp) return;
          walkSprite(g.scene.scenes[0], sp, id, destTile);
        },
      };

      class FloorScene extends PhaserLib.Scene {
        preload() {
          this.load.image("bg", bg);
          for (const c of CHARS) this.load.spritesheet(`${c}-walk`, `/design/sprites/${c}-walk.png`,
            { frameWidth: 48, frameHeight: 48 });
        }
        create() {
          const w0 = this.scale.width, h0 = this.scale.height;
          tile = Math.min(w0 / COLS, h0 / ROWS);
          ox = (w0 - tile * COLS) / 2; oy = (h0 - tile * ROWS) / 2;
          bgImg = this.add.image(w0 / 2, h0 / 2, "bg").setDepth(0);
          for (const c of CHARS) {
            this.anims.create({ key: `${c}-down`, frames: this.anims.generateFrameNumbers(`${c}-walk`, { start: 0, end: 5 }), frameRate: 8, repeat: -1 });
            this.anims.create({ key: `${c}-side`, frames: this.anims.generateFrameNumbers(`${c}-walk`, { start: 6, end: 11 }), frameRate: 8, repeat: -1 });
            this.anims.create({ key: `${c}-up`, frames: this.anims.generateFrameNumbers(`${c}-walk`, { start: 12, end: 17 }), frameRate: 8, repeat: -1 });
            const start = positions[c] ?? [10, 5];
            tiles.set(c, start);
            const [sx, sy] = centerOf(start);
            const sp = this.add.sprite(sx, sy, `${c}-walk`, 0).setScale((tile / 48) * 1.8).setDepth(sy);
            const dead = eliminated?.[c];
            if (dead) sp.setAlpha(0.3);
            sprites.set(c, sp);
            const nm = this.add.text(sx, sy - tile * 1.05, characterName(c), {
              fontFamily: '"Noto Sans Arabic", "DejaVu Sans", sans-serif',
              fontSize: "14px", fontStyle: "bold",
              color: c === humanId ? "#ffe9a8" : "#f5ecd7",
              stroke: "#1a0f04", strokeThickness: 3,
              backgroundColor: "rgba(20, 11, 4, 0.72)",
              padding: { x: 6, y: 2 },
            }).setOrigin(0.5, 0.5).setDepth(sy + 2);
            if (dead) nm.setAlpha(0.35);
            names.set(c, nm);
            const tap = () => { if (c !== humanId && !eliminated?.[c]) clickCbRef.current?.(c); };
            if (!dead) { sp.setInteractive({ useHandCursor: true }); sp.on("pointerdown", tap);
              nm.setInteractive({ useHandCursor: true }); nm.on("pointerdown", tap); }
          }
          layoutScene(this.scale.width, this.scale.height);
          this.scale.on("resize", () => layoutScene(this.scale.width, this.scale.height));
          this.time.delayedCall(120, () => layoutScene(this.scale.width, this.scale.height));
          this.time.delayedCall(600, () => layoutScene(this.scale.width, this.scale.height));
          const pressed = new Set<string>();
          (this as unknown as { __pressed: Set<string> }).__pressed = pressed;
          const onDown = (e: KeyboardEvent) => { pressed.add(e.code || e.key); walkTarget = null; };
          const onUp = (e: KeyboardEvent) => pressed.delete(e.code || e.key);
          const onTouchMove = (e: PointerEvent) => {
            if (e.target !== this.game.canvas) return;
            const rect = this.game.canvas.getBoundingClientRect();
            const px = e.clientX - rect.left;
            const py = e.clientY - rect.top;
            // Ignore clicks very close to any other interactive character sprite/name.
            for (const c of CHARS) {
              if (c === humanId || eliminated?.[c]) continue;
              const other = sprites.get(c);
              if (other && Math.hypot(px - other.x, py - other.y) < tile * 0.95) return;
            }
            const tx = Math.max(0, Math.min(COLS - 1, Math.floor((px - ox) / tile)));
            const ty = Math.max(0, Math.min(ROWS - 1, Math.floor((py - oy) / tile)));
            walkTarget = [tx, ty];
          };
          window.addEventListener("keydown", onDown);
          window.addEventListener("keyup", onUp);
          this.game.canvas.addEventListener("pointerdown", onTouchMove);
          this.events.once("shutdown", () => {
            window.removeEventListener("keydown", onDown);
            window.removeEventListener("keyup", onUp);
            this.game.canvas?.removeEventListener("pointerdown", onTouchMove);
          });
          keys = { __pressed: pressed } as unknown as Record<string, Phaser.Input.Keyboard.Key>;
          const ht = tiles.get(humanId) ?? [10, 5];
          lastTile = `${ht[0]},${ht[1]}`;
        }
        update(_time: number, delta: number) {
          // DOM truth wins: if the wrapper changed size (OS maximize/fullscreen
          // can miss ScaleManager events), force Phaser to the wrapper size.
          const el = ref.current;
          if (el && gameRef.current && (el.clientWidth !== this.scale.width || el.clientHeight !== this.scale.height)
              && el.clientWidth > 0 && el.clientHeight > 0) {
            try {
              gameRef.current.scale.resize(el.clientWidth, el.clientHeight);
            } catch {
              (gameRef.current.scale as unknown as { setGameSize?: (w: number, h: number) => void })
                .setGameSize?.(el.clientWidth, el.clientHeight);
            }
          }
          const w = this.scale.width, h = this.scale.height;
          const last = (this as unknown as { __size?: string }).__size;
          const sizeKey = `${w}x${h}`;
          if (last !== sizeKey) {
            (this as unknown as { __size?: string }).__size = sizeKey;
            layoutScene(w, h);
          }
          const sp = sprites.get(humanId);
          if (!sp || !keys) return;
          const pressed = (keys as unknown as { __pressed: Set<string> }).__pressed;
          const has = (...codes: string[]) => codes.some((c) => pressed.has(c));
          const left = has("ArrowLeft", "KeyA", "KeyQ");
          const right = has("ArrowRight", "KeyD");
          const up = has("ArrowUp", "KeyW", "KeyZ");
          const down = has("ArrowDown", "KeyS");
          const vxKey = (right ? 1 : 0) - (left ? 1 : 0);
          const vyKey = (down ? 1 : 0) - (up ? 1 : 0);
          let vx = vxKey;
          let vy = vyKey;
          if (vx === 0 && vy === 0 && walkTarget) {
            const [gx, gy] = centerOf(walkTarget);
            const dx = gx - sp.x;
            const dy = gy - sp.y;
            if (Math.hypot(dx, dy) < Math.max(6, tile * 0.14)) {
              walkTarget = null;
            } else {
              const len = Math.hypot(dx, dy);
              vx = dx / len;
              vy = dy / len;
            }
          }
          if (vx === 0 && vy === 0) {
            if (sp.anims.isPlaying) sp.stop();
            followName(humanId);
            return;
          }
          const speed = tile * 3.4 * (delta / 1000);
          sp.x = Math.max(ox + tile / 2, Math.min(ox + tile * COLS - tile / 2, sp.x + vx * speed));
          sp.y = Math.max(oy + tile / 2, Math.min(oy + tile * ROWS - tile / 2, sp.y + vy * speed));
          sp.setDepth(sp.y);
          followName(humanId);
          const key = animFor(humanId, vx, vy);
          sp.setFlipX(key.endsWith("side") && vx < 0);
          if (!sp.anims.isPlaying || sp.anims.currentAnim?.key !== key) sp.play(key, true);
          const tx = Math.floor((sp.x - ox) / tile), ty = Math.floor((sp.y - oy) / tile);
          tiles.set(humanId, [tx, ty]);
          const tileKey = `${tx},${ty}`;
          if (tileKey !== lastTile) {
            lastTile = tileKey;
            tileCbRef.current?.([tx, ty]);
          }
        }
      }
      const game = new PhaserLib.Game({
        type: PhaserLib.CANVAS, parent: ref.current,
        backgroundColor: "#140b04",
        scale: { mode: PhaserLib.Scale.RESIZE, parent: ref.current },
        scene: [new FloorScene()],
      });
      gameRef.current = game;
      (window as unknown as { __axiomeGame?: unknown }).__axiomeGame = game;
    })();
    const forceResize = () => {
      const el = ref.current; const g = gameRef.current;
      if (el && g && el.clientWidth > 0 && el.clientHeight > 0) {
        g.scale.resize(el.clientWidth, el.clientHeight);
      }
    };
    const ro = typeof ResizeObserver !== "undefined" && ref.current
      ? new ResizeObserver(forceResize) : null;
    if (ref.current) ro?.observe(ref.current);
    window.addEventListener("resize", forceResize);
    window.visualViewport?.addEventListener("resize", forceResize);
    document.addEventListener("fullscreenchange", forceResize);
    return () => {
      cancelled = true;
      ro?.disconnect();
      window.removeEventListener("resize", forceResize);
      window.visualViewport?.removeEventListener("resize", forceResize);
      document.removeEventListener("fullscreenchange", forceResize);
      gameRef.current?.destroy(true); gameRef.current = null;
    };
  }, [bg, floor, humanId, SCENE_VERSION]); // eslint-disable-line react-hooks/exhaustive-deps

  // Names over the characters follow the chosen language without rebuilding the scene.
  useEffect(() => {
    namesRef.current?.forEach((nm, c) => nm.setText(characterName(c)));
  }, [chosen]);

  useEffect(() => {
    if (firstRender.current) { firstRender.current = false; return; }
    for (const c of CHARS) {
      const p = positions[c];
      if (!p) continue;
      const key = `${p[0]},${p[1]}`;
      const changed = lastServerPos.current[c] !== key;
      lastServerPos.current[c] = key;
      if (!changed && c === humanId) continue;
      apiRef.current?.moveAi(c, p);
    }
  }, [positions, humanId]);

  return <div ref={ref} className="phaser-wrap scene" data-testid="map-scene" aria-label={say("Plan de l’étage {floor}", { floor })} />;
}
