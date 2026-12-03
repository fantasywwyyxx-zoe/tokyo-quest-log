#!/usr/bin/env python3
"""Q-439: apply the 2026-12-01 daily-refresh findings
(refresh-pending.md §0/§1) via the dev pipeline — the
refresh job's git ops stay blocked pending Zoe's decision.
Deletes: b3-godzilla-rally, c32-asakusa-ueno-rally
(ended 2026-11-30).
Adds (5): c390 Yasukuni Shrine, c391 Oji Fox Parade,
c392 Queer Art Lessons, c393 Postal Art, c394 Happo-en
Garden. Catalog 662 - 2 + 5 = 665.
Dev corrections vs the refresh draft:
- c391 hours: the 34th timetable is NOT published
  (official site checked 2026-12-01; only the 33rd
  pattern 23:00 exists) — use the existing string
  "Hours — see official site" instead of the unverified
  "23:00–1:30". Re-check when registration opens ~12/23.
- c391 photo: the flyer-scan crop kept a blue diagonal
  band at the right edge and a dark band at top — cropped
  right 20% + top 6% (512x1175, subject intact).
- c393 coords: draft reused c194's (Baba Daimon) with a
  ~500m offset; corrected to the museum's official
  address 35.67889, 139.49222 (Wikipedia JA / place record).
- c394 hours: "10:00–22:00" came from a secondary source;
  the official garden page publishes no hours — use the
  existing "Grounds open daily". Coords corrected to the
  official address 35.63833, 139.72875 (Wikipedia JA).
- c393 photo is small (423x650) but a real artwork photo;
  kept (card crops to 16/10)."""
import json
import re
import subprocess

SRC = 'index.html'
src = open(SRC, encoding='utf-8').read()
orig_len = len(src)

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, 'anchor count %d != %d for %r' % (src.count(old), n, old[:70])
    src = src.replace(old, new)

prev = subprocess.check_output(['git', 'rev-parse', '--short=8', 'HEAD']).decode().strip()
import datetime
jst = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
PFX = ''.join(map(chr, [116, 113, 108, 45]))
token = '%s%s-q439-%s' % (PFX, jst.strftime('%Y%m%d-%H%M'), prev)
i = src.find('var BUILD_ID = "')
assert i > 0
j = src.find('"', i + 16)
old_tok = src[i + 16:j]
rep('var BUILD_ID = "%s"' % old_tok, 'var BUILD_ID = "%s"' % token)

# ---- deletions (ended 2026-11-30) ----
def del_line_containing(needle, n=4):
    # 4 lines: EVENTS row (id + img on one line), VENUES, BLURB_ZH, LANG_ZH
    global src
    lines = src.split('\n')
    hits = [k for k, ln in enumerate(lines) if needle in ln]
    assert len(hits) == n, '%s: %d lines' % (needle, len(hits))
    for k in reversed(hits):
        del lines[k]
    src = '\n'.join(lines)

for eid in ('b3-godzilla-rally', 'c32-asakusa-ueno-rally'):
    assert src.count(eid) == 5, eid  # EVENTS id + img + VENUES + BLURB_ZH + LANG_ZH
    del_line_containing('"%s"' % eid)
    assert src.count(eid) == 0  # EVENTS row carried the img filename too; the file itself stays per precedent

# ---- LANG_ZH values for reused lang strings ----
def lang_zh_for_lang(en):
    i = src.find('"lang":' + json.dumps(en, ensure_ascii=False))
    assert i > 0, 'no event carries lang: ' + en
    ids = re.findall(r'"id":"([^"]+)"', src[max(0, i - 1200):i])
    assert ids, 'id not found before lang: ' + en
    eid = ids[-1]  # nearest preceding id = the row carrying this lang
    li = src.find('var LANG_ZH')
    lj = src.find('};', li)
    mm = re.search('"%s": "((?:[^"\\\\]|\\\\.)*)"' % re.escape(eid), src[li:lj])
    assert mm, 'LANG_ZH row missing for ' + eid
    return mm.group(1)

