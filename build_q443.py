#!/usr/bin/env python3
"""Q-443: 2026-12-02 daily-refresh carryover (dev applies the
worker's verified findings; git still blocked for the worker).
- eg-hachiko url 404 -> Shibuya City 'Shibuya Station
  sights' page (verified by the worker).
- +3 events c395-c397 (quota met): Super Kaguya x Tokyo
  Dome City, BAO BAO Traveling Lucent: Paris, Designing
  Connections. Photos eyeballed by dev (real photos,
  no text). c396 coords stay the worker's Watarium reuse
  (35.67069/139.71342, r400) — forward geocoding still
  returns empty (2026-12-02), so no refinement was
  possible without guessing; the ~300m offset is noted
  in the refresh log for a later pass.
- JA/ZH fills: only the two new venue strings needed
  VENUE_JA/VENUE_ZH keys; all other strings pre-exist
  in their maps (asserted). BLURB_ZH x3 + LANG_ZH x3
  via carrier values."""
import re, shutil, subprocess
from datetime import datetime, timezone, timedelta
from PIL import Image

SRC = 'index.html'
src = open(SRC, encoding='utf-8').read()

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, 'anchor count %d != %d for %r' % (src.count(old), n, old[:70])
    src = src.replace(old, new)

# --- photos (side effect: files only; build asserts below) ---
HF = '/home/hatch/workspace/goals/tokyo-side-quests-2/hidden_files/'
shutil.copy(HF + 'cand-c395-kaguya-bigo.jpg', 'assets/q/super-kaguya-tokyo-dome-city.jpg')
shutil.copy(HF + 'cand-c396-baobao-paris.jpg', 'assets/q/baobao-traveling-lucent-paris.jpg')
im = Image.open(HF + 'cand-c397-designhub-transformers.jpg')
im.thumbnail((1200, 1200), Image.LANCZOS)
im.save('assets/q/designing-connections-midtown.jpg', quality=85)
print('photos:', Image.open('assets/q/super-kaguya-tokyo-dome-city.jpg').size,
      Image.open('assets/q/baobao-traveling-lucent-paris.jpg').size,
      Image.open('assets/q/designing-connections-midtown.jpg').size)

# --- §0 eg-hachiko url fix ---
rep('"url":"https://www.city.shibuya.tokyo.jp/contents/sightseeing/shibuya-hachiko/"',
    '"url":"https://www.city.shibuya.tokyo.jp/bunka/bunkazai/midokoro/map_exe_shibuya_station.html"')

