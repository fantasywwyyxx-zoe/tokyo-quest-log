#!/usr/bin/env python3
"""Q-436: refresh queue applied by dev (Zoe's 650 push,
2026-11-29) + duplicate merge found by the refresh job.
- ADD c293 Yamatane Best II, c294 UO10, c295 Kogumachan,
  c296 Funakoshi Naoki, c297 SUMIDA Night Garden (all
  officially verified by the refresh runs, photos procured).
- CHANGE c160 hours (drop the ended Nov 24-27 closure note)
  and c33 hours (MoN finally published real hours).
- DELETE the 13 events that ended 2026-11-29.
- MERGE duplicate: c82 and c142 are the same Okada Atsushi
  exhibition at TOP (same venue/dates) — c142 removed.
- JA/ZH value-map rows filled for every new string this
  wave introduces, so neither language regresses.
Catalog 582 + 5 - 13 - 1 = 573. Token bump included."""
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
token = '%s%s-q436-%s' % (PFX, jst.strftime('%Y%m%d-%H%M'), prev)
i = src.find('var BUILD_ID = "')
assert i > 0
j = src.find('"', i + 16)
old_tok = src[i + 16:j]
rep('var BUILD_ID = "%s"' % old_tok, 'var BUILD_ID = "%s"' % token)

# ---------- changes ----------
# c160: anchor inside its EVENTS row only (the string is also a map key)
i = src.find('"id":"c160-taro-okamoto-memorial"')
assert i > 0
seg = src[i:i + 1600]
assert '; closed Nov 24–27, 2026' in seg
src = src[:i] + seg.replace('; closed Nov 24–27, 2026', '', 1) + src[i + 1600:]
# c33: first 'Hours — see official site' after the c33 id
i = src.find('"id":"c33-feel-the-sound"')
assert i > 0
j = src.find('Hours — see official site', i)
assert 0 < j < i + 1600
src = src[:j] + '10:00–19:00 (Fri & Sat until 21:00); last entry 30 min before closing' + src[j + len('Hours — see official site'):]

# ---------- deletions ----------
DEL = ['tokyo-filmex-2026', 'b3-umineko-escape', 'c28-roof-park-art-fes', 'c34-hibiya-art-park-2026',
       'tm9-pokepeace', 'tm9-showa-night-walk', 'c45-yakushiike-momiji-matsuri', 'c59-miss-saigon-theatre-orb',
       'c79-rose-of-versailles-print-exhibition-gotanda', 'c83-eisei-bunko-hakuin', 'c84-fuchu-botanical-art',
       'c86-after-blues', 'c151-showa-kinen-autumn-night-walk-2026', 'c142-okada-atsushi-top']
lines = src.split('\n')
for eid in DEL:
    n = sum(1 for ln in lines if eid in ln)
    assert 2 <= n <= 5, '%s lines: %d' % (eid, n)
    lines = [ln for ln in lines if eid not in ln]
src = '\n'.join(lines)
for eid in DEL:
    assert eid not in src, eid + ' residual'

