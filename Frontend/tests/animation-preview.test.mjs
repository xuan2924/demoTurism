import assert from 'node:assert/strict'
import { mkdir, rm } from 'node:fs/promises'
import { fileURLToPath, pathToFileURL } from 'node:url'
import test, { after } from 'node:test'

import { build } from 'esbuild'

const outdir = new URL('./.tmp-animation-preview/', import.meta.url)
const outfile = new URL('./.tmp-animation-preview/animation-preview.mjs', import.meta.url)

after(async () => {
  await rm(outdir, { recursive: true, force: true })
})

async function loadModule() {
  await rm(outdir, { recursive: true, force: true })
  await mkdir(outdir, { recursive: true })
  await build({
    entryPoints: [fileURLToPath(new URL('../src/utils/animation-preview.ts', import.meta.url))],
    outfile: fileURLToPath(outfile),
    bundle: true,
    format: 'esm',
    platform: 'browser',
  })
  return import(`${pathToFileURL(fileURLToPath(outfile)).href}?v=${Date.now()}`)
}

test('buildAnimationScenes turns ordered photos into an AIGC storyboard', async () => {
  const { buildAnimationScenes } = await loadModule()

  const scenes = buildAnimationScenes([
    { id: 'cover', src: '/tmp/bupt-gate-night.jpg', source: 'cover' },
    { id: 'review-1', src: '/tmp/palace-garden.jpg', source: 'review', spotName: '颐和园' },
  ])

  assert.equal(scenes.length, 2)
  assert.equal(scenes[0].index, 1)
  assert.equal(scenes[0].sourcePhoto.src, '/tmp/bupt-gate-night.jpg')
  assert.match(scenes[0].title, /第 1 幕/)
  assert.ok(scenes[0].tags.includes('校园光影'))
  assert.ok(scenes[0].tags.includes('夜游氛围'))
  assert.match(scenes[0].stylePrompt, /anime travel postcard/)
  assert.equal(typeof scenes[0].motion.scaleFrom, 'number')
  assert.ok(scenes[0].durationMs >= 3200)
  assert.equal(scenes[1].caption.includes('颐和园'), true)
})

test('buildAnimationScenes keeps the first six photos and generates varied styles', async () => {
  const { buildAnimationScenes, MAX_ANIMATION_PHOTOS } = await loadModule()
  const photos = Array.from({ length: 8 }, (_, index) => ({
    id: `photo-${index + 1}`,
    src: `/tmp/scenic-${index + 1}.jpg`,
    source: 'review',
  }))

  const scenes = buildAnimationScenes(photos)

  assert.equal(MAX_ANIMATION_PHOTOS, 6)
  assert.equal(scenes.length, 6)
  assert.equal(scenes.at(-1).sourcePhoto.id, 'photo-6')
  assert.equal(new Set(scenes.map((scene) => scene.motion.name)).size > 1, true)
  assert.equal(new Set(scenes.map((scene) => scene.filterClass)).size > 1, true)
})

test('buildAnimationScenes rejects empty input without mutating caller data', async () => {
  const { buildAnimationScenes } = await loadModule()
  const photos = []

  assert.deepEqual(buildAnimationScenes(photos), [])
  assert.deepEqual(photos, [])
})
