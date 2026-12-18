#!/usr/bin/env node
// Replace the people in a video with your characters through the eroq API (eroq Replace Pro).
// Node 18.17+, built-in fetch, no dependencies; ffmpeg/ffprobe on the PATH to cut and convert the clip.
//
//   export EROQ_API_KEY=eroq_sk_...
//   node replace.mjs dance.mp4 --character char:9c1e...
//   node replace.mjs dance.mp4 --character char:9c1e... --character char:5b1d... \
//     --target "the dancer on the left" --target "the dancer on the right"
//   node replace.mjs https://www.tiktok.com/@creator/video/7419999999999999999 --character char:9c1e... --start 3 --seconds 8
//   node replace.mjs dance.mp4 --face me.jpg --heads-only --resolution 1080p
//
// Steps: a link is brought in with POST /v1/uploads/link (free); the clip is cut to one shot of 2-10 s at
// 24 fps (Replace Pro's input) and uploaded with POST /v1/uploads; each --face photo becomes a character
// (POST /v1/characters, free); with several people and no --target, the first frame is read for free
// (POST /v1/videos/edits/people); the price is read from GET /v1/models and asked for; POST /v1/videos/edits
// charges and answers 202; GET /v1/videos/generations/{id} is polled (free). A failed render refunds itself.
//
// Use your own face, a fictional character, or someone who has agreed: eroq's policy is fiction only;
// nothing involving minors, no real identifiable people without consent, nothing illegal
// (https://eroq.ai/legal/aup). Only bring clips you have the right to use.
// Docs: https://eroq.ai/docs/video-edits · https://eroq.ai/docs/uploads · https://eroq.ai/docs/video-status

import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, extname, join } from 'node:path'
import { createInterface } from 'node:readline/promises'
import { parseArgs } from 'node:util'

const API = `${(process.env.EROQ_API_URL ?? 'https://eroq.ai').replace(/\/+$/, '')}/v1`
const MODEL = 'eroq-replace-pro'
const MIN_SECONDS = 2
const MAX_SECONDS = 10
const GRACE = 0.15 // billed: whole seconds after a 0.15 s grace, 2 at least
const IMAGE_TYPES = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' }

const { values: opts, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    character: { type: 'string', multiple: true, default: [] },
    face: { type: 'string', multiple: true, default: [] },
    target: { type: 'string', multiple: true, default: [] },
    'heads-only': { type: 'boolean', default: false },
    resolution: { type: 'string', default: '768p' },
    start: { type: 'string', default: '0' },
    seconds: { type: 'string', default: '0' },
    note: { type: 'string', default: '' },
    'no-prepare': { type: 'boolean', default: false },
    yes: { type: 'boolean', default: false },
    out: { type: 'string', default: 'replaced' },
  },
})

function die(message) {
  console.error(message)
  process.exit(1)
}

const KEY = process.env.EROQ_API_KEY
if (!KEY) die('Set EROQ_API_KEY first (see https://eroq.ai/docs/authentication).')
const clipArg = positionals[0]
if (!clipArg) die('usage: node replace.mjs <clip.mp4 | link> --character char:<id> [--face photo.jpg] [--target "..."]')
if (!opts.character.length && !opts.face.length) die('name who goes in: --character char:<id> or --face photo.jpg (one per person, up to 4)')
if (!['768p', '1080p'].includes(opts.resolution)) die('--resolution is 768p or 1080p')

