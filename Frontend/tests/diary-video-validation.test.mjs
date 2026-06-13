import assert from 'node:assert/strict'
import { mkdir, rm } from 'node:fs/promises'
import { fileURLToPath, pathToFileURL } from 'node:url'
import test, { after } from 'node:test'

import { build } from 'esbuild'

const outdir = new URL('./.tmp-diary-video/', import.meta.url)
const outfile = new URL('./.tmp-diary-video/diary-video.mjs', import.meta.url)

after(async () => {
  await rm(outdir, { recursive: true, force: true })
})

async function loadModule() {
  await rm(outdir, { recursive: true, force: true })
  await mkdir(outdir, { recursive: true })
  await build({
    entryPoints: [fileURLToPath(new URL('../src/utils/diary-video.js', import.meta.url))],
    outfile: fileURLToPath(outfile),
    bundle: true,
    format: 'esm',
    platform: 'browser',
  })
  return import(`${pathToFileURL(fileURLToPath(outfile)).href}?v=${Date.now()}`)
}

test('validateDiaryOutroVideoSelection rejects invalid mp4 selections', async () => {
  const { validateDiaryOutroVideoSelection } = await loadModule()

  assert.equal(
    validateDiaryOutroVideoSelection({
      path: '',
      sizeBytes: 10,
      durationSeconds: 10,
      mimeType: 'video/mp4',
    }).valid,
    false,
  )

  assert.match(
    validateDiaryOutroVideoSelection({
      path: '/tmp/outro.mov',
      sizeBytes: 10,
      durationSeconds: 10,
      mimeType: 'video/quicktime',
    }).message,
    /mp4/i,
  )

  assert.match(
    validateDiaryOutroVideoSelection({
      path: '/tmp/outro.mp4',
      sizeBytes: 101 * 1024 * 1024,
      durationSeconds: 10,
      mimeType: 'video/mp4',
    }).message,
    /100MB/i,
  )

  assert.match(
    validateDiaryOutroVideoSelection({
      path: '/tmp/outro.mp4',
      sizeBytes: 10,
      durationSeconds: 16,
      mimeType: 'video/mp4',
    }).message,
    /15/,
  )
})

test('validateDiaryOutroVideoSelection accepts valid mp4 selections and upload helper skips server URLs', async () => {
  const { validateDiaryOutroVideoSelection, shouldUploadDiaryVideo } = await loadModule()

  const result = validateDiaryOutroVideoSelection({
    path: '/tmp/outro.mp4',
    sizeBytes: 20 * 1024 * 1024,
    durationSeconds: 12,
    mimeType: 'video/mp4',
  })

  assert.equal(result.valid, true)
  assert.equal(result.message, '')
  assert.equal(shouldUploadDiaryVideo('/tmp/outro.mp4'), true)
  assert.equal(shouldUploadDiaryVideo('/comment-video/demo.mp4'), false)
  assert.equal(shouldUploadDiaryVideo('https://example.com/demo.mp4'), false)
})

test('buildDiaryVideoPreviewState reports whether the editor already has a single outro video', async () => {
  const { buildDiaryVideoPreviewState } = await loadModule()

  assert.deepEqual(buildDiaryVideoPreviewState(''), {
    hasVideo: false,
    canPickVideo: true,
  })

  assert.deepEqual(buildDiaryVideoPreviewState('/tmp/outro.mp4'), {
    hasVideo: true,
    canPickVideo: false,
  })
})
