// Queues finished takes on YouTube and Facebook, then lists every posted take in Glacier's Video library with its script and a thumbnail.
// Glacier deletes a video 2 days after it posts and keeps the rest, but only for videos that have a thumbnail. Safe to run again.
//   source tools/lib.sh && publish [take=ISO time]...
//   for example  publish crux-dec29/hip=2026-12-29T08:00:00-05:00
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { createReadStream, existsSync, globSync, openAsBlob, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const TAKES = resolve(import.meta.dirname, '../takes'), GLACIER = resolve(import.meta.dirname, '../../glacier');
const { store } = await import(`${GLACIER}/packages/storage/index.ts`);
const pg = createRequire(`${GLACIER}/apps/distributor/cli.mjs`)('postgres');
const sql = (pg.default ?? pg)(process.env.DATABASE_URL, { onnotice() {} });
const CHANNELS = { bouldering: 'Crux Lab', pickleball: 'Paddle IQ', beauty: 'Glow Theory' };
const json = file => JSON.parse(readFileSync(file, 'utf8'));
const sha = async stream => { const hash = createHash('sha256'); for await (const part of stream) hash.update(part); return hash.digest('hex'); };

// Same rules as Compose: upload once, check the copy, then queue both channels together.
async function queue(take, time) {
  const dir = `${TAKES}/${take}`, saved = `${dir}/media.json`, { niche, title, caption } = json(`${dir}/script.json`), at = new Date(time);
  assert(+at > Date.now(), `${take}: that time has passed`);
  if (!existsSync(saved)) {
    const body = await openAsBlob(`${dir}/video.mp4`, { type: 'video/mp4' });
    writeFileSync(saved, JSON.stringify({ path: await store({ size: body.size, body }) }));
  }
  const { path } = json(saved), copy = await fetch(path, { signal: AbortSignal.timeout(90_000) });
  assert(copy.ok && await sha(copy.body) === await sha(createReadStream(`${dir}/video.mp4`)), `${take}: the uploaded file differs`);
  await sql.begin(async tx => {
    const accounts = await tx`select a.id, a.workspace_id from accounts a join workspaces w on w.id = a.workspace_id where w.studio
      and a.platform in ('youtube', 'facebook') and a.name = ${CHANNELS[niche]} and not a.disabled and not a.reconnect and a.disconnected_at is null for share of a`;
    assert.equal(accounts.length, 2, `${take}: its channels aren't ready`);
    const [busy] = await tx`select 1 from posts where account_id in ${tx(accounts.map(a => a.id))} and state <> 'failed'
      and (title = ${title} or abs(extract(epoch from publish_at - ${at}::timestamptz)) < 60)`;
    assert(!busy, `${take}: already queued, or another post has that time`);
    const request_id = randomUUID();
    await tx`insert into posts ${tx(accounts.map(a => ({ workspace_id: a.workspace_id, account_id: a.id, request_id, state: 'queued', publish_at: at,
      title, caption, visibility: 'public', made_with_ai: true, media_url: path })))}`;
  });
  console.log('queued', take, at.toLocaleString());
}

async function addToLibrary(take) {
  const { path } = json(`${TAKES}/${take}/media.json`), script = `${TAKES}/${take}/script.json`;
  if (!existsSync(script)) return;
  const posts = await sql`select p.id, p.created_at from posts p join workspaces w on w.id = p.workspace_id where w.studio and p.media_url = ${path} order by p.created_at, p.id`;
  if (!posts.length) return;
  const { niche, title, hook, caption, beats } = json(script), ids = posts.map(p => p.id);
  await sql.begin(async tx => {
    const [known] = await tx`select id, post_ids from videos where preview_url = ${path}`;
    if (known) return void await tx`update videos set post_ids = ${ids}, updated_at = now() where id = ${known.id} and not post_ids @> ${ids}`;
    // Deleted already: the row is there, without its file.
    if ((await tx`select 1 from videos where post_ids && ${ids}`).length) return;
    const { duration } = json(`${TAKES}/${take}/words.json`), slug = path.slice(path.lastIndexOf('/') + 1, -4);
    const [tip] = await tx`insert into tips (niche_id, slug, mistake, fix, why, source_url)
      select n.id, ${slug}, ${title}, ${caption}, '', '' from niches n join workspaces w on w.id = n.workspace_id where w.studio and n.slug = ${niche} returning id`;
    assert(tip, `${take}: no ${niche} brand`);
    // posts.video_id stays empty on purpose: Glacier writes and posts its own comments under posts that name their video.
    await tx`insert into videos (tip_id, status, script, duration_seconds, preview_url, post_ids, created_at, stage)
      values (${tip.id}, 'scheduled', ${tx.json({ title, hook, caption, beats })}, ${Math.ceil((duration + .65) * 24) / 24}, ${path}, ${ids}, ${posts[0].created_at}, 'Scheduled')`;
    console.log('library', take);
  });
}

// The frame half a second in, which the library showed before there were thumbnails.
async function addThumbnail({ id, preview_url }) {
  const jpg = execFileSync('ffmpeg', ['-v', 'error', '-ss', '0.5', '-i', preview_url, '-frames:v', '1', '-vf', 'scale=720:-2', '-q:v', '4', '-f', 'mjpeg', '-'], { maxBuffer: 2 ** 24 });
  assert(jpg.length > 5000, `${preview_url}: no picture`);
  const thumbnail = await store({ size: jpg.length, body: new Blob([jpg]) }, 'jpg');
  await sql`update videos set thumbnail_url = ${thumbnail}, updated_at = now() where id = ${id}`;
  console.log('thumbnail', id);
}

try {
  for (const arg of process.argv.slice(2)) await queue(...arg.split('='));
  for (const file of globSync('**/media.json', { cwd: TAKES }).sort()) await addToLibrary(file.slice(0, -'/media.json'.length));
  for (const video of await sql`select id, preview_url from videos where preview_url is not null and thumbnail_url is null order by created_at`) await addThumbnail(video);
} finally {
  await sql.end();
}