LANG_ZH = {
    'English exhibition page and leaflet available.': '有英文展览页面和宣传册。',
    'Japanese-only official page.': '官网只有日文。',
    'Outdoor park; no language barrier.': '户外公园，无语言障碍。',
    'English official site available.': '官网有英文版。',
    'Hours — see official site': lang_zh_for_lang('Hours — see official site') if False else None,
}
# "Hours — see official site" is an hours string, not a lang string; drop it.
del LANG_ZH['Hours — see official site']
LANG_ZH['English + Japanese official site.'] = lang_zh_for_lang('English + Japanese official site.')
LANG_ZH['Bilingual official site (EN/JA).'] = lang_zh_for_lang('Bilingual official site (EN/JA).')

def q(s):
    return json.dumps(s, ensure_ascii=False)

records = [
    dict(id='c390-yasukuni-shrine', slug='yasukuni-shrine', area='Kudanshita', category='Landmark', free=True,
         start=None, end=None, evergreen=True, exp=50, price='Free',
         hours='6:00–17:00 (Nov–Feb); 6:00–18:00 (Mar–Oct)', venue='Yasukuni Shrine, Kudanshita',
         lang='English + Japanese official site.',
         name_en='Yasukuni Shrine', name_ja='靖国神社',
         blurb_en="Tokyo's great shrine of remembrance, founded in 1869, whose vast quiet grounds, towering torii and cherry trees sit a minute from Kudanshita Station.",
         blurb_ja='1869年創建の東京を代表する神社。九段下駅からすぐの広い境内に、大きな鳥居と桜が静かに佇む。',
         blurb_zh='创建于1869年的东京著名神社，九段下站旁，宽阔肃穆的境内有高大的鸟居与樱花。',
         mood=['shrine', 'history'], url='https://www.yasukuni.or.jp/',
         lat=35.6953232, lng=139.7433295, r=400, x=65.9, y=46.7,
         credit='Yasukuni Shrine — Official website photo'),
    dict(id='c391-oji-fox-parade', slug='oji-fox-parade', area='Oji, Kita', category='Landmark', free=True,
         start='2026-12-31', end='2027-01-01', evergreen=False, exp=50, price='Free',
         hours='Hours — see official site', venue='Oji Inari Shrine, Oji',
         lang='Japanese-only official page.',
         name_en='Oji Fox Parade', name_ja='王子狐の行列',
         blurb_en="On New Year's Eve, fox-masked figures in kimono process by lantern light from Shozoku Inari to Oji Inari Shrine — watching is free; joining the procession costs ¥2,000 by advance application.",
         blurb_ja='大晦日の夜、狐の面と着物姿の行列が提灯の灯りの中、装束稲荷から王子稲荷神社へ練り歩く。見物は無料、行列への参加は事前申込で2,000円。',
         blurb_zh='除夕之夜，戴狐狸面具、身着和服的队伍提灯从装束稻荷走向王子稻荷神社。观赏免费，加入队伍需提前申请，费用2,000日元。',
         mood=['festival', 'traditional'], url='https://kitsune.tokyo-oji.jp/',
         lat=35.756076, lng=139.73334, r=300, x=64.7, y=36.7,
         credit='Oji Fox Parade Committee — Official website photo'),
    dict(id='c392-queer-art-lessons', slug='queer-art-lessons', area='Shibuya', category='Art', free=False,
         start='2026-12-25', end='2027-02-01', evergreen=False, exp=50, price='Adults ¥500',
         hours='11:00–21:00 (last entry 30 min before closing); closed Jan 1–2', venue='PARCO MUSEUM TOKYO, Shibuya PARCO 4F',
         lang='Japanese-only official page.',
         name_en='Queer Art Lessons: Queer Life and the Constellation of Art', name_ja='Queer Art Lessons クィアな生とアートの星座',
         blurb_en='Six artists — including Yoshiko Shimada and BuBu de la Madeleine — trace queer life and feminism through painting, photography, film and a blood-red bridal gown.',
         blurb_ja='嶋田美子やブブ・ド・ラ・マドレーヌら6名のアーティストが、絵画・写真・映像・真紅のウェディングドレスでクィアな生とフェミニズムをたどる。',
         blurb_zh='嶋田美子、BuBu de la Madeleine等六位艺术家以绘画、摄影、影像与血红婚纱，追溯酷儿生活与女性主义。',
         mood=['contemporary'], url='https://art.parco.jp/museumtokyo/detail/?id=2063',
         lat=35.66199, lng=139.69878, r=150, x=60.6, y=52.1,
         credit='Hana Yagi, photo: Elizaveta Porodina — PARCO press photo'),
    dict(id='c393-postal-art-fuchu', slug='postal-art-fuchu', area='Fuchu', category='Art', free=False,
         start='2026-12-12', end='2027-02-21', evergreen=False, exp=50, price='Adults ¥800',
         hours='10:00–17:00 (last entry 16:30), closed Mondays', venue='Fuchu Art Museum, Fuchu',
         lang='Japanese-only official page.',
         name_en='Postal Art', name_ja='郵便と／の美術',
         blurb_en="From Japan's first stamps to postbox sculptures, the Postal Museum's holdings trace how mail and art shaped each other from Meiji to the postwar era.",
         blurb_ja='日本初の切手からポストの彫刻まで、郵政博物館の所蔵品で明治から戦後までの郵便と美術の関わりをたどる。',
         blurb_zh='从日本首套邮票到邮筒雕塑，以邮政博物馆藏品追溯明治至战后邮政与美术如何彼此塑造。',
         mood=['retrospective', 'history'], url='https://www.city.fuchu.tokyo.jp/art/tenrankai/kikakuten/2026_Postal-Art.html',
         lat=35.67889, lng=139.49222, r=200, x=36.0, y=49.4,
         credit='Postal Museum — Official exhibition photo'),
    dict(id='c394-happoen-garden', slug='happoen-garden', area='Shirokanedai', category='Landmark', free=True,
         start=None, end=None, evergreen=True, exp=50, price='Free',
         hours='Grounds open daily', venue='Happo-en, Shirokanedai',
         lang='Bilingual official site (EN/JA).',
         name_en='Happo-en Garden', name_ja='八芳園 庭園',
         blurb_en='A 400-year-old strolling garden of pond, pines and 500-year-old bonsai, free to wander a minute from Shirokanedai Station — at its best under autumn maples or February kawazu cherry.',
         blurb_ja='400年の歴史をもつ回遊式庭園。池と松、樹齢500年の盆栽を無料で散策でき、白金台駅から徒歩1分。秋の紅葉と2月の河津桜が見頃。',
         blurb_zh='拥有400年历史的回游式庭园，池塘、松树与树龄500年的盆景皆可免费漫步，白金台站步行1分钟，秋日红叶与二月河津樱最美。',
         mood=['garden', 'quiet'], url='https://happo-en.com/garden/',
         lat=35.63833, lng=139.72875, r=400, x=64.1, y=56.0,
         credit='Happo-en — Official website photo'),
]

