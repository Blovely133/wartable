#!/bin/bash
# kit.sh: a new beast out of a raw sculpt, from the first look to a finished figure in the game. HOW.md beside it says how to go about it and what to look for.
# Stand in an empty folder of your own OUTSIDE the game; whatever is calculated stays there. K=<the game>/tools/beast/kit.sh, then
#   bash $K start <name> <number> <letters_> <metres high> [folder of the sculpt]   once: line.py (joints, colours), moves/<name>.py (motions), know.json (what the game must know), links to the finished figures
#   bash $K run <steps>                 tools/art/live.py, several steps with commas: raw,skin,thin,flat,ask,paint,fig,look,check
#   bash $K py <tool> ...               a light tool of t/: sticks (joints in the sculpt), near (a place with its metres), flesh (poses on the raw points), lost (what got lost), rawpack (the sculpt itself for the camera, once)
#   bash $K know                        writes know.json into the game: number, height, circle, war table, packer
#   bash $K pack [only]                 motions and figure into the game (only: without working out the motions anew)
#   bash $K piece                       his little figure for the war table
#   bash $K rules                       do the blows arrive, does he die through the player, do the feet slide, does he lie on the ground
#   bash $K eyes <mark>                 the same, then a real fight seen with the player's eyes
#   bash $K look <mark> <jobs>          any picture out of the real game (the jobs stand at the head of t/look.mjs)
#   bash $K try <mark> <bodies> <groups> [sun,dusk]   a round of colours beside the sculpt and earlier rounds, WITHOUT packing: try a2 raw,now,a2 whole+face
#   bash $K clips <mark>                motions into files/<mark>.* WITHOUT packing; then CLIPS=<mark> in front of rules, eyes or look
#   bash $K tests                       everything that concerns him
#   bash $K show <mark>                 one large picture and a film, as show.json says
# The game has to be served for everything with pictures: GAME=its address. LINE=, GATE=: a command that is put in front of everything large, or of every browser, where several people share a computer. BEAST=boar in front: look at somebody else for once
here() { ( cd "$1" && { pwd -W 2>/dev/null || pwd; } ); }
D="$(here "$(dirname "${BASH_SOURCE[0]}")")"; W="$(here "$D/../..")"; H="$(here .)"; N="$(dirname "$W")"; export W GAME="${GAME:-http://127.0.0.1:8099/}" K="$D/kit.sh"
case "$H/" in "$W"/*) echo "not inside the game: go into an empty folder of your own first"; exit 1;; esac
export WARTABLE_TOOLS="${WARTABLE_TOOLS:-$N/wartable-tools}" WARTABLE_GEN="${WARTABLE_GEN:-$N/wartable-art/gen}"; FIG="${WARTABLE_FIGURES:-$N/wartable-art/finished}"; LIB="${WARTABLE_CC0:-$N/wartable-art/cc0}"
PY="${WARTABLE_PY:-$WARTABLE_TOOLS/venv/Scripts/python.exe}"; PK="${WARTABLE_PACKER:-$WARTABLE_TOOLS/venv-art/Scripts/python.exe}"          # one Python with rays (embreex, xatlas), one for the packer
export WARTABLE_ART="$H/art" WARTABLE_TMP="$H/art/tmp" WARTABLE_WEB="$H/art/web" WARTABLE_ASSETS="$W/assets" WARTABLE_LINE="$H/line.py" ASTCENC="${ASTCENC:-$WARTABLE_TOOLS/astcenc/bin/astcenc-avx2.exe}" CUDA_VISIBLE_DEVICES=-1 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
no() { echo "STOPPED: $*"; exit 1; }; large() { $LINE nice -n 15 "$@"; }; web() { $GATE nice -n 14 "$@"; }; keep() { cmp -s "$1" "$2" || { mkdir -p "$(dirname "$2")"; cp "$1" "$2.new" && mv "$2.new" "$2" && echo "into the game: ${2#$W/}"; }; }
do_=$1; shift; Q="$BEAST"; [ -f kit.env ] && . ./kit.env; [ -n "$Q" ] && BEAST="$Q"; export BEAST
case "$do_" in start|"") ;; *) [ -n "$BEAST" ] || no "no beast here yet: bash \$K start <name> ...";; esac
look() { local m=$1; shift; FULL=1 SHOTS=shots MARK=$m web node "$D/t/look.mjs" $BEAST "$@" 2>&1 | grep -v "FAILED http\|^error: Failed to load" | cut -c1-900; }
one() { local k=$1 r t; shift; "$@" > art/tmp/test_$k.log 2>&1; r=$?; t=$(grep -v "^ *$" art/tmp/test_$k.log | tail -${T:-1} | cut -c1-230); [ $r = 0 ] && ! grep -q "^FAIL\|^WRONG\| BAD\|[1-9][0-9]* failed" art/tmp/test_$k.log && echo "good   $k: $t" || { red=$((red+1)); echo "RED    $k: $(grep "^FAIL\|^WRONG\|BAD\|rror" art/tmp/test_$k.log | head -4 | cut -c1-230) $t"; }; }
case "$do_" in
start) [ $# -ge 4 ] || no "start <name> <number, the next free one behind the beasts in js/data.js> <his letters, mb_> <metres high> [folder of the sculpt below $WARTABLE_GEN]"; [ -d "$FIG/out" ] || no "no finished figures in $FIG/out (WARTABLE_FIGURES)"
  mkdir -p shots files moves art/out art/tmp art/web; for f in "$FIG"/out/*.pkl; do p=art/out/$(basename "$f"); [ -e $p ] || case $p in */clips.pkl) cp "$f" $p;; *) ln "$f" $p 2>/dev/null || cp "$f" $p;; esac; done          # links to the figures of the game: the tools replace such a file, never write into one yourself
  for f in ual1/UAL1_Standard.glb ual2/UAL2_Standard.glb; do mkdir -p art/cc0/$(dirname $f); [ -e art/cc0/$f ] || ln "$LIB/$f" art/cc0/$f 2>/dev/null || cp "$LIB/$f" art/cc0/$f; done
  "$PY" "$D/know.py" first "$@" && echo "BEAST=$1" > kit.env && echo "$(ls art/out | wc -l) figures in art/out. Next: HOW.md, part 2";;
