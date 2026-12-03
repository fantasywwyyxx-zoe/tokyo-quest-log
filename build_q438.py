#!/usr/bin/env python3
"""Q-438: apply the 2026-11-30 daily-refresh findings
(refresh-pending.md §1/§2) via the dev pipeline — the
refresh job's git ops stay blocked pending Zoe's decision.
6 adds: c103-akogishi-sai (photo gate resolved), c384
Otori Shrine Meguro, c385 teamLab Planets, c387 Snow Pine
exhibition, c388 at-home cafe, c389 Constitutional
Memorial Hall. c386 rejected by the refresh run itself
(duplicate of c143) — NOT added; instead c143's url is
swapped to the verified exhibition page.
Dev corrections vs the refresh draft:
- c384 coords: the draft's (35.63167, 139.70667) is the
  Parasite Museum's address; the shrine's official address
  Shimomeguro 3-1-2 is 35.632139, 139.708139 (Wikipedia JA).
- c388 coords: main store is Sotokanda 1-11-4 (Mitsuwa
  Bldg 3-7F), not the Don Quijote branch; pin set to
  35.7003, 139.7713 (r 400 covers the block).
- c385 exp 90 kept: same flagship tier as eg5-borderless.
- New area key "Nagatacho" added to AREA_JA/AREA_ZH and
  to the center district's areas list.
- JA/ZH rows filled in the same build for every new
  hours/price/venue string (Q-437 pattern).
Catalog 656 + 6 = 662."""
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
token = '%s%s-q438-%s' % (PFX, jst.strftime('%Y%m%d-%H%M'), prev)
i = src.find('var BUILD_ID = "')
assert i > 0
j = src.find('"', i + 16)
old_tok = src[i + 16:j]
rep('var BUILD_ID = "%s"' % old_tok, 'var BUILD_ID = "%s"' % token)

# Existing LANG_ZH values for reused lang strings (via the ids that carry them)
def lang_zh_for(eid):
    i = src.find('var LANG_ZH')
    j = src.find('};', i)
    m = re.search('"%s": "((?:[^"\\\\]|\\\\.)*)"' % re.escape(eid), src[i:j])
    assert m, 'LANG_ZH row missing for ' + eid
    return m.group(1)

LANG_ZH = {
    'English exhibition page and leaflet available.': '有英文展览页面和宣传册。',
    'Japanese-only official page.': '官网只有日文。',
    'Outdoor park; no language barrier.': '户外公园，无语言障碍。',
    'English official site available.': '官网有英文版。',
    'Temple grounds; signage mostly Japanese.': lang_zh_for('c101-sengakuji'),
    'Japanese-led museum; tea treasures are visual.': lang_zh_for('eg6-mitsui'),
    'Full English official site; no Japanese needed.': lang_zh_for('eg5-borderless'),
}

def q(s):
    return json.dumps(s, ensure_ascii=False)

