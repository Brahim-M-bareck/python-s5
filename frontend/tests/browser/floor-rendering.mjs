/** Rendering regression against the built app and its real assets.
 * Start the backend after `npm run build`, then:
 * PLAYWRIGHT_MODULE=/path/to/installed/playwright/index.js node --test tests/browser/floor-rendering.mjs
 * BASE_URL defaults to http://127.0.0.1:8000; ARTIFACT_DIR controls screenshots.
 * No package/config changes: use an already installed Playwright + Chromium.
 * GET snapshots are captured from legal API turns, then replayed to isolate rendering
 * (including reload) from random campaign outcomes. This is not a gameplay test.
 */
import assert from 'node:assert/strict'
import { mkdir, writeFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { join } from 'node:path'
import { test } from 'node:test'

const require = createRequire(import.meta.url)
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright')
const base = process.env.BASE_URL || 'http://127.0.0.1:8000'
const artifacts = process.env.ARTIFACT_DIR || '/tmp/opencode/floor-rendering'

async function snapshots() {
  async function request(path, token, body) {
    const response = await fetch(`${base}/api/v1${path}`, {
      method: body ? 'POST' : 'GET',
      headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      ...(body ? { body: JSON.stringify(body) } : {}),
    })
    assert.ok(response.ok, `API request failed: ${path} (${response.status})`)
    return response.json()
  }
  // Some legal paths eliminate the human before floor 3. Retry a fresh campaign.
  for (let attempt = 0; attempt < 12; attempt++) {
    const created = await request('/games', null, { character_id: 'emma' })
    const { game_id: id, session_token: token } = created
    let state = created.state
    const views = new Map([[1, state]])
    for (let turn = 0; turn < 60 && state.floor < 3; turn++) {
      const action = state.can_continue ? 'next_floor' : state.options?.[0]?.id
      if (!action) break
      ;({ state } = await request(`/games/${id}/turns`, token, {
        action, expected_state_version: state.version,
      }))
      if (!views.has(state.floor)) views.set(state.floor, state)
    }
    if (state.floor !== 3) continue
    for (let turn = 0; turn < 5 && state.floor === 3; turn++) {
      ;({ state } = await request(`/games/${id}/plan`, token, {
        plan: { kind: 'floor3_turn', choice: 'cooperate', pledges: [] },
        expected_state_version: state.version,
      }))
    }
    if (state.floor !== 4) continue
    views.set(4, state)
    return { views, session: { gameId: id, token } }
  }
  throw new Error('Could not obtain public snapshots for all four floors')
}

test('maps and characters remain visible on floors 1–4, including reload', { timeout: 180_000 }, async () => {
  await mkdir(artifacts, { recursive: true })
  const { views, session } = await snapshots()
  const browser = await chromium.launch()
  try {
    for (const [floor, state] of views) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
      const page = await context.newPage()
      const errors = []
      page.on('pageerror', error => errors.push(error.message))
      page.on('console', message => { if (message.type() === 'error') errors.push(message.text()) })
      await page.addInitScript(session => sessionStorage.setItem('axiome.session', JSON.stringify(session)), session)
      await page.route(`**/api/v1/games/${session.gameId}`, route => route.fulfill({ json: { state } }))
      for (const phase of ['initial', 'reload']) {
        const prefix = join(artifacts, `floor-${floor}-${phase}`)
        try {
          if (phase === 'initial') await page.goto(base)
          else await page.reload()
          const canvas = page.locator('canvas')
          await canvas.waitFor({ state: 'attached' })
          // A loaded texture / active scene alone does not prove it is visible.
          await page.waitForFunction(() => {
            const canvas = document.querySelector('canvas')
            const box = canvas?.getBoundingClientRect()
            return box && box.width >= 600 && box.height >= 400 && box.top >= 0 && box.bottom <= innerHeight
          }, null, { timeout: 10_000 })
          if (floor >= 3) {
            await page.waitForFunction(() => {
              const scene = window.__axiomeGame?.scene.scenes[0]
              const children = scene?.children.list ?? []
              return scene?.sys.isActive() && ['victor', 'lena', 'adrian', 'emma'].every(id =>
                children.some(child => child.type === 'Sprite' && child.texture.key === `${id}-walk`
                  && child.visible && child.displayWidth > 20 && child.displayHeight > 20))
                && children.some(child => child.type === 'Image' && child.texture.key === 'bg' && child.displayHeight > 400)
            })
          }
          // Decode a real screenshot: reject a blank canvas even if its box is nonzero.
          // Poll because the initial Phaser frame can precede asset loading.
          let colors = 0
          for (let frame = 0; frame < 30 && colors < 128; frame++) {
            const png = await canvas.screenshot()
            colors = await page.evaluate(async png => {
              const image = new Image()
              image.src = `data:image/png;base64,${png}`
              await image.decode()
              const probe = document.createElement('canvas')
              probe.width = 100; probe.height = 100
              const ctx = probe.getContext('2d')
              ctx.drawImage(image, 0, 0, 100, 100)
              const pixels = ctx.getImageData(0, 0, 100, 100).data
              const colors = new Set()
              for (let i = 0; i < pixels.length; i += 4) colors.add(`${pixels[i]},${pixels[i + 1]},${pixels[i + 2]}`)
              return colors.size
            }, png.toString('base64'))
          }
          assert.ok(colors >= 128, `floor ${floor}: canvas is blank (${colors} colors)`)
          assert.deepEqual(errors, [], `floor ${floor}: browser errors`)
        } finally {
          await page.screenshot({ path: `${prefix}.png` })
          await writeFile(`${prefix}.json`, JSON.stringify({ errors, canvas: await page.locator('canvas').boundingBox() }, null, 2))
        }
      }
      await context.close()
    }
  } finally {
    await browser.close()
  }
})