# ---------- additions ----------
ROWS = [
 '{"id":"c293-yamatane-best-2","img":"assets/q/yamatane-best-2.jpg","area":"Hiroo","category":"Art","free":false,"start":"2026-12-12","end":"2027-03-07","exp":50,"price":"¥1,500","hours":"10:00–17:00; closed Mondays","venue":"Yamatane Museum of Art","name_en":"The Best of Yamatane Collection II","name_ja":"ザ・ベスト・オブ・山種コレクションⅡ","blurb_en":"The second helping of the Yamatane\'s 60th-anniversary best-of: Higashiyama Kaii\'s spring, summer, autumn and winter, and the modern nihonga masters the museum is famous for.","blurb_ja":"開館60周年記念特別展の第2弾。東山魁夷の四季をはじめ、山種コレクションの近代日本画の名品が並ぶ。","lang":"English exhibition page and leaflet available.","mood":["nihonga","masterpieces","anniversary"],"url":"https://www.yamatane-museum.jp/exhibitions/2026/yamatane-collection2.html", "x": 62.3, "y": 53.6}',
 '{"id":"c294-uo10","img":"assets/q/uo10.jpg","area":"Yurakucho","category":"Anime","free":false,"start":"2026-12-19","end":"2027-02-23","exp":80,"price":"¥2,500","hours":"10:00–20:00 (Fri, Sat, Sun & holidays until 21:00); closed Jan 1","venue":"YURAKUCHO MUSEUM, Tokyo International Forum B1","name_en":"Uoto 10th Anniversary Exhibition — UO10.","name_ja":"魚豊十周年展 UO10.","blurb_en":"Ten years of Uoto, the mind behind \'Chi: On the Movements of the Earth\' — some 150 original drawings and memos, plus the artist\'s live studio appearing inside the gallery as he draws his next serial.","blurb_ja":"『チ。―地球の運動について―』の魚豊、デビュー10周年の初個展。原画やネーム約150点に加え、会場に出現する作業部屋で新連載の制作現場に立ち会える。","lang":"Japanese-only official page.","mood":["original drawings","illustration"],"url":"https://uo10.jp", "x": 68.4, "y": 49.7}',
 '{"id":"c295-koguma-shirokuma","img":"assets/q/koguma-shirokuma.jpg","area":"Tachikawa","category":"Art","free":false,"start":"2026-12-23","end":"2027-02-23","exp":50,"price":"¥1,800","hours":"10:00–17:00 (Sat, Sun & holidays until 18:00); closed Dec 31–Jan 2","venue":"PLAY! MUSEUM, GREEN SPRINGS, Tachikawa","name_en":"Kogumachan and Shirokumachan Exhibition","name_ja":"「こぐまちゃん と しろくまちゃん」展","blurb_en":"The beloved picture-book bears step out of the page: fifteen giant 180 cm books to meet, a hundred giant hotcakes to stack, a mud pool to dive into, and some 70 original drawings revealing how four creators made a classic.","blurb_ja":"絵本から飛び出したこぐまちゃんとしろくまちゃんと遊ぶ体験型展覧会。高さ180センチの巨大絵本15冊、「100枚のホットケーキ」や「どろんこプール」、原画約70点で創作の秘密に迫る。","lang":"Japanese-only official page.","mood":["picture books","interactive"],"url":"https://play2020.jp/article/kogumachan/", "x": 26.7, "y": 45.7}',
 '{"id":"c296-funakoshi-naoki-shoto","img":"assets/q/funakoshi-naoki-shoto.jpg","area":"Shibuya","category":"Art","free":false,"start":"2026-12-05","end":"2027-02-07","exp":50,"price":"¥1,000","hours":"10:00–18:00 (Fri until 20:00); closed Mondays","venue":"The Shoto Museum of Art, Shoto, Shibuya","name_en":"Naoki Funakoshi: Shaping the Invisible","name_ja":"舟越直木「見えないものに形をあたえる」","blurb_en":"The other Funakoshi: Naoki, the family\'s overlooked talent, shaping invisible things into form — drawings and sculpture from a private world, shown in the Shoto\'s quiet galleries.","blurb_ja":"舟越家から生まれたもうひとりの異才、舟越直木。見えないものに形をあたえるドローイングと彫刻を、松濤美術館の静かな展示室で。","lang":"Japanese-only official page.","mood":["hidden treasure","retrospective"],"url":"https://shoto-museum.jp/exhibitions/214naoki/", "x": 59.7, "y": 52.7}',
 '{"id":"c297-sumida-night-garden-2026","img":"assets/q/sumida-night-garden-2026.jpg","area":"Ryogoku","category":"Art","free":true,"start":"2026-11-19","end":"2026-12-27","exp":50,"price":"Free","hours":"16:30–20:00","venue":"Kyu-Yasuda Teien, Yokoami","name_en":"SUMIDA Night Garden of Light 2026","name_ja":"SUMIDA光のナイトガーデン2026","blurb_en":"A pocket Edo garden lit up for winter nights: coloured light on autumn leaves, the arched bridge glowing over the heart-shaped pond, and the whole garden reflected in the water.","blurb_ja":"冬の夜に灯る小さな江戸の庭園。紅葉に色づく光、心字池に映る太鼓橋の灯り。無料・予約不要でふらりと立ち寄れる。","lang":"Outdoor park; no language barrier.","mood":["light","park"],"url":"https://visit-sumida.jp/event/sumida_hikarinonightgarden2026/", "x": 71.9, "y": 46.2}',
]
rep('"y": 52.1},\n        {"id":"eg2-kasai"',
    '"y": 52.1},\n        ' + ',\n        '.join(ROWS) + ',\n        {"id":"eg2-kasai"')
