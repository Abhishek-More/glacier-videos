import { z } from 'zod';

const beat = z.object({
  shotHint: z.string().trim().min(1).max(160).optional(),
  narration: z.string().trim().min(1),
  visual: z.record(z.string(), z.unknown()).optional(),
}).strict();

export const Script = z.object({
  niche: z.enum(['bouldering', 'pickleball', 'beauty']),
  title: z.string().trim().min(1).max(100),
  hook: z.string().trim().min(1).max(60),
  caption: z.string().trim().min(1).max(2000),
  beats: z.array(beat).min(1),
}).superRefine((script, ctx) => {
  const issue = (message: string) => ctx.addIssue({ code: 'custom', message });
  const narration = script.beats.map(beat => beat.narration).join(' ');
  const words = narration.split(/\s+/).length;
  if (words < 50 || words > 150) issue(`Narration is ${words} words; keep it 50 to 150`);
  // Short punchlines and commands can leave "you" implied.
  const address = /\b(?:you|your|yours|yourself|yourselves)\b/i;
  const direct = script.beats.filter(beat => address.test(beat.narration)).length;
  if (!address.test(script.beats[0]?.narration ?? '') || direct * 2 < script.beats.length) {
    issue('Keep the viewer in second person. Use you or your in the opening beat and at least half the beats.');
  }
  if (/\b(?:i|me|my|mine|myself|we|us|our|ours|ourselves)\b/i.test(narration)) issue('Rewrite first-person lines in second person.');
  // Spelled-out numbers keep the spoken words, captions and script text identical.
  if (/\d/.test(narration)) issue('Write numbers as words in narration');
});
export type Script = z.infer<typeof Script>;
