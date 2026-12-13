#!/usr/bin/env bash
# build.sh <work_root> <tag>: job.json -> <work>/<tag>/reel.ecproj (motion), log in <work>/<tag>/build.log
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
W="$1"; T="$2"; D="$W/$T"
EC="${motion:-motion-cli}"
rm -f "$D/reel.ecproj"
"$EC" script --eval "1" --empty --save-as "$D/reel.ecproj" >/dev/null
printf "var ADSPRO_TAG='%s'; var ADSPRO_ROOT='%s/';\n" "$T" "$W" > "$D/_run.jsx"
cat "$HERE/build_ec.jsx" >> "$D/_run.jsx"
"$EC" script "$D/_run.jsx" "$D/reel.ecproj" --save