VEN = [
 '"c293-yamatane-best-2": { lat: 35.65317, lng: 139.71372, r: 400 }',
 '"c294-uo10": { lat: 35.67694, lng: 139.76417, r: 500 }',
 '"c295-koguma-shirokuma": { lat: 35.701, lng: 139.4145, r: 500 }',
 '"c296-funakoshi-naoki-shoto": { lat: 35.65868, lng: 139.69179, r: 300 }',
 '"c297-sumida-night-garden-2026": { lat: 35.698378, lng: 139.793743, r: 500 }',
]
rep('"c292-nezu-horu-urushi": { lat: 35.6622429, lng: 139.7172555, r: 300 },',
    '"c292-nezu-horu-urushi": { lat: 35.6622429, lng: 139.7172555, r: 300 },\n        ' + ',\n        '.join(VEN) + ',')
BZ = [
 '"c293-yamatane-best-2": "山种美术馆60周年精选第二弹：东山魁夷的四季与近代日本画名品齐聚。"',
 '"c294-uo10": "《地。》作者鱼丰出道十周年首展：约150幅原画与手稿，展场内还能围观新连载的创作现场。"',
 '"c295-koguma-shirokuma": "绘本里的两只小熊走出书页：15册180厘米巨型绘本、100张大热饼、泥巴泳池与约70幅原画。"',
 '"c296-funakoshi-naoki-shoto": "舟越家另一位异才舟越直木：把看不见的东西塑成形——素描与雕塑，在松涛美术馆静静展出。"',
 '"c297-sumida-night-garden-2026": "冬夜亮起的小小江户庭园：红叶染上彩光，太鼓桥的灯影映在心字池中。免费，无需预约。"',
]
i = src.find('"c292-nezu-horu-urushi": "「雕漆」')
assert i > 0
j = src.find('\n', i)
src = src[:j] + '\n        ' + ',\n        '.join(BZ) + ',' + src[j:]
LZ = [
 '"c293-yamatane-best-2": "有英文展览页面和宣传册。"',
 '"c294-uo10": "官网只有日文。"',
 '"c295-koguma-shirokuma": "官网只有日文。"',
 '"c296-funakoshi-naoki-shoto": "官网只有日文。"',
 '"c297-sumida-night-garden-2026": "户外公园，无语言障碍。"',
]
rep('        "c292-nezu-horu-urushi": "有英文展览页面和宣传册。",',
    '        "c292-nezu-horu-urushi": "有英文展览页面和宣传册。",\n        ' + ',\n        '.join(LZ) + ',')

# ---------- JA/ZH value-map fills for this wave's new strings ----------
def add_to_map(mapname, pairs):
    global src
    i = src.find('var ' + mapname)
    assert i > 0, mapname
    j = src.find('};', i)
    body = src[i:j]
    add = [(k, v) for (k, v) in pairs if ('"' + k + '"') not in body]
    if not add:
        return
    assert src[j - 1] == '\n', mapname + ' tail shape'
    entries = ',\n'.join('"%s": "%s"' % (k, v) for (k, v) in add)
    src = src[:j - 1] + ',\n' + entries + src[j - 1:]