/** One API call: waits out a 429 (Retry-After), stops on an error answer, returns the JSON. */
async function call(method, path, { json, body, headers = {}, query } = {}) {
  const url = new URL(API + path)
  for (const [k, v] of Object.entries(query ?? {})) url.searchParams.set(k, v)
  for (;;) {
    const res = await fetch(url, {
      method,
      headers: { Authorization: `Bearer ${KEY}`, ...(json ? { 'Content-Type': 'application/json' } : {}), ...headers },
      body: json ? JSON.stringify(json) : body,
    })
    if (res.status === 429) {
      const wait = Number(res.headers.get('retry-after') ?? 10)
      console.error(`rate limited, retrying in ${wait}s`)
      await new Promise(resolve => setTimeout(resolve, wait * 1000))
      continue
    }
    const text = await res.text()
    let data = {}
    try { data = JSON.parse(text) } catch {}
    if (!res.ok) die(`HTTP ${res.status} ${data.error?.code ?? ''}: ${data.error?.message ?? data.message ?? text.slice(0, 300)}`)
    return data
  }
}

function run(tool, args) {
  const out = spawnSync(tool, args, { encoding: 'utf8' })
  if (out.error?.code === 'ENOENT') die(`${tool} is not on the PATH: install ffmpeg, or pass --no-prepare with a clip that is already ${MIN_SECONDS}-${MAX_SECONDS} s at 24 fps`)
  if (out.status !== 0) die(`${tool} failed: ${out.stderr}`)
  return out.stdout
}

const has = tool => !spawnSync(tool, ['-version']).error
const probeSeconds = file => Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', file]).trim())

