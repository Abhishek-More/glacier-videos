#!/bin/bash
# bash tools/doctor.sh   Checks that this Mac can make the videos, then whether it can post them. Changes nothing and spends no credits.
cd "$(dirname "$0")/.." && source tools/lib.sh
bad=0
ok() { echo "ok       $1"; }
no() { echo "MISSING  $1"; bad=1; }
note() { echo "note     $1"; }
has() { command -v "$1" >/dev/null && ok "$1" || no "$1: $2"; }

[ "$(uname -sm)" = 'Darwin arm64' ] && ok "macOS $(sw_vers -productVersion) on Apple silicon" || no 'a Mac with Apple silicon. The fonts, video encoder and render script need it'
v=$("$BL" --version 2>/dev/null | head -1)
[ "$v" = 'Blender 5.1.0' ] && ok "$v" || no "Blender 5.1.0 in /Applications (found: ${v:-none}). Other versions can change the picture"
[[ $(node -v 2>/dev/null) == v24.* ]] && ok "Node $(node -v)" || no "Node 24 (found: $(node -v 2>/dev/null || echo none))"
has pnpm 'npm i -g pnpm@9.15.9'
for tool in uv jq; do has $tool "brew install $tool"; done
has magick 'brew install imagemagick'
has ffmpeg 'brew install ffmpeg'; has ffprobe 'brew install ffmpeg'
ffmpeg -hide_banner -encoders 2>/dev/null | grep -q h264_videotoolbox && ok 'ffmpeg h264_videotoolbox' || no 'h264_videotoolbox in ffmpeg: brew install ffmpeg'
for font in '/System/Library/Fonts/Avenir Next.ttc' '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'; do [ -f "$font" ] && ok "$font" || no "$font, which comes with macOS"; done
[ -d node_modules/zod ] && ok 'node_modules' || no 'node_modules: pnpm install'
for file in "$RIG" blender/bathroom.py takes/paddle-iq/jan-rules/props.py takes/paddle-iq/debate/common.py takes/glow/common.py; do [ -f "$file" ] && ok "${file#"$ROOT"/}" || no "$file: this checkout is incomplete"; done
claude auth status --json 2>/dev/null | jq -e '.loggedIn and .authMethod == "claude.ai"' >/dev/null && ok 'Claude Code login' || no 'Claude Code signed in to a claude.ai plan: claude auth login. The final quality check uses it'

key() { sed -n "s/^$1=//p" .env 2>/dev/null | tail -1 | tr -d "\"'"; }
[ "$(key VOICE_PROVIDER)" = elevenlabs ] && ok 'VOICE_PROVIDER=elevenlabs' || no 'VOICE_PROVIDER=elevenlabs in .env: cp .env.example .env. Without it you get a different voice'
voice=$(key ELEVENLABS_VOICE_ID)
[ -n "$voice" ] || voice=$(grep ELEVENLABS_VOICE_ID lib/voice.ts | cut -d "'" -f 2)
api() { curl -s --max-time 20 -H @<(echo "xi-api-key: $(key ELEVENLABS_API_KEY)") "https://api.elevenlabs.io/v1/$1"; }
if [ -z "$(key ELEVENLABS_API_KEY)" ]; then no 'ELEVENLABS_API_KEY in .env'
else
  name=$(api "voices/$voice" | jq -r '.name // empty' 2>/dev/null); [ -n "$name" ] && ok "ElevenLabs voice: $name" || no "ElevenLabs voice $voice: check the key, or add the voice from the Voice Library"
  left=$(api user/subscription | jq -r 'select(.character_limit) | "\(.character_limit - .character_count) credits left on the \(.tier) plan"' 2>/dev/null); note "${left:-ElevenLabs credits unknown: this key is not allowed to read them}"
fi

echo; echo 'Posting (publish and stats):'; made=$bad; bad=0
if [ ! -f ../glacier/packages/storage/index.ts ]; then no 'the glacier repo at ../glacier'
elif [ ! -d ../glacier/apps/distributor/node_modules/postgres ]; then no 'its packages: cd ../glacier && pnpm install'
else
  ok '../glacier'
  for name in DATABASE_URL CLOUDFLARE_ACCOUNT_ID CLOUDFLARE_ACCESS_KEY CLOUDFLARE_SECRET_ACCESS_KEY CLOUDFLARE_BUCKETNAME CLOUDFLARE_BUCKET_URL; do
    glacier -e 'process.exit(process.env[process.argv[1]] ? 0 : 1)' $name 2>/dev/null && ok $name || no "$name in .env"; done
  stats >/dev/null 2>&1 && ok 'database' || no 'a working DATABASE_URL'
fi
echo; [ $made = 0 ] && echo 'Ready to make videos.' || echo 'Not ready to make videos: fix the lines marked MISSING.'
[ $bad = 0 ] && echo 'Ready to post.' || echo 'Not ready to post. Making videos still works without it.'
exit $made
