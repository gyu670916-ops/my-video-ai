#!/usr/bin/env bash
# 下載 Noto Serif TC（OFL-1.1，npm @fontsource/noto-serif-tc）到 composition/fonts/serif/（不進 Git）
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
(cd "$T" && npm pack @fontsource/noto-serif-tc@5.3.2 --silent >/dev/null && tar xzf fontsource-noto-serif-tc-*.tgz)
D=composition/fonts/serif; mkdir -p "$D"
for w in 600 900; do
  cp "$T"/package/files/*-"$w"-normal.woff2 "$D"/
  sed -e 's#url(./files/#url(./#g' -e 's#, url([^)]*\.woff) format(.woff.)##g' "$T/package/$w.css" > "$D/$w.css"
done
cp "$T/package/LICENSE" "$D/LICENSE"
echo "字型就緒：$(ls "$D"/*.woff2 | wc -l) 個檔案"
