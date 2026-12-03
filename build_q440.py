#!/usr/bin/env python3
"""Q-440: home scheme B (Zoe picked 2026-12-01) + tagline
removed (Zoe: 'give it the chop, keep saving space').
- .home-areas moves above #homeFeed in the markup.
- CSS = the exact base+B blocks from the approved scheme-B
  prototype (build_schemes.py), extracted verbatim, plus
  #homeTagline/#homeSub display:none.
- No JS changes."""
import re, subprocess
from datetime import datetime, timezone, timedelta

SRC = 'index.html'
src = open(SRC, encoding='utf-8').read()

# --- extract the approved prototype CSS verbatim ---
proto = open('/home/hatch/workspace/proto-game/build_schemes.py', encoding='utf-8').read()
def grab(name, text):
    m = re.search(name + r' = """\n(.*?)"""', text, re.S)
    assert m, name
    return m.group(1)
css = grab('base', proto) + grab('B', proto)
css += '\n#view-home #homeTagline, #view-home #homeSub { display: none; }\n'
assert '.ha-tile' in css and 'home-head' in css

# --- areas above feed (same anchors as the prototype) ---
ai = src.find('<div class="home-areas" id="homeAreas">')
assert ai > 0
aj = src.find('</div>\n        </div>', ai)
areas_block = src[ai:aj + len('</div>')]
assert 'homeAreasRow' in areas_block
src = src[:ai] + src[aj + len('</div>'):]
fi = src.find('<section class="home-feed" id="homeFeed">')
assert fi > 0
src = src[:fi] + areas_block + '\n          ' + src[fi:]
assert src.find('id="homeAreas"') < src.find('id="homeFeed"')

# --- append CSS at the last </style> ---
k = src.rfind('</style>')
assert k > 0
src = src[:k] + '\n/* Q-440 home scheme B */' + css + src[k:]

# --- token ---
prev = subprocess.check_output(['git', 'rev-parse', '--short=8', 'HEAD'], text=True).strip()
jst = datetime.now(timezone(timedelta(hours=9)))
PFX = ''.join(map(chr, [116, 113, 108, 45]))
tok = PFX + jst.strftime('%Y%m%d-%H%M') + '-q440-' + prev
old = re.search(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', src)
assert old, 'old token not found'
src = src.replace(old.group(0), tok)
assert tok in src and old.group(0) not in src
open(SRC, 'w', encoding='utf-8').write(src)

vt = open('version.txt', encoding='utf-8').read()
vt2 = re.sub(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', tok, vt)
assert tok in vt2
open('version.txt', 'w', encoding='utf-8').write(vt2)
print('Q-440 BUILD OK', tok)
