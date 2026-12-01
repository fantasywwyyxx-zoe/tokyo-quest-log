#!/usr/bin/env python3
"""Q-441: UI audit fixes F1-F6 (Zoe approved 2026-12-01).
F1 undo link markup -> .detail-actions. F2 hint pill
threshold 60 + in-flow anchor. F3 cleared-line order 1.
F4 loc chip top 74px. F5 save UX (labelled pill FAB,
save toast x3 sites, feed save 40px, list-row save
button, FAB visible on cleared). F6 stateBadgeOnly ''."""
import re, subprocess
from datetime import datetime, timezone, timedelta

SRC = 'index.html'
src = open(SRC, encoding='utf-8').read()

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, 'anchor count %d != %d for %r' % (src.count(old), n, old[:70])
    src = src.replace(old, new)

# F1: move #btnUndo into .detail-actions, after #btnBack
undo_markup = '<button class="undo-link" id="btnUndo" type="button" hidden></button>'
rep(undo_markup, '')
back_markup = '<button class="rpg-btn btn-back wide" id="btnBack" type="button"></button>'
rep(back_markup, back_markup + '\n          ' + undo_markup)

# F6: header state pill retired (button carries the state)
rep("""if (isCleared(e.id)) return '<span class="state-badge cleared">' + L().clearedBtn + "</span>";""",
    """if (isCleared(e.id)) return ""; /* Q-441 F6: no duplicate state pill */""")

# F5e: save FAB stays visible on cleared details
rep('svEl.hidden = clr;', 'svEl.hidden = false; /* Q-441 F5e */')

# F5a: refreshDetailButtons paints icon + label
rep('svEl.innerHTML = ICONS.bookmark;',
    """svEl.innerHTML = ICONS.bookmark + '<span class="save-fab-txt">' + esc(svd ? t.mineSavedDone : t.mineSave) + '</span>';""")

# F5a: openDetail builds the FAB with a label too
i = src.find('id="btnSaveFab"')
assert i > 0
j = src.find('ICONS.bookmark', i)
assert j > 0
src = src[:j + len('ICONS.bookmark')] + " + '<span class=\"save-fab-txt\">' + esc(t.mineSave) + '</span>'" + src[j + len('ICONS.bookmark'):]

# F5b: toast on every completed save (middle dot via chr)
DOT = ' ' + chr(0xB7) + ' '
rep('if (i === -1) { state.saved.push(id); state.lists[0].items.push(id); sfx("accept"); }',
    'if (i === -1) { state.saved.push(id); state.lists[0].items.push(id); sfx("accept"); showCoinMsg(L().mineSavedDone + "' + DOT + '" + listName(state.lists[0]), 1800); }')
rep('save(); sfx("accept"); syncMineBadge();\n        closeListPick(); renderMine(); renderHome();',
    'save(); sfx("accept"); syncMineBadge();\n        var _tl441 = state.lists.filter(function (l) { return l.id === targetId; })[0]; if (_tl441) showCoinMsg(L().mineSavedDone + "' + DOT + '" + listName(_tl441), 1800);\n        closeListPick(); renderMine(); renderHome();')
rep('nl.items.push(qid);',
    'nl.items.push(qid); showCoinMsg(L().mineSavedDone + "' + DOT + '" + name, 1800);')

# F5d: save button on browse list rows. The row builder's
# JS literals use backslash-quote escapes in the file
# bytes; build the segment via chr(92) so no escaping
# layer can mangle it.
Q = "'"
j = src.find('<button type="button" class="ms-open">')
assert j > 0 and src.count('<button type="button" class="ms-open">') == 1
assert src[j - 2:j] == ' ' + Q, 'ms-open literal opening not found'
seg = (Q + '<button type="button" class="ms-save' + Q + ' + (isSaved(e.id) ? " is-on" : "") + '
       + Q + '" data-ms-save="' + Q + ' + e.id + ' + Q + '" aria-label="' + Q
       + ' + esc(L().mineSave) + ' + Q + '">' + Q + ' + ICONS.bookmark + ' + Q
       + '</button>' + Q + ' +\n          ')
src = src[:j - 1] + seg + src[j - 1:]
# delegated save handler, registered BEFORE the row-open one
rep('document.getElementById("msResults").addEventListener("click", function (ev) {',
    """document.getElementById("msResults").addEventListener("click", function (ev) {
        var _sb441 = ev.target.closest ? ev.target.closest("[data-ms-save]") : null;
        if (!_sb441) return;
        ev.stopImmediatePropagation();
        saveFlow(_sb441.getAttribute("data-ms-save"), function () { renderSearch(); });
      });
      document.getElementById("msResults").addEventListener("click", function (ev) {""")

# F2: hint pill only for real overflow
rep('m.hidden = (b.scrollHeight - b.scrollTop - b.clientHeight) <= 8;',
    'm.hidden = (b.scrollHeight - b.scrollTop - b.clientHeight) <= 60; /* Q-441 F2 */')

css = """
/* Q-441 audit fixes F1-F6 */
dialog#detail .cleared-line { order: 1; }
dialog#detail .detail-more { height: auto; margin-top: 0; padding: 6px 0 2px; }
dialog#detail .detail-more span { transform: none; }
dialog#detail .detail-actions .undo-link { grid-column: 1 / -1; justify-self: center; padding: 4px 10px; font-size: 13px; }
dialog#detail .detail-actions .undo-link[hidden] { display: none; }
dialog#detail .save-fab { width: auto; padding: 0 12px; gap: 5px; font-family: inherit; font-size: 12.5px; font-weight: 800; letter-spacing: .02em; }
.loc-chip { top: calc(74px + env(safe-area-inset-top, 0px)); bottom: auto; }
#view-home .feed-save { width: 40px; height: 40px; }
#view-home .feed-save svg { width: 19px; height: 19px; }
.ms-save { flex: none; width: 36px; height: 36px; border-radius: 10px; border: 2px solid var(--line-c); background: var(--paper); color: var(--ink); display: inline-flex; align-items: center; justify-content: center; cursor: pointer; padding: 0; }
.ms-save svg { width: 17px; height: 17px; }
.ms-save.is-on { background: var(--lemon); }
"""
k = src.rfind('</style>')
assert k > 0
src = src[:k] + css + src[k:]

# token
prev = subprocess.check_output(['git', 'rev-parse', '--short=8', 'HEAD'], text=True).strip()
jst = datetime.now(timezone(timedelta(hours=9)))
PFX = ''.join(map(chr, [116, 113, 108, 45]))
tok = PFX + jst.strftime('%Y%m%d-%H%M') + '-q441-' + prev
old = re.search(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', src)
assert old, 'old token not found'
src = src.replace(old.group(0), tok)
assert tok in src and old.group(0) not in src
open(SRC, 'w', encoding='utf-8').write(src)

vt = open('version.txt', encoding='utf-8').read()
vt2 = re.sub(r'tql-\d{8}-\d{4}-q\d+-[0-9a-f]{8}', tok, vt)
assert tok in vt2
open('version.txt', 'w', encoding='utf-8').write(vt2)
print('Q-441 BUILD OK', tok)
