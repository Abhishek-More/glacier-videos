// node tools/quality.ts <video.mp4> <seconds>
import { checkVideo } from '../lib/quality.ts';

const [file, seconds] = process.argv.slice(2);
if (!file || !Number(seconds)) throw new Error('Usage: node tools/quality.ts <video.mp4> <seconds>');
await checkVideo(file, Number(seconds));
console.log('QA passed', file);
