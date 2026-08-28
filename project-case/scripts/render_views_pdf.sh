#!/bin/bash
# Rendert die Reveal-Views eines Projekts als Querformat-PDF (eine Seite je Slide).
# Aufruf aus dem Projekt-Root:  bash <SKILL>/scripts/render_views_pdf.sh [zielordner]
#
# Zwei Fallstricke, beide hier gelöst:
#  1) Die Bildschirm-Navigation (Pfeile, Fortschritt, Kapitel-Tracker, Start-Button) muss
#     ausgeblendet werden — als NORMALES Stylesheet injiziert.
#  2) Chrome headless erwischt gelegentlich den Moment vor Reveals PDF-Layout und fällt dann
#     auf US-Letter-Hochformat zurück (612x792) statt Querformat (821x578). Das ist ein
#     Timing-Rennen und trifft mal die eine, mal die andere View — deshalb Retry mit Prüfung
#     der MediaBox statt Fehlersuche im CSS.
set -e
OUT="${1:-pdf}"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TMP=$(mktemp -d)
CSS='<style>.nav-arrow,[class*="stk"],#progress-track,#progress-fill,#slideticks,.title-cta,.reveal .progress,.reveal .controls,.reveal .slide-number{display:none!important}</style>'
mkdir -p "$OUT"
cp -R public "$TMP/pub"
for v in overview storyview techview; do
  [ -f "$TMP/pub/$v.html" ] || continue
  python3 - "$TMP/pub/$v.html" "$CSS" <<'PY'
import sys
f, css = sys.argv[1], sys.argv[2]
s = open(f, encoding='utf-8').read()
open(f, 'w', encoding='utf-8').write(s.replace('</head>', css + '\n</head>', 1))
PY
  for attempt in 1 2 3 4; do
    "$CHROME" --headless --disable-gpu --no-pdf-header-footer --allow-file-access-from-files \
      --run-all-compositor-stages-before-draw --virtual-time-budget=30000 \
      --print-to-pdf="$OUT/$v.pdf" "file://$TMP/pub/$v.html?print-pdf" >/dev/null 2>&1
    if python3 -c "
import re,sys
d=open('$OUT/$v.pdf','rb').read()
boxes={m.group(1).decode() for m in re.finditer(rb'/MediaBox\s*\[([^\]]+)\]',d)}
pages=len(re.findall(rb'/Type\s*/Page[^s]',d))
ok = len(boxes)==1 and boxes.pop().startswith('0 0 821')
print(f'  {\"$v\":<11} Versuch $attempt: {pages} Seiten', 'OK' if ok else 'Hochformat, neuer Versuch')
sys.exit(0 if ok else 1)
"; then break; fi
  done
done
rm -rf "$TMP"