run) steps=$1; shift; large "$PY" "$W/tools/art/live.py" "$steps" $BEAST "$@";;
py) t=$1; shift; case $t in rawpack) large "$PY" "$D/t/$t.py" "$@";; *) nice -n 15 "$PY" "$D/t/$t.py" "$@";; esac;;
know) "$PY" "$D/know.py";;
clips) nice -n 15 "$PY" "$D/t/clipsof.py" $1 moves/$BEAST.py told;;
rules) nice -n 14 node "$D/t/rules.mjs" $BEAST;;
eyes) nice -n 14 node "$D/t/rules.mjs" $BEAST; look $1 real:growl real:blows real:dies;;
look) look "$@";;
try) [ -n "$ONLY" ] || { large "$PY" "$W/tools/art/live.py" ${STEPS:-paint,fig} $BEAST | grep -v "open to\|  asked\|  painted" | cut -c1-300 | tail -8; "$PY" "$D/t/bodypack.py" $1 $BEAST || no "no figure"; }; BODIES=$2 LIGHT=${4:-sun} look $1 cmp:${3:-whole};;
pack) grep -q "'$BEAST'" "$W/js/data.js" || no "the game does not know him yet: bash \$K know"; keep line.py "$W/tools/art/beasts/$BEAST.py"; keep moves/$BEAST.py "$W/tools/art/moves/$BEAST.py"; "$PY" "$D/others.py" before
  [ "$1" = only ] || { large "$PK" "$W/tools/art/anims.py" > art/tmp/anims.log 2>&1 || no "the motions: $(tail -3 art/tmp/anims.log | cut -c1-400)"; grep -v "^ *$" art/tmp/anims.log | tail -3 | cut -c1-300; }
  rm -f art/web/*.astc art/web/*.webp; cp "$W/assets/fp/paint.json" art/web/paint.json; large "$PK" "$W/tools/art/pack.py" $BEAST > art/tmp/pack.log 2>&1 || no "the packer: $(tail -4 art/tmp/pack.log | cut -c1-400)"; tail -2 art/tmp/pack.log | cut -c1-260; large "$PK" "$W/tools/art/squash.py" > art/tmp/squash.log 2>&1 || no "squash.py: $(tail -3 art/tmp/squash.log)"
  "$PY" "$D/others.py" after $BEAST || exit 1; ( cd "$W" && node tests/paint.mjs | tail -3 | cut -c1-300 );;
piece) web node --import "file:///$D/t/hook.mjs" "$W/tools/dev/pieces.mjs" $BEAST;;
tests) red=0; one paint node "$W/tests/paint.mjs"; one fallen node "$W/tests/fallen.mjs" show; grep "$BEAST" art/tmp/test_fallen.log | cut -c1-200; one sizes node "$W/tests/sizes.mjs"; one quick web node "$W/tests/quick.mjs"; T=3 one stretch web node "$W/tools/dev/stretch.mjs" $BEAST; [ $red = 0 ] && echo "all good" || no "$red red: read art/tmp/test_*.log";;
show) m=$1; shift; [ $# = 0 ] && set -- show film; look $m "$@"; "$PY" "$D/t/show.py" $m;;
*) sed -n '2,20p' "$D/kit.sh"; exit 1;;
esac