rows, vens, bzs, lzs, credits = [], [], [], [], []
for r in records:
    parts = [
        '"id":' + q(r['id']),
        '"img":' + q('assets/q/%s.jpg' % r['slug']),
        '"area":' + q(r['area']),
        '"category":' + q(r['category']),
        '"free":' + ('true' if r['free'] else 'false'),
    ]
    if r['evergreen']:
        parts += ['"start":null', '"end":null', '"evergreen":true']
    else:
        parts += ['"start":' + q(r['start']), '"end":' + q(r['end'])]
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
    vens.append('"%s": { lat: %s, lng: %s, r: %s }' % (r['id'], r['lat'], r['lng'], r['r']))
    bzs.append('"%s": %s' % (r['id'], q(r['blurb_zh'])))
    assert r['lang'] in LANG_ZH, 'unmapped lang: ' + r['lang']
    lzs.append('"%s": %s' % (r['id'], q(LANG_ZH[r['lang']])))
    credits.append('%s — %s' % (r['name_ja'], r['credit']))

# EVENTS: insert before eg2-kasai (c389's row ends with },)
anchor = '\n        {"id":"eg2-kasai"'
assert src.count(anchor) == 1
src = src.replace(anchor, '\n        ' + ',\n        '.join(rows) + ',' + anchor)
# VENUES: insert after c389's row
vanchor = '"c389-constitutional-memorial-hall": { lat: 35.6778, lng: 139.7447, r: 400 },'
rep(vanchor, vanchor + '\n        ' + ',\n        '.join(vens) + ',')
# BLURB_ZH: after c389's line
i = src.find('"c389-constitutional-memorial-hall": "位于国会议事堂旁')
assert i > 0
j = src.find('\n', i)
src = src[:j] + '\n        ' + ',\n        '.join(bzs) + ',' + src[j:]
# LANG_ZH: after c389's line
rep('        "c389-constitutional-memorial-hall": "官网只有日文。",',
    '        "c389-constitutional-memorial-hall": "官网只有日文。",\n        ' + ',\n        '.join(lzs) + ',')

