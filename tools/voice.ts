// node --env-file=.env tools/voice.ts <take-dir>...   Checks script.json, records it and speeds it up slightly.
import { execFileSync as run } from 'node:child_process';
import fs from 'node:fs';
import { Script } from '../lib/script.ts';
import { narrate } from '../lib/voice.ts';

const SPEED = 1.15;
const SIGNOFF = 'Follow for more pickleball tips.'; // Already recorded in takes/paddle-iq/follow-release.

for (const dir of process.argv.slice(2)) {
  if (fs.existsSync(`${dir}/Brian/voice.wav`)) throw new Error(`Already recorded: ${dir}`);
  const save = (name: string, value: unknown) => fs.writeFileSync(`${dir}/${name}.json`, JSON.stringify(value, null, 2));
  const { beats } = Script.parse(JSON.parse(fs.readFileSync(`${dir}/script.json`, 'utf8')));
  const signoff = beats.at(-1)!.narration === SIGNOFF;
  const text = (signoff ? beats.slice(0, -1) : beats).map(beat => beat.narration).join(' ');
  const original = await narrate(text, `${dir}/Brian`, undefined, usage => save('usage', usage));
  const [audio, timing] = signoff ? ['body', 'body'] : ['voice', 'words'];
  run('ffmpeg', ['-v', 'error', '-y', '-i', `${dir}/Brian/voice.wav`, '-af', `atempo=${SPEED}`, '-ar', '24000', `${dir}/${audio}.wav`]);
  const duration = Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', `${dir}/${audio}.wav`], { encoding: 'utf8' }));
  const words = original.words.map(word => ({ ...word, start: word.start / SPEED, end: Math.min(duration, word.end / SPEED) }));
  save(timing, { duration, words });
  console.log(`\n${dir} ${duration.toFixed(2)}s\n${words.map(word => `${word.text}@${word.start.toFixed(2)}`).join(' ')}`);
}