/** Cut one shot and convert it to 24 fps H.264 + AAC, the input Replace Pro takes. */
function prepare(file, start, seconds, workdir) {
  const length = probeSeconds(file) - start
  const take = Math.min(seconds || MAX_SECONDS, MAX_SECONDS, length)
  if (take < MIN_SECONDS) die(`only ${length.toFixed(1)} s of clip after --start: Replace Pro takes ${MIN_SECONDS}-${MAX_SECONDS} s`)
  const out = join(workdir, 'source-24fps.mp4')
  run('ffmpeg', ['-v', 'error', '-y', '-ss', String(start), '-i', file, '-t', String(take), '-vf', 'fps=24',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
  return out
}

async function importLink(url) {
  let body = await call('POST', '/uploads/link', { json: { url } })
  while (body.status !== 'succeeded') {
    await new Promise(resolve => setTimeout(resolve, 3000))
    body = await call('GET', `/uploads/link/${encodeURIComponent(body.id)}`)
  }
  const s = body.source ?? {}
  console.log(`imported ${s.platform ?? 'link'}: ${s.seconds ?? '?'} s, ${s.width ?? '?'}x${s.height ?? '?'}`)
  return body.file
}

async function download(url, file) {
  const res = await fetch(url)
  if (!res.ok) die(`download failed: HTTP ${res.status}`)
  writeFileSync(file, Buffer.from(await res.arrayBuffer()))
}

// The clip as the raw request body (Replace Pro takes 64 MB at most)
async function uploadClip(file) {
  const data = await call('POST', '/uploads', { body: readFileSync(file), headers: { 'Content-Type': 'video/mp4' }, query: { filename: basename(file) } })
  return data.file
}

async function uploadImage(file) {
  const type = IMAGE_TYPES[extname(file).toLowerCase()]
  if (!type) die(`${file}: a face photo must be a .jpg, .png or .webp`)
  const form = new FormData()
  form.append('file', new Blob([readFileSync(file)], { type }), basename(file))
  const data = await call('POST', '/uploads', { body: form })
  return data.file
}

// A character whose card is this photo (free). Without an identity sheet it holds the face less well.
async function characterFromFace(photo) {
  const file = await uploadImage(photo)
  const name = `Cast ${basename(photo, extname(photo)).slice(0, 60)}`
  const created = await call('POST', '/characters', { json: { name, avatarUrl: file.url } })
  console.log(`character ${name}: char:${created.id}`)
  return `char:${created.id}`
}

// Free: one frame of the clip, read left to right (`who` = where each person is and what they do)
async function readPeople(clip, count, workdir) {
  const frame = join(workdir, 'frame.jpg')
  run('ffmpeg', ['-v', 'error', '-y', '-i', clip, '-frames:v', '1', '-vf', "scale='min(1280,iw)':-2", '-q:v', '3', frame])
  const dataUri = `data:image/jpeg;base64,${readFileSync(frame).toString('base64')}`
  const { people } = await call('POST', '/videos/edits/people', { json: { frame: dataUri, people: count } })
  return people.slice(0, count).map(person => person.who)
}

async function rate(resolution) {
  const { data } = await call('GET', '/models')
  const model = data.find(m => m.id === MODEL)
  if (!model) die(`${MODEL} is not in GET /v1/models`)
  return model.video_pricing.credits_per_second[resolution]
}

async function waitFor(id, every = 10_000, timeout = 5_400_000) {
  const deadline = Date.now() + timeout
  let last
  while (Date.now() < deadline) {
    const job = await call('GET', `/videos/generations/${id}`)
    if (job.status === 'succeeded' || job.status === 'failed') return job
    if (job.phase !== last) {
      last = job.phase
      console.log(`${id}: ${last ?? job.status}`)
    }
    await new Promise(resolve => setTimeout(resolve, every))
  }
  die(`${id}: still processing after ${timeout / 1000}s - poll it again later`)
}

const workdir = mkdtempSync(join(tmpdir(), 'eroq-replace-'))
process.on('exit', () => rmSync(workdir, { recursive: true, force: true }))
let started
{
  const isLink = /^https?:\/\//.test(clipArg)
  let local = null
  let clip = null
  let source
  if (isLink) {
    const file = await importLink(clipArg)
    if (opts['no-prepare']) source = `upload:${file.id}`
    else {
      local = join(workdir, 'link.mp4')
      await download(file.url, local)
    }
  }
  else local = clipArg
  if (local) {
    clip = opts['no-prepare'] ? local : prepare(local, Number(opts.start), Number(opts.seconds), workdir)
    source = `upload:${(await uploadClip(clip)).id}`
    console.log(`clip uploaded as ${source}`)
  }

  const cast = [...opts.character]
  for (const face of opts.face) cast.push(await characterFromFace(face))
  if (cast.length > 4) die('Replace Pro replaces up to 4 people per clip')
  let targets = opts.target
  if (!targets.length && cast.length > 1 && clip && has('ffmpeg')) {
    targets = await readPeople(clip, cast.length, workdir)
    console.log(`who is replaced: ${targets.join('; ')}`)
  }

  const perSecond = await rate(opts.resolution)
  let price = `${perSecond} credits per second of clip`
  if (clip && has('ffprobe')) {
    const billed = Math.max(MIN_SECONDS, Math.ceil(probeSeconds(clip) - GRACE))
    price = `${billed} s x ${perSecond} credits = ${billed * perSecond} credits`
  }
  console.log(`${MODEL} at ${opts.resolution}: ${price}`)
  if (!opts.yes) {
    const rl = createInterface({ input: process.stdin, output: process.stdout })
    const answer = await rl.question('Start the render? [y/N] ')
    rl.close()
    if (answer.trim().toLowerCase() !== 'y') die('stopped, nothing was charged')
  }

  const body = { model: MODEL, source, sheets: cast, resolution: opts.resolution }
  if (targets.length) body.targets = targets
  if (opts['heads-only']) body.outfits = cast.map(() => ({ mode: 'source' }))
  if (opts.note) body.prompt = opts.note
  started = await call('POST', '/videos/edits', { json: body })
  console.log(`${started.model}, ${started.duration}: ${started.usage?.credits_spent} credits spent, ${started.usage?.credits_remaining} left - job ${started.id}`)
}

const job = await waitFor(started.id)
if (job.status === 'failed') die(`failed (${job.error?.code}): ${job.error?.message} - credits refunded`)
if (!job.data?.length) die('succeeded, but the file is no longer served: poll the job again for a fresh link')
const path = `${opts.out}.mp4`
await download(job.data[0].url, path)
console.log(`saved ${path}`)
if (job.data[0].library_id) console.log(`in your library as ${job.data[0].library_id}`)
