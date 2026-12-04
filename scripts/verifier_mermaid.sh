#!/bin/bash
# Rend chaque bloc ```mermaid des fichiers donnés avec mmdc et signale les échecs.
# Usage : bash scripts/verifier_mermaid.sh documentation/**/*.md
set -u
out=$(mktemp -d); fail=0; n=0
cfg="$out/puppeteer.json"; echo '{"args":["--no-sandbox"]}' > "$cfg"
for f in "$@"; do
  python3 - "$f" "$out" << 'PY'
import sys,re,os
f,out=sys.argv[1],sys.argv[2]
for i,b in enumerate(re.findall(r"```mermaid\n(.*?)```", open(f).read(), re.S)):
    open(os.path.join(out, os.path.basename(f).replace('.md','')+f"__{i}.mmd"),"w").write(b)
PY
done
for m in "$out"/*.mmd; do
  [ -e "$m" ] || continue
  n=$((n+1))
  if ! mmdc -p "$cfg" -i "$m" -o "${m%.mmd}.svg" -q > "${m%.mmd}.log" 2>&1 || grep -qi "syntax error" "${m%.mmd}.svg" 2>/dev/null; then
    fail=$((fail+1)); echo "ÉCHEC : $(basename "$m")"
  fi
done
echo "Diagrammes : $n, échecs : $fail"
[ "$fail" -eq 0 ]