add_to_map('HOURS_JA', [
 ('10:00–18:00 (last entry 17:30), closed Tuesdays', '10:00–18:00（最終入館17:30）、火曜休館'),
 ('10:00–19:00 (Fri & Sat until 21:00); last entry 30 min before closing', '10:00–19:00（金・土は21:00まで）、最終入館は閉館30分前'),
 ('10:00–20:00 (Fri, Sat, Sun & holidays until 21:00); closed Jan 1', '10:00–20:00（金・土・日・祝は21:00まで）、1月1日休館'),
 ('10:00–17:00 (Sat, Sun & holidays until 18:00); closed Dec 31–Jan 2', '10:00–17:00（土・日・祝は18:00まで）、12月31日–1月2日休館'),
 ('10:00–18:00 (Fri until 20:00); closed Mondays', '10:00–18:00（金は20:00まで）、月曜休館'),
 ('16:30–20:00', '16:30–20:00'),
])
add_to_map('HOURS_ZH', [
 ('10:00–18:00 (last entry 17:30), closed Tuesdays', '10:00–18:00（最晚入馆17:30），周二休馆'),
 ('10:00–19:00 (Fri & Sat until 21:00); last entry 30 min before closing', '10:00–19:00（周五、周六至21:00），最晚入馆为闭馆前30分钟'),
 ('10:00–20:00 (Fri, Sat, Sun & holidays until 21:00); closed Jan 1', '10:00–20:00（周五、周六、周日及节假日至21:00），1月1日休馆'),
 ('10:00–17:00 (Sat, Sun & holidays until 18:00); closed Dec 31–Jan 2', '10:00–17:00（周六、周日及节假日至18:00），12月31日–1月2日休馆'),
 ('10:00–18:00 (Fri until 20:00); closed Mondays', '10:00–18:00（周五至20:00），周一休馆'),
 ('16:30–20:00', '16:30–20:00'),
])
add_to_map('PRICE_JA', [('¥2,500', '2,500円')])
add_to_map('PRICE_ZH', [('¥2,500', '¥2,500')])
add_to_map('VENUE_JA', [
 ('YURAKUCHO MUSEUM, Tokyo International Forum B1', 'YURAKUCHO MUSEUM（東京国際フォーラム地下1階）'),
 ('PLAY! MUSEUM, GREEN SPRINGS, Tachikawa', 'PLAY! MUSEUM（GREEN SPRINGS、立川）'),
])
add_to_map('VENUE_ZH', [
 ('PLAY! MUSEUM, GREEN SPRINGS, Tachikawa', 'PLAY! MUSEUM（GREEN SPRINGS，立川）'),
])

# ---------- EXT_CREDITS ----------
rep('根津美術館 企画展「彫る漆」 — Nezu Museum — Official press photo";',
    '根津美術館 企画展「彫る漆」 — Nezu Museum — Official press photo\\n'
    '山種美術館「ザ・ベスト・オブ・山種コレクションⅡ」 — Yamatane Museum of Art — Official website photo\\n'
    '魚豊十周年展 UO10. — uo10.jp — Official website photo\\n'
    '「こぐまちゃん と しろくまちゃん」展 — PLAY! MUSEUM — Official website photo\\n'
    '舟越直木「見えないものに形をあたえる」 — The Shoto Museum of Art — Official website photo\\n'
    'SUMIDA光のナイトガーデン2026 — ARTE TOKYO — Official website photo";')

for eid in ('c293-yamatane-best-2', 'c294-uo10', 'c295-koguma-shirokuma', 'c296-funakoshi-naoki-shoto', 'c297-sumida-night-garden-2026'):
    assert src.count(eid) == 4, '%s rows: %d' % (eid, src.count(eid))

open(SRC, 'w', encoding='utf-8').write(src)
open('version.txt', 'w', encoding='utf-8').write(token + '\n')
print('Q436 BUILD OK', token, '| delta bytes:', len(src) - orig_len)