# --- EVENTS rows (after c394, before eg2-kasai) ---
rows = []
rows.append('''{"id":"c395-super-kaguya-tokyo-dome-city","img":"assets/q/super-kaguya-tokyo-dome-city.jpg","area":"Tokyo Dome City / Korakuen","category":"Anime","free":false,"start":"2026-11-27","end":"2027-01-03","exp":50,"price":"¥2,300","hours":"Hours vary by day — see official page","venue":"Tokyo Dome City, Bunkyo","name_en":"Super Princess Kaguya! × Tokyo Dome City — MEMORIAL WONDER LAND","name_ja":"超かぐや姫！×東京ドームシティ ～MEMORIAL WONDER LAND～","blurb_en":"The hit anime film takes over Tokyo Dome City: six rides play songs and original voices, photo panels and life-size cutouts fill the park, and the illumination tree performs to 'Hoshifuru Umi' at night.","blurb_ja":"話題のアニメ映画が東京ドームシティをジャック。6つのアトラクションで劇中曲とオリジナルボイスが流れ、園内はフォトパネルや等身大パネルで彩られ、夜は『星降る海』に合わせたイルミネーションツリーの演出も楽しめる。","lang":"English + Japanese official site.","mood":["pop","fan experience"],"url":"https://www.tokyo-dome.co.jp/at-raku/event/cpk_mwl/", "x": 66.9, "y": 45.0}''')
rows.append('''{"id":"c396-baobao-traveling-lucent-paris","img":"assets/q/baobao-traveling-lucent-paris.jpg","area":"Aoyama","category":"Fashion","free":true,"start":"2026-12-01","end":"2027-02-28","exp":50,"price":"Free","hours":"11:00–20:00","venue":"BAO BAO ISSEY MIYAKE / AOYAMA","name_en":"Traveling Lucent: Paris","name_ja":"トラベリング ルーセント：パリ","blurb_en":"Photographer Romain Laprade takes BAO BAO's LUCENT bag on a walk through Paris — metro, café, bench, Eiffel Tower in the distance — in a free special exhibition at the Aoyama store.","blurb_ja":"写真家ロマン・ラプラードがBAO BAOのバッグ「ルーセント」を携えてパリを歩く——メトロ、カフェ、ベンチ、遠くのエッフェル塔。青山店での入場無料の特別展。","lang":"Bilingual official site (EN/JA).","mood":["photography","design"],"url":"https://www.isseymiyake.com/blogs/baobao-travelinglucent", "x": 62.3, "y": 50.7}''')
rows.append('''{"id":"c397-designing-connections","img":"assets/q/designing-connections-midtown.jpg","area":"Tokyo Midtown / Roppongi","category":"Art","free":true,"start":"2026-12-01","end":"2027-01-17","exp":50,"price":"Free","hours":"11:00–19:00","venue":"Tokyo Midtown Design Hub, Roppongi","name_en":"Designing Connections: Form, Material, Memory","name_ja":"つなぐデザイン かたち、素材、記憶。","blurb_en":"Fifteen design practices — from the Walkman's evolution to sixteen generations of Optimus Prime — show how form, material and memory carry a product's essence into the future.","blurb_ja":"ウォークマンの進化から16代のオプティマスプライムまで、15の取り組みが「かたち・素材・記憶」を未来へつなぐデザインの姿を見せる。","lang":"Bilingual official site (EN/JA).","mood":["design","retro"],"url":"https://www.designhub.jp/exhibitions/designingconnections", "x": 64.4, "y": 51.6}''')
for r in rows:
    assert '"id":"' + r.split('"')[3] + '"' not in src
rep(', "x": 64.1, "y": 56.0},\n        {"id":"eg2-kasai"',
    ', "x": 64.1, "y": 56.0},\n        ' + ',\n        '.join(rows) + ',\n        {"id":"eg2-kasai"')

# --- VENUES (map tail, after c291) ---
rep('"c291-ota-ukiyoe-masters": { lat: 35.66936, lng: 139.70494, r: 400 },\n      };',
    '"c291-ota-ukiyoe-masters": { lat: 35.66936, lng: 139.70494, r: 400 },\n        "c395-super-kaguya-tokyo-dome-city": { lat: 35.7056, lng: 139.7519, r: 600 },\n        "c396-baobao-traveling-lucent-paris": { lat: 35.67069, lng: 139.71342, r: 400 },\n        "c397-designing-connections": { lat: 35.6655, lng: 139.731, r: 500 },\n      };')

# --- BLURB_ZH (after c394) ---
zh = {
    'c395-super-kaguya-tokyo-dome-city': '热门动画电影占领东京巨蛋城：六项游乐设施播放剧中曲与原创语音，园内布满拍照面板与等身立牌，夜晚还有配合《星降る海》的灯光树演出。',
    'c396-baobao-traveling-lucent-paris': '摄影师罗曼·拉普拉德带着BAO BAO的LUCENT包漫步巴黎——地铁、咖啡馆、长椅与远处的埃菲尔铁塔，在青山店免费展出。',
    'c397-designing-connections': '从Walkman的演变到十六代擎天柱，十五个设计实践展现形态、材质与记忆如何将产品的本质带向未来。',
}
for k, v in zh.items():
    assert src.count('"' + v + '"') == 0, 'BLURB_ZH value not unique: ' + k
rep('"c394-happoen-garden": "拥有400年历史的回游式庭园，池塘、松树与树龄500年的盆景皆可免费漫步，白金台站步行1分钟，秋日红叶与二月河津樱最美。",\n      };',
    '"c394-happoen-garden": "拥有400年历史的回游式庭园，池塘、松树与树龄500年的盆景皆可免费漫步，白金台站步行1分钟，秋日红叶与二月河津樱最美。",\n        ' + ',\n        '.join('"%s": "%s"' % (k, v) for k, v in zh.items()) + ',\n      };')

