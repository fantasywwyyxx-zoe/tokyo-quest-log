#!/usr/bin/env python3
"""Q-442: UI audit fixes F7-F10 (Zoe 2026-12-01
'fix the others too').
F7 detail period row: range nowrap + row wraps, so the
  status text drops to its own line instead of the date
  range breaking mid-token.
F8 filter sheet free-only toggle: min-height 36px.
F9 My List manage actions: real framed buttons.
F10 ICONS.ticket redrawn: bigger side notches + the
  perforation punched as evenodd holes (the old solid
  fill + fixed-navy dots collapsed into a dark blob at
  <=20px and ignored the theme)."""
import re, subprocess
from datetime import datetime, timezone, timedelta

SRC = 'index.html'
src = open(SRC, encoding='utf-8').read()

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, 'anchor count %d != %d for %r' % (src.count(old), n, old[:70])
    src = src.replace(old, new)

# F10: ticket glyph redraw (path + fixed-navy dots -> one
# evenodd path with punched perforation holes)
old_ticket = """ticket: ico('<path d="M2 4h12v3.4a2.3 2.3 0 0 0 0 4.2V15H2v-3.4a2.3 2.3 0 0 0 0-4.2z" transform="translate(0 -1)"/><rect x="9.4" y="4.6" width="1.5" height="1.5" fill="#26339b"/><rect x="9.4" y="7.2" width="1.5" height="1.5" fill="#26339b"/><rect x="9.4" y="9.8" width="1.5" height="1.5" fill="#26339b"/>'),"""
new_ticket = """ticket: ico('<path fill-rule="evenodd" d="M2 3.5h12v3.1a2.7 2.7 0 0 0 0 5.4v3.5H2v-3.5a2.7 2.7 0 0 0 0-5.4z M10.7 5.4m-1 0a1 1 0 1 0 2 0a1 1 0 1 0-2 0M10.7 8m-1 0a1 1 0 1 0 2 0a1 1 0 1 0-2 0M10.7 10.6m-1 0a1 1 0 1 0 2 0a1 1 0 1 0-2 0"/>'),"""
rep(old_ticket, new_ticket)

css = """
/* Q-442 audit fixes F7-F10 */
dialog#detail .detail-period-row { flex-wrap: wrap; }
dialog#detail .dp-range { white-space: nowrap; flex: none; }
#searchModal .ms-free { min-height: 36px; }
#view-mine .mine-manage-btn { background: var(--paper); border: 2px solid var(--line-c); border-radius: 10px; box-shadow: 0 2px 0 var(--edge); padding: 7px 12px; min-height: 34px; }
#view-mine .mine-manage-btn:active { transform: translateY(2px); box-shadow: 0 0 0 var(--edge); }
"""
k = src.rfind('</style>')
assert k > 0
src = src[:k] + css + src[k:]

# token
prev = subprocess.check_output(['git', 'rev-parse', '--short=8', 'HEAD'], text=True).strip()
jst = datetime.now(timezone(timedelta(hours=9)))
PFX = ''.join(map(chr, [116, 113, 108, 45]))
tok = PFX + jst.strftime('%Y%m%d-%H%M') + '-q442-' + prev
old = re.search(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', src)
assert old, 'old token not found'
src = src.replace(old.group(0), tok)
assert tok in src and old.group(0) not in src
open(SRC, 'w', encoding='utf-8').write(src)

vt = open('version.txt', encoding='utf-8').read()
vt2 = re.sub(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', tok, vt)
assert tok in vt2
open('version.txt', 'w', encoding='utf-8').write(vt2)
print('Q-442 BUILD OK', tok)
