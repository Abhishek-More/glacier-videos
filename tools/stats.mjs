// Lists every video's results on YouTube and Facebook, best first, then what is queued. Reads only.
//   source tools/lib.sh && stats
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const pg = createRequire(resolve(import.meta.dirname, '../../glacier/apps/distributor/cli.mjs'))('postgres');
const sql = (pg.default ?? pg)(process.env.DATABASE_URL, { onnotice() {} });
const row = values => console.log(Object.values(values).map(value => value ?? '-').join(' | '));

try {
  for (const platform of ['youtube', 'facebook']) for (const name of ['Crux Lab', 'Paddle IQ', 'Glow Theory']) {
    console.log(`\n## ${name} on ${platform}\nviews | likes | comments | shares | % watched | seconds watched | % skipped | posted (ET) | title`);
    for (const video of await sql`select v.views, v.likes, v.comments, v.shares, round(v.average_percent::numeric) percent, round(v.average_seconds::numeric, 1) seconds,
      round(v.skip_percent::numeric) skipped, to_char(v.published_at at time zone 'America/New_York', 'MM-DD HH24:MI') posted, coalesce(p.title, n.title) title
      from ${sql(`${platform}_videos`)} v left join posts p on p.id = v.post_id left join native_posts n on n.id = v.post_id
      where v.integration_id in (select a.id from accounts a join workspaces w on w.id = a.workspace_id where w.studio and a.platform = ${platform} and a.name = ${name})
      order by v.views desc nulls last`) row(video);
  }
  console.log('\n## Posts from the last day and everything queued\ntime (ET) | channel | platform | state | title | error');
  for (const post of await sql`select to_char(p.publish_at at time zone 'America/New_York', 'MM-DD HH24:MI') at, a.name, a.platform, p.state, p.title, p.error
    from posts p join accounts a on a.id = p.account_id join workspaces w on w.id = p.workspace_id
    where w.studio and p.publish_at > now() - interval '1 day' order by p.publish_at, a.name, a.platform`) row(post);
} finally {
  await sql.end();
}