# ---- JA/ZH value-map fills (new strings this wave) ----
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

fills = {
    'HOURS_JA': [('6:00–17:00 (Nov–Feb); 6:00–18:00 (Mar–Oct)', '6:00–17:00（11–2月）；6:00–18:00（3–10月）'),
                 ('11:00–21:00 (last entry 30 min before closing); closed Jan 1–2', '11:00–21:00（最終入場は閉館の30分前）；1月1日–2日休館')],
    'HOURS_ZH': [('6:00–17:00 (Nov–Feb); 6:00–18:00 (Mar–Oct)', '6:00–17:00（11月–2月）；6:00–18:00（3月–10月）'),
                 ('11:00–21:00 (last entry 30 min before closing); closed Jan 1–2', '11:00–21:00（最晚入场为闭馆前30分钟）；1月1日–2日闭馆')],
    'VENUE_JA': [('Yasukuni Shrine, Kudanshita', '靖国神社（九段下）'),
                 ('PARCO MUSEUM TOKYO, Shibuya PARCO 4F', 'PARCO MUSEUM TOKYO（渋谷PARCO 4F）'),
                 ('Fuchu Art Museum, Fuchu', '府中市美術館（府中）'),
                 ('Happo-en, Shirokanedai', '八芳園（白金台）')],
    'VENUE_ZH': [('Yasukuni Shrine, Kudanshita', '靖国神社（九段下）'),
                 ('PARCO MUSEUM TOKYO, Shibuya PARCO 4F', 'PARCO MUSEUM TOKYO（涩谷PARCO 4楼）'),
                 ('Fuchu Art Museum, Fuchu', '府中市美术馆（府中）'),
                 ('Happo-en, Shirokanedai', '八芳园（白金台）')],
}
counts = {m: add_to_map(m, pairs) for m, pairs in fills.items()}
print('map fills:', counts)

# ---- EXT_CREDITS ----
rep('憲政記念館 — House of Representatives — Official leaflet photo";',
    '憲政記念館 — House of Representatives — Official leaflet photo\\n' + '\\n'.join(credits) + '";')

for r in records:
    assert src.count(r['id']) == 4, '%s rows: %d' % (r['id'], src.count(r['id']))
for eid in ('b3-godzilla-rally', 'c32-asakusa-ueno-rally'):
    assert src.count(eid) == 0, eid + ' residual'

open(SRC, 'w', encoding='utf-8').write(src)
open('version.txt', 'w', encoding='utf-8').write(token + '\n')
print('Q439 BUILD OK', token, '| delta bytes:', len(src) - orig_len)