records = [
    dict(id='c103-akogishi-sai', slug='c103-akogishi-sai', area='Shinagawa', category='Landmark', free=False,
         start='2026-12-12', end='2026-12-14', evergreen=False, exp=50, price='Adults ¥500',
         hours='7:00–20:00', venue='Sengakuji Temple, Takanawa',
         lang='Temple grounds; signage mostly Japanese.',
         name_en='Ako Gishi Festival (Winter)', name_ja='赤穂義士祭（冬）',
         blurb_en="Three days of incense and drums at the 47 ronin's graves: a gagaku concert in the main hall, the samurai procession arriving on the 14th, and the museum's special showing of Oishi Kuranosuke's sword.",
         blurb_ja='四十七士の墓前に線香を手向ける3日間。本堂での雅楽演奏会、14日の義士行列、記念館の特別展示「大石内蔵助良雄 介錯之刀」。',
         blurb_zh='在四十七义士墓前上香的三天：本堂雅乐演奏会、14日的义士行列、纪念馆特别展出大石内藏助的介错刀。',
         mood=['traditional', 'history'], url='https://sengakuji.or.jp/event/akougishi.html',
         lat=35.6286, lng=139.7406, r=500, x=65.5, y=57.6,
         credit='Sengakuji Temple — Official website photo'),
    dict(id='c384-otori-shrine-meguro', slug='otori-shrine-meguro', area='Meguro', category='Landmark', free=True,
         start=None, end=None, evergreen=True, exp=50, price='Free',
         hours='Grounds open daily', venue='Otori Shrine, Shimomeguro, Meguro',
         lang='Japanese-only official page.',
         name_en='Otori Shrine (Meguro)', name_ja='大鳥神社',
         blurb_en="Meguro's oldest shrine, guarding the district since 806 — its Edo-period Tori-no-Ichi fair still fills the grounds with lucky kumade rakes each November.",
         blurb_ja='目黒区最古の神社。806年創建の鎮守で、江戸から続く酉の市では開運の熊手を求める人で賑わう。',
         blurb_zh='目黑区最古老的神社，创建于806年，江户时代延续至今的酉之市上，开运熊手吸引众多参拜者。',
         mood=['retro', 'city'], url='https://www.ootorijinja.or.jp/',
         lat=35.632139, lng=139.708139, r=300, x=61.7, y=57.0,
         credit='Syced, CC0 (Wikimedia Commons)'),
    dict(id='c385-teamlab-planets', slug='teamlab-planets', area='Toyosu', category='Art', free=False,
         start=None, end=None, evergreen=True, exp=90, price='Adults from ¥3,800 (date-specific, dynamic pricing)',
         hours='8:00–22:00 (last entry 1 hour before closing); closed Dec 3', venue='teamLab Planets TOKYO, Toyosu',
         lang='Full English official site; no Japanese needed.',
         name_en='teamLab Planets TOKYO', name_ja='チームラボプラネッツ TOKYO',
         blurb_en="Walk barefoot through water, flowers and light — teamLab's most physical museum, where koi turn to petals under your feet and live orchids float overhead.",
         blurb_ja='裸足で水の中を歩く、チームラボの体感型ミュージアム。足元で鯉が花びらに変わり、頭上には生きた蘭の花園が広がる。',
         blurb_zh='赤脚走进水面、花海与光影——teamLab最具身体感的美术馆，脚下锦鲤化作花瓣，头顶是活生生的兰花园。',
         mood=['immersive'], url='https://www.teamlab.art/e/planets/',
         lat=35.6491864, lng=139.7915883, r=500, x=71.6, y=54.2,
         credit='teamLab — Official website photo'),
    dict(id='c387-snowpine-four-seasons', slug='snowpine-four-seasons', area='Nihonbashi', category='Art', free=False,
         start='2026-12-12', end='2027-01-30', evergreen=False, exp=50, price='¥1,200',
         hours='10:00–17:00; closed Mondays', venue='Mitsui Memorial Museum, Mitsui Main Building 7F, Nihonbashi-Muromachi',
         lang='Japanese-led museum; tea treasures are visual.',
         name_en='National Treasure: Pine Trees in the Snow and the Four Seasons', name_ja='国宝 雪松図と四季',
         blurb_en="Maruyama Ōkyo's National Treasure snow pines return for the New Year — bare paper standing in for snow, ringed by four seasons of paintings, tea ware and calligraphy.",
         blurb_ja='円山応挙の国宝《雪松図屏風》が歳末に帰ってくる。雪を白い紙の地で表す名品を中心に、四季の絵画・茶道具・書が並ぶ。',
         blurb_zh='圆山应举的国宝《雪松图屏风》岁末回归：以留白表现积雪的名作，配以四季绘画、茶具与书法。',
         mood=['hidden treasure', 'masterpieces'], url='https://mitsui-museum.jp/exhibition/next.html',
         lat=35.68629, lng=139.773, r=400, x=69.4, y=48.1,
         credit='Mitsui Memorial Museum — Official website photo'),
    dict(id='c388-at-home-cafe-akihabara', slug='at-home-cafe-akihabara', area='Akihabara', category='Anime', free=False,
         start=None, end=None, evergreen=True, exp=50, price='Entry charge + menu prices',
         hours='Weekdays 11:00–22:00; weekends & holidays 10:00–22:00', venue='at-home cafe Akihabara Main Store',
         lang='English official site available.',
         name_en='at-home cafe (Maid Cafe) Akihabara Main Store', name_ja='あっとほぉーむカフェ 秋葉原本店',
         blurb_en="The original maid cafe, pouring 'moe' since 2004: omelette art drawn at your table, live mini-performances and photo keepsakes across the Main Store's floors.",
         blurb_ja='2004年創業、メイドカフェの元祖。目の前で描くオムライスのお絵描き、ミニライブ、記念撮影。本店の各フロアで“お帰りなさい”が出迎える。',
         blurb_zh='2004年创立的女仆咖啡元祖：现场绘制蛋包饭、迷你演出与纪念合影，在本店各楼层迎接你的“欢迎回家”。',
         mood=['pop', 'immersive'], url='https://www.cafe-athome.com/',
         lat=35.7003, lng=139.7713, r=400, x=69.2, y=45.8,
         credit='at-home cafe — Official website photo'),
    dict(id='c389-constitutional-memorial-hall', slug='constitutional-memorial-hall', area='Nagatacho', category='Landmark', free=True,
         start=None, end=None, evergreen=True, exp=50, price='Free',
         hours='9:30–17:00; closed last day of each month', venue='Constitutional Memorial Hall, Nagatacho',
         lang='Japanese-only official page.',
         name_en='Constitutional Memorial Hall', name_ja='憲政記念館',
         blurb_en="In a temporary home beside the National Diet, this free hall traces Japan's parliamentary history with portraits, documents and exhibits on the founders of the Diet system.",
         blurb_ja='国会議事堂のそばにある無料の記念館（現在は仮施設で公開中）。歴代首相の肖像や資料で日本の議会政治の歩みを紹介する。',
         blurb_zh='位于国会议事堂旁的免费纪念馆（现为临时馆舍），以历代首相肖像和史料讲述日本议会政治的历程。',
         mood=['grand', 'retrospective'], url='https://www.shugiin.go.jp/internet/itdb_annai.nsf/html/statics/kensei/raikan.htm',
         lat=35.6778, lng=139.7447, r=400, x=66.0, y=49.5,
         credit='House of Representatives — Official leaflet photo'),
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

# EVENTS: insert before eg2-kasai (c383's row ends with },)
anchor = '\n        {"id":"eg2-kasai"'
assert src.count(anchor) == 1
src = src.replace(anchor, '\n        ' + ',\n        '.join(rows) + ',' + anchor)
# VENUES: insert after c383's row
vanchor = '"c383-joyful-minowa": { lat: 35.7322, lng: 139.7978, r: 500 },'
rep(vanchor, vanchor + '\n        ' + ',\n        '.join(vens) + ',')
# BLURB_ZH: after c383's line
i = src.find('"c383-joyful-minowa": "都电终点')
assert i > 0
j = src.find('\n', i)
src = src[:j] + '\n        ' + ',\n        '.join(bzs) + ',' + src[j:]
# LANG_ZH: after c383's line
rep('        "c383-joyful-minowa": "官网有英文版。",',
    '        "c383-joyful-minowa": "官网有英文版。",\n        ' + ',\n        '.join(lzs) + ',')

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
    'HOURS_JA': [('7:00–20:00', '7:00–20:00'),
                 ('8:00–22:00 (last entry 1 hour before closing); closed Dec 3', '8:00–22:00（最終入場は閉館の1時間前）；12月3日休館'),
                 ('Weekdays 11:00–22:00; weekends & holidays 10:00–22:00', '平日 11:00–22:00；土日祝 10:00–22:00'),
                 ('9:30–17:00; closed last day of each month', '9:30–17:00；毎月末日休館')],
    'HOURS_ZH': [('7:00–20:00', '7:00–20:00'),
                 ('8:00–22:00 (last entry 1 hour before closing); closed Dec 3', '8:00–22:00（最晚入场为闭馆前1小时）；12月3日闭馆'),
                 ('Weekdays 11:00–22:00; weekends & holidays 10:00–22:00', '平日 11:00–22:00；周末及节假日 10:00–22:00'),
                 ('9:30–17:00; closed last day of each month', '9:30–17:00；每月最后一天闭馆')],
    'PRICE_JA': [('Entry charge + menu prices', '入場料＋メニュー料金')],
    'PRICE_ZH': [('Entry charge + menu prices', '入场费＋菜单价格')],
    'VENUE_JA': [('Otori Shrine, Shimomeguro, Meguro', '大鳥神社（下目黒）'),
                 ('teamLab Planets TOKYO, Toyosu', 'チームラボプラネッツ TOKYO（豊洲）'),
                 ('at-home cafe Akihabara Main Store', 'あっとほぉーむカフェ 秋葉原本店'),
                 ('Constitutional Memorial Hall, Nagatacho', '憲政記念館（永田町）')],
    'VENUE_ZH': [('Otori Shrine, Shimomeguro, Meguro', '大鸟神社（下目黑）'),
                 ('teamLab Planets TOKYO, Toyosu', 'teamLab Planets TOKYO（丰洲）'),
                 ('at-home cafe Akihabara Main Store', 'at-home cafe 秋叶原本店'),
                 ('Constitutional Memorial Hall, Nagatacho', '宪政纪念馆（永田町）')],
    'AREA_JA': [('Nagatacho', '永田町')],
    'AREA_ZH': [('Nagatacho', '永田町')],
}
counts = {m: add_to_map(m, pairs) for m, pairs in fills.items()}
print('map fills:', counts)

