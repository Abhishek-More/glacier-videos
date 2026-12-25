# source tools/lib.sh   Every command takes a take folder, for example takes/crux-dec25/dab. Needs bash.
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
BL=/Applications/Blender.app/Contents/MacOS/Blender
RIG=$ROOT/takes/crux-sloper-motion/sloper.blend   # Climbing wall and Pip, opened by every Crux Lab take.
blend() { "$BL" -b --factory-startup --python-exit-code 1 "$@"; }
niche() { jq -r .niche "$1/script.json"; }

# bake <take> proof|master : proof is a few low-res poses, master is every frame (not rendered).
bake() { local d rig=(); d=$(cd "$1" && pwd) || return; [ "$(niche "$d")" = bouldering ] && rig=("$RIG")
  blend "${rig[@]}" -P "$d/animate.py" -- "$(basename "$d")" "$2" >"$d/$2.log" 2>&1 || { tail -20 "$d/$2.log"; return 1; }
  grep -E '^(Baked|Checked)' "$d/$2.log"; }
# board <take> : the proof poses without captions, in board.jpg. Paddle IQ takes only caption a full render.
board() { magick montage "$1"/frames/shot_*.png -tile 9x -geometry 150x267+1+1 "$1/board.jpg"; }
audit() { blend "$1/$(basename "$1").blend" -P "$ROOT/tools/audit.py" | grep -E 'AUDIT|Error'; return "${PIPESTATUS[0]}"; }
# render <take> : full-size frames in short bursts with rests. Run it again to resume. Delete frames/ after a new bake.
render() { blend "$1/$(basename "$1").blend" -P "$ROOT/tools/cool_render.py" -- "$(basename "$1")" >"$1/render.log" 2>&1; grep -E 'RENDERED|Error|Battery' "$1/render.log"; }
# finish <take> proof|encode : captioned storyboard.jpg, or video.mp4. Batches may share one finish.py in the parent folder.
finish() { local f=$1/finish.py; [ -f "$f" ] || f=$1/../finish.py; uv run --with pillow --with numpy python "$f" "$(basename "$1")" "$2"; }
# verify <take> : exact 24 fps, no repeated frames, then the quality check.
verify() { local v=$1/video.mp4 n
  n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$v")
  [ "$(ffprobe -v error -select_streams v -show_entries stream=avg_frame_rate -of csv=p=0 "$v")" = 24/1 ] || { echo 'not 24 fps'; return 1; }
  ffmpeg -v error -xerror -i "$v" -map 0:v -f framemd5 - | awk -v e="$n" '!/^#/{n++;if($NF==p)d++;p=$NF} END{print n,"frames,",d+0,"repeated";exit(n!=e||d!=0)}' || return 1
  node "$ROOT/tools/quality.ts" "$v" "$(awk "BEGIN{print $n/24}")"; }
# sheet <take> : one captioned frame per half second in sheet.jpg.
sheet() { local n; n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$1/video.mp4")
  ffmpeg -v error -y -i "$1/video.mp4" -vf "select=not(mod(n\,13)),scale=200:356,tile=9x$(((n/13+9)/9))" -frames:v 1 -q:v 2 "$1/sheet.jpg"; }