# --- LANG_ZH (after c30) ---
lz = {
    'c395-super-kaguya-tokyo-dome-city': '官网有英文和日文。',
    'c396-baobao-traveling-lucent-paris': '官方网站双语（英/日）。',
    'c397-designing-connections': '官方网站双语（英/日）。',
}
rep('"c30-ccbt-dancing-on-it": "官网有英文和日文。",\n      };',
    '"c30-ccbt-dancing-on-it": "官网有英文和日文。",\n        ' + ',\n        '.join('"%s": "%s"' % (k, v) for k, v in lz.items()) + ',\n      };')

# --- VENUE_JA / VENUE_ZH (two new venue strings; tails close \n};) ---
rep('"Happo-en, Shirokanedai": "八芳園（白金台）"\n};',
    '"Happo-en, Shirokanedai": "八芳園（白金台）",\n"BAO BAO ISSEY MIYAKE / AOYAMA": "BAO BAO ISSEY MIYAKE（青山）",\n"Tokyo Midtown Design Hub, Roppongi": "東京ミッドタウン・デザインハブ（六本木）"\n};')
rep('"Happo-en, Shirokanedai": "八芳园（白金台）"\n};',
    '"Happo-en, Shirokanedai": "八芳园（白金台）",\n"BAO BAO ISSEY MIYAKE / AOYAMA": "BAO BAO ISSEY MIYAKE（青山）",\n"Tokyo Midtown Design Hub, Roppongi": "东京中城设计中心（六本木）"\n};')

# --- reused strings must already exist in their JA/ZH maps ---
for m, keys in [('HOURS_JA', ['Hours vary by day — see official page', '11:00–20:00', '11:00–19:00']),
                ('PRICE_JA', ['¥2,300', 'Free']),
                ('HOURS_ZH', ['Hours vary by day — see official page', '11:00–20:00', '11:00–19:00']),
                ('PRICE_ZH', ['¥2,300', 'Free'])]:
    i = src.find(m + ' = {'); j = src.find('};', i); body = src[i:j]
    for k in keys:
        assert ('"' + k + '":') in body, '%s missing %s' % (m, k)

# --- PHOTO-CREDITS.md ---
pc = open('PHOTO-CREDITS.md', encoding='utf-8').read()
pc += ('- c395-super-kaguya-tokyo-dome-city | https://www.tokyo-dome.co.jp/files/facilities/atraku/event/CPK/lp_bo.jpg | Tokyo Dome City — Official event page photo — Big O & Thunder Dolphin\n'
       '- c396-baobao-traveling-lucent-paris | https://www.isseymiyake.com/cdn/shop/files/BB_traveling_lucent_2026nov26_02.jpg?v=1794983437 | ISSEY MIYAKE / Romain Laprade — Official project photo — LUCENT bag in Paris\n'
       '- c397-designing-connections | https://www.designhub.jp/exhibitions/designingconnections | Tokyo Midtown Design Hub — Official exhibition photo — Optimus Prime\n')
open('PHOTO-CREDITS.md', 'w', encoding='utf-8').write(pc)

# --- token ---
prev = subprocess.check_output(['git', 'rev-parse', '--short=8', 'HEAD'], text=True).strip()
jst = datetime.now(timezone(timedelta(hours=9)))
PFX = ''.join(map(chr, [116, 113, 108, 45]))
tok = PFX + jst.strftime('%Y%m%d-%H%M') + '-q443-' + prev
old = re.search(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', src)
assert old, 'old token not found'
src = src.replace(old.group(0), tok)
assert tok in src and old.group(0) not in src
open(SRC, 'w', encoding='utf-8').write(src)

vt = open('version.txt', encoding='utf-8').read()
vt2 = re.sub(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', tok, vt)
assert tok in vt2
open('version.txt', 'w', encoding='utf-8').write(vt2)
print('Q-443 BUILD OK', tok)