# ---- Nagatacho into the center district's areas ----
di = src.find('var DISTRICTS')
assert di > 0
dj = src.find('];', di)
dblock = src[di:dj]
ci = dblock.find('"center"')
assert ci > 0
ai = dblock.find('areas', ci)
bi = dblock.find('[', ai)
ei = dblock.find(']', bi)
areas = dblock[bi + 1:ei]
assert '"Nagatacho"' not in areas
src = src[:di + bi + 1] + '"Nagatacho", ' + src[di + bi + 1:]

# ---- c143 url swap to the verified exhibition page ----
rep('"url":"https://www.suntory.co.jp/sma/"', '"url":"https://www.suntory.com/sma/exhibition/2026_4/"')

# ---- EXT_CREDITS ----
rep('ジョイフル三の輪商店街 — Wikimedia Commons";',
    'ジョイフル三の輪商店街 — Wikimedia Commons\\n' + '\\n'.join(credits) + '";')

for r in records:
    # id appears in EVENTS id + VENUES + BLURB_ZH + LANG_ZH (4x),
    # plus the img filename when slug == id (c103 only)
    exp = 5 if r['slug'] == r['id'] else 4
    assert src.count(r['id']) == exp, '%s rows: %d' % (r['id'], src.count(r['id']))
assert src.count('"Nagatacho"') >= 3  # AREA_JA + AREA_ZH + DISTRICTS

open(SRC, 'w', encoding='utf-8').write(src)
open('version.txt', 'w', encoding='utf-8').write(token + '\n')
print('Q438 BUILD OK', token, '| delta bytes:', len(src) - orig_len)
