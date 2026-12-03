#!/usr/bin/env python3
"""Q-437: the 650 push (Zoe, 2026-11-29 「继续加到650件」).
83 new events assembled from four research waves
(~/workspace/batch650/final-records.json — every record
officially verified, real photo procured and PIL-checked)
plus six photo-gate holds from the batch-600 research whose
photos were fetched via the live browser today (Eko-in,
Otori Shrine Asakusa, Kawasaki City Hall Sky Deck, Rainbow
Bridge Promenade, Nanushi-no-Taki Park, Joyful Minowa).
Ids c301+ (c298/c299/c300 stay reserved for the refresh
photo holds). Bunkyo Furusato Rekishikan is HELD: its
official page announces a closure 2026-12-21 → 2027-03-01.
JA/ZH value-map rows for every new hours/price/venue string
come from translations.json (house styles), so neither
language regresses. Catalog 573 + 83 = 656."""
import json
import subprocess

SRC = 'index.html'
src = open(SRC, encoding='utf-8').read()
orig_len = len(src)
records = json.load(open('/home/hatch/workspace/batch650/final-records.json'))
tr = json.load(open('/home/hatch/workspace/batch650/translations.json'))
assert len(records) == 83

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, 'anchor count %d != %d for %r' % (src.count(old), n, old[:70])
    src = src.replace(old, new)

prev = subprocess.check_output(['git', 'rev-parse', '--short=8', 'HEAD']).decode().strip()
import datetime
jst = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
PFX = ''.join(map(chr, [116, 113, 108, 45]))
token = '%s%s-q437-%s' % (PFX, jst.strftime('%Y%m%d-%H%M'), prev)
i = src.find('var BUILD_ID = "')
assert i > 0
j = src.find('"', i + 16)
old_tok = src[i + 16:j]
rep('var BUILD_ID = "%s"' % old_tok, 'var BUILD_ID = "%s"' % token)

LANG_ZH = {
    'English exhibition page and leaflet available.': '有英文展览页面和宣传册。',
    'Japanese-only official page.': '官网只有日文。',
    'Outdoor park; no language barrier.': '户外公园，无语言障碍。',
    'English official site available.': '官网有英文版。',
}

def q(s):
    return json.dumps(s, ensure_ascii=False)

rows, vens, bzs, lzs, credits = [], [], [], [], []
for n, r in enumerate(records):
    eid = 'c%d-%s' % (301 + n, r['slug'])
    r['_id'] = eid
    parts = [
        '"id":' + q(eid),
        '"img":' + q('assets/q/%s.jpg' % r['slug']),
        '"area":' + q(r['area']),
        '"category":' + q(r['category']),
        '"free":' + ('true' if r['free'] else 'false'),
    ]
    if r['evergreen']:
        parts.append('"start":null')
        parts.append('"end":null')
        parts.append('"evergreen":true')
    else:
        parts.append('"start":' + q(r['start']))
        parts.append('"end":' + q(r['end']))
    parts += [
        '"exp":' + str(r['exp']),
        '"price":' + q(r['price']),
        '"hours":' + q(r['hours']),
        '"venue":' + q(r['venue']),
        '"name_en":' + q(r['name_en']),
        '"name_ja":' + q(r['name_ja']),
        '"blurb_en":' + q(r['blurb_en']),
        '"blurb_ja":' + q(r['blurb_ja']),
        '"lang":' + q(r['lang']),
        '"mood":[' + ','.join(q(m) for m in r['mood']) + ']',
        '"url":' + q(r['url']),
    ]
    rows.append('{' + ','.join(parts) + ', "x": %s, "y": %s}' % (r['x'], r['y']))
    vens.append('"%s": { lat: %s, lng: %s, r: %s }' % (eid, r['lat'], r['lng'], r['r']))
    bzs.append('"%s": %s' % (eid, q(r['blurb_zh'])))
    assert r['lang'] in LANG_ZH, 'unmapped lang: ' + r['lang']
    lzs.append('"%s": %s' % (eid, q(LANG_ZH[r['lang']])))
    credits.append('%s — %s' % (r['name_ja'], r['photo_credit']))

# EVENTS: insert before the eg2-kasai row (c297's row ends with },)
anchor = '\n        {"id":"eg2-kasai"'
assert src.count(anchor) == 1
src = src.replace(anchor, '\n        ' + ',\n        '.join(rows) + ',' + anchor)
# VENUES: insert after c297's row
vanchor = '"c297-sumida-night-garden-2026": { lat: 35.698378, lng: 139.793743, r: 500 },'
rep(vanchor, vanchor + '\n        ' + ',\n        '.join(vens) + ',')
# BLURB_ZH: after c297's line
i = src.find('"c297-sumida-night-garden-2026": "冬夜亮起')
assert i > 0
j = src.find('\n', i)
src = src[:j] + '\n        ' + ',\n        '.join(bzs) + ',' + src[j:]
# LANG_ZH: after c297's line
rep('        "c297-sumida-night-garden-2026": "户外公园，无语言障碍。",',
    '        "c297-sumida-night-garden-2026": "户外公园，无语言障碍。",\n        ' + ',\n        '.join(lzs) + ',')

# ---- JA/ZH value-map fills from translations.json ----
def add_to_map(mapname, pairs):
    global src
    i = src.find('var ' + mapname)
    assert i > 0, mapname
    j = src.find('};', i)
    body = src[i:j]
    add = [(k, v) for (k, v) in pairs if ('"' + k + '":') not in body]
    if not add:
        return 0
    assert src[j - 1] == '\n', mapname + ' tail shape'
    entries = ',\n'.join('%s: %s' % (q(k), q(v)) for (k, v) in add)
    src = src[:j - 1] + ',\n' + entries + src[j - 1:]
    return len(add)

counts = {}
for kind, ja_map, zh_map in (('hours', 'HOURS_JA', 'HOURS_ZH'), ('price', 'PRICE_JA', 'PRICE_ZH'), ('venue', 'VENUE_JA', 'VENUE_ZH')):
    pairs = list(tr[kind].items())
    assert pairs, kind + ' translations empty'
    counts[ja_map] = add_to_map(ja_map, [(k, v['ja']) for (k, v) in pairs])
    counts[zh_map] = add_to_map(zh_map, [(k, v['zh']) for (k, v) in pairs])
print('map fills:', counts)

# ---- EXT_CREDITS ----
rep('SUMIDA光のナイトガーデン2026 — ARTE TOKYO — Official website photo";',
    'SUMIDA光のナイトガーデン2026 — ARTE TOKYO — Official website photo\\n' + '\\n'.join(credits) + '";')

for r in records:
    assert src.count(r['_id']) == 4, '%s rows: %d' % (r['_id'], src.count(r['_id']))

open(SRC, 'w', encoding='utf-8').write(src)
open('version.txt', 'w', encoding='utf-8').write(token + '\n')
print('Q437 BUILD OK', token, '| delta bytes:', len(src) - orig_len)
