# -*- coding: utf-8 -*-
"""What changed in a document since it was last read: `read.py FILE --changes`.

Each read keeps what it read, as the reader's text with every part shown
(styles, all rows, notes), in ~/Library/Caches/iwork-skills: one file per
document and per set of options that change what is read (--slides,
--sheet, --no-objects, ...). With --changes the reader reads the document
again and prints only the lines that differ from the kept read, under the
headings they belong to:

  # report.pages: 4 changes since the read at 14:02 (6 minutes ago)
  ~ Selected by the user: characters [-187 thru 190-]{+201 thru 214+} of body text (in P4): ...
  ## Body text
  ~ P4 @180 [Body]  ... over the last [-five-]{+six+} years.
  + P5 @236 [Body]  A paragraph that is new.
  - P9 @410 [Heading]  A paragraph that is gone
  ## Objects
    - object 2: table "Costs", 2 columns x 8 rows ...
  ~       3  | Appliances | $[-3,200-]{+3,400+} |

"+" is a line that is new, "-" one that is gone, "~" one that changed, with
[-old words-]{+new words+} in it (long stretches that did not change are cut
to "..."), ">" one that is the same but elsewhere: a slide or a sheet that
moved ("> ## Slide 5 ... (moved: was Slide 3)"), lines in a new order (rows
sorted: counted, not listed). Lines without a mark say where a change is:
its headings, and the object that a row or a detail belongs to.

Numbers that only say where something is (a paragraph's number and offset,
an object's or a slide's number, a row's number, and the cells that formulas
in a moved row refer to) are not changes: when text, slides or rows are added
above, what moved down is not listed again. Where pages begin is left out.

The first line says when the kept read was made. Without one (the document
was never read with these options, or the reader has changed since), the
reader says so and prints the whole read.
"""
from __future__ import print_function, unicode_literals

import difflib
import hashlib
import io
import json
import os
import re
import time

CACHE = os.path.expanduser('~/Library/Caches/iwork-skills')
KEEP = 40               # the reads kept, the most recent ones
LIMIT = 150             # changes printed; the rest are counted

# Numbers that say where something is rather than what it is (each pattern's
# group 1), as the readers write them: a paragraph's number and offset, an
# object's, a slide's or a row's number, ... Lines before the first "## "
# heading, the document's header, are compared as they are: there a slide
# number or a selection is news.
PLACES = [re.compile(pattern) for pattern in (
    r'^(?:- )?P(\d+) @',                        # Pages: P12 @340
    r'@(\d+)',                                  # a character offset
    r'^(\s*\d+)[hf ] \|',                        # a row of a table's grid (3h, 4f in Numbers)
    r'^\s*(\d+)\. ',                            # a build, in build order
    r'^## (?:Slide|Sheet) (\d+)',
    r'\[\^(\d+)\]',                             # a footnote's mark
    r'<(?:anchor|object) (\d+)>',
    r'\bobject (\d+)\b',
    r'\b(?:image|shape|text item|table|chart|line|group|movie|audio clip|section master) (\d+)(?=\)| of | \(|:)',
    r'(?:, |\()page (\d+)(?=[,)])',             # Pages: an object's page
    r'\b(?:slide|section) (\d+)(?=[,):]| ---| \()',
    r'\b(?:comment|change|series|wedge|chart) (\d+)(?= )',
    r'^\s*- item (\d+):',
)]
# Cell coordinates: in a row that moved, formulas refer to rows that moved too.
CELLS = [re.compile(r'(?<![\w$])\$?[A-Z]{1,3}\$?(\d+)\b')]
# Lines left out of the comparison: where a page begins moves with any text above it.
SKIPPED = re.compile(r'^--- page \d+ ---$')

# A line of its own kind, like "Notes: ..." (not under the "Objects:" before it).
LABELLED = re.compile(r'^[A-Z][A-Za-z ]*: ')

# Marked text ([gone]{deleted}) and <anchors> whole, words, numbers whole (1,250.00),
# spaces and single signs.
TOKENS = re.compile(r'\[[^\[\]\n]*\]\{[^{}\n]*\}|<[^<>\n]*>|\s+|\d+(?:[.,]\d+)*|\w+|[^\w\s]', re.UNICODE)


def version(*paths):
    """What the kept reads were made by: a read kept by other code is not compared."""
    digest = hashlib.sha1()
    for path in paths:
        try:
            with open(path, 'rb') as source:
                digest.update(source.read())
        except IOError:
            pass
    return digest.hexdigest()[:16]


def _file(path, scope):
    key = '%s\0%s' % (os.path.realpath(path), scope or '')
    return os.path.join(CACHE, hashlib.sha1(key.encode('utf-8')).hexdigest()[:20] + '.json')


def load(path, scope, made_by):
    """The kept read of this document with these options, or None."""
    try:
        with io.open(_file(path, scope), encoding='utf-8') as kept:
            read = json.load(kept)
    except (IOError, OSError, ValueError):
        return None
    if read.get('version') != made_by or read.get('path') != os.path.realpath(path):
        return None
    return read


def keep(path, scope, made_by, text):
    """Keep this read for the next --changes; the oldest reads go."""
    try:
        if not os.path.isdir(CACHE):
            os.makedirs(CACHE)
        target = _file(path, scope)
        record = {'path': os.path.realpath(path), 'scope': scope or '', 'version': made_by, 'time': time.time(), 'text': text}
        with io.open(target + '.part', 'w', encoding='utf-8') as part:
            part.write(json.dumps(record, ensure_ascii=False))
        os.rename(target + '.part', target)
        kept = sorted((os.path.getmtime(os.path.join(CACHE, name)), name) for name in os.listdir(CACHE) if name.endswith('.json'))
        for _, name in kept[:-KEEP]:
            os.remove(os.path.join(CACHE, name))
    except (IOError, OSError):
        pass


# ---------------------------------------------------------------------------
# Comparing two reads, line by line.

def _masked(line, patterns):
    """The line with the numbers the patterns pick out each replaced by '#'."""
    for pattern in patterns:
        line = pattern.sub(lambda match: match.group(0)[:match.start(1) - match.start(0)] + '#'
                           + match.group(0)[match.end(1) - match.start(0):], line)
    return line


def _places(line):
    """The numbers in a line that say where things are, in the order they come."""
    found = sorted((match.start(1), match.group(1)) for pattern in PLACES for match in pattern.finditer(line))
    return [number for _, number in found]


def _moved(old, new):
    """Did the line move (the first number that says where it is changed)?"""
    first, second = _places(old), _places(new)
    return bool(first and second and first[0] != second[0])


def _heading(line):
    """The level of a heading line ("## Slide 4": 2, "Builds:": 9), or 0."""
    if line.startswith('#'):
        return len(line) - len(line.lstrip('#'))
    if re.match(r'^[A-Z][A-Za-z ]*:$', line):
        return 9
    return 0


def _keys(lines):
    """For each line: the key that lines are matched by (places and cells masked),
    and the key that tells a change in a line that did not move (places masked)."""
    keys, body = [], False
    for line in lines:
        if line.startswith('## '):
            body = True
        if body:
            keys.append((_masked(line, PLACES + CELLS), _masked(line, PLACES)))
        else:
            keys.append((line, line))
    return keys


def _similar(first, second):
    matcher = difflib.SequenceMatcher(None, first, second, autojunk=False)
    if matcher.real_quick_ratio() < 0.5 or matcher.quick_ratio() < 0.5:
        return 0
    return matcher.ratio()


def _pairs(old, new, olds, news):
    """Which of these old lines became which of these new ones, where one is like the
    other: [(i, j)], in order."""
    if len(olds) == len(news) and all(_similar(old[i], new[j]) >= 0.5 for i, j in zip(olds, news)):
        # As many lines as before, each like the one it replaces (a column added to every row).
        return list(zip(olds, news))
    found, blocks = [], [(0, len(olds), 0, len(news))]
    while blocks:
        a1, a2, b1, b2 = blocks.pop()
        if a1 >= a2 or b1 >= b2:
            continue
        # The most alike pair, near the block's diagonal; then the same on each side of it.
        best, where = 0.5, None
        band = max(10, abs((a2 - a1) - (b2 - b1)) + 5)
        if (b2 - b1) * min(a2 - a1, 2 * band + 1) <= 20000:
            for b in range(b1, b2):
                for a in range(max(a1, a1 + (b - b1) - band), min(a2, a1 + (b - b1) + band + 1)):
                    ratio = _similar(old[olds[a]], new[news[b]])
                    if ratio > best:
                        best, where = ratio, (a, b)
        if where is None:
            continue
        found.append((olds[where[0]], news[where[1]]))
        blocks.append((a1, where[0], b1, where[1]))
        blocks.append((where[0] + 1, a2, where[1] + 1, b2))
    return sorted(found)


def _movable(key):
    """Can a line with this key be said to have moved (rather than to be gone, and new elsewhere)?
    Not a short one, unless it is a label ("Objects:") that goes with its heading."""
    return len(key.strip()) >= 12 or _heading(key) == 9


def _masked_chars(line, patterns):
    """The line, as long as it is, with each digit of the numbers the patterns pick out made '#'."""
    chars = list(line)
    for pattern in patterns:
        for match in pattern.finditer(line):
            for index in range(match.start(1), match.end(1)):
                chars[index] = '#'
    return ''.join(chars)


def _shorten(text, first, last):
    """A stretch that did not change, cut to its ends when long."""
    if first and last:
        return text
    if first:
        return text if len(text) <= 80 else text[:40] + '...' + text[-30:]
    if last:
        return text if len(text) <= 40 else text[:30] + '...'
    return text if len(text) <= 70 else text[:30] + '...' + text[-30:]


def _inline(old, new, patterns):
    """The new line with [-old words-]{+new words+} where it differs from the old one;
    the numbers the patterns pick out are compared as '#', and shown as they are now."""
    def tokens(line):
        masked = _masked_chars(line, patterns)
        return [(match.group(0), re.sub('#+', '#', masked[match.start():match.end()])) for match in TOKENS.finditer(line)]
    first, second = tokens(old), tokens(new)
    matcher = difflib.SequenceMatcher(None, [key for _, key in first], [key for _, key in second], autojunk=False)
    pieces = []        # (unchanged?, old text, new text)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        removed = ''.join(token for token, _ in first[i1:i2])
        added = ''.join(token for token, _ in second[j1:j2])
        if tag == 'equal':
            # A space or a short word between two changes goes with them.
            if pieces and not pieces[-1][0] and len(added) <= 2 and j2 < len(second):
                last = pieces.pop()
                pieces.append((False, last[1] + removed, last[2] + added))
            else:
                pieces.append((True, added, added))
            continue
        if pieces and not pieces[-1][0]:
            last = pieces.pop()
            removed, added = last[1] + removed, last[2] + added
        pieces.append((False, removed, added))
    out = []
    for index, (same, removed, added) in enumerate(pieces):
        if same:
            # Long lines (a paragraph, a row of many cells) are cut around their changes.
            out.append(_shorten(added, index == 0, index == len(pieces) - 1) if len(new) > 160 else added)
        else:
            out.append(('[-%s-]' % removed if removed else '') + ('{+%s+}' % added if added else ''))
    return ''.join(out)


def _cut(line, length):
    return line if len(line) <= length else line[:length - 3] + '...'


def compare(old_lines, new_lines):
    """[(mark, old line, new line)] for every line of two reads, in order: ' ' for a line
    that is the same, '+' one that is new, '-' one that is gone, '~' one that changed,
    '>' one that is the same but elsewhere (a slide moved, rows sorted)."""
    old_keys, new_keys = _keys(old_lines), _keys(new_lines)
    old_match, new_match = [key for key, _ in old_keys], [key for key, _ in new_keys]
    opcodes = difflib.SequenceMatcher(None, old_match, new_match, autojunk=False).get_opcodes()
    # Lines that are the same but elsewhere, matched first, wherever they are.
    wanted = {}
    for tag, i1, i2, j1, j2 in opcodes:
        if tag != 'equal':
            for j in range(j1, j2):
                if _movable(new_match[j]):
                    wanted.setdefault(new_match[j], []).append(j)
    moved_from, moved_to = {}, {}
    for tag, i1, i2, j1, j2 in opcodes:
        if tag != 'equal':
            for i in range(i1, i2):
                if wanted.get(old_match[i]):
                    j = wanted[old_match[i]].pop(0)
                    moved_from[j], moved_to[i] = i, j
    merged = []
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == 'equal':
            for i, j in zip(range(i1, i2), range(j1, j2)):
                # Alike but for cell coordinates: a change, unless the line moved and its formulas with it.
                same = old_keys[i][1] == new_keys[j][1] or _moved(old_lines[i], new_lines[j])
                merged.append((' ' if same else '~', old_lines[i], new_lines[j]))
            continue
        olds = [i for i in range(i1, i2) if i not in moved_to]
        news = [j for j in range(j1, j2) if j not in moved_from]
        pairs = _pairs(old_match, new_match, olds, news)
        paired = dict((j, i) for i, j in pairs)
        gone = [i for i in olds if i not in set(i for i, _ in pairs)]
        firsts = [i for i, _ in pairs] + [i2]
        # Lines gone before the first pair, then the new lines in order, each pair followed by
        # the lines gone between it and the next.
        merged.extend(('-', old_lines[i], None) for i in gone if i < firsts[0])
        for j in range(j1, j2):
            if j in moved_from:
                merged.append(('>', old_lines[moved_from[j]], new_lines[j]))
            elif j in paired:
                i = paired[j]
                merged.append(('~', old_lines[i], new_lines[j]))
                following = firsts[firsts.index(i) + 1]
                merged.extend(('-', old_lines[k], None) for k in gone if i < k < following)
            else:
                merged.append(('+', None, new_lines[j]))
    return merged


def changes_text(old_text, new_text):
    """The lines that differ between two reads, each under the headings it is under, and their count."""
    def lines_of(text):
        return [line for line in text.split('\n') if line.strip() and not SKIPPED.match(line)]
    lines, headings, count = [], [], 0
    moves = {}          # heading entry id -> [index in lines, count] of its "lines moved" line
    parents = []        # the lines less indented than this one, since the heading: what it belongs to
    for mark, old, new in compare(lines_of(old_text), lines_of(new_text)):
        line = new if new is not None else old
        level = _heading(line)
        indent = len(line) - len(line.lstrip(' '))
        if level > 1:
            headings = [entry for entry in headings if entry['level'] < level]
            headings.append({'level': level, 'line': line, 'shown': mark != ' ', 'mark': mark})
            parents = []
        elif LABELLED.match(line):
            # "Notes: ..." after "Objects:" and its lines is not one of them.
            headings = [entry for entry in headings if entry['level'] < 9]
        above = [entry for entry in parents if entry['indent'] < indent]
        parents = above
        if not level and line.lstrip().startswith('- '):
            # An item of a list (an object, a chart): what the lines under it belong to.
            parents = above + [{'indent': indent, 'line': '  ' + line, 'shown': mark != ' '}]
        if mark == ' ':
            continue
        if mark == '>' and level in (0, 1, 9):
            # A line the same but elsewhere: gone with its heading if that moved; new if that is
            # new; otherwise lines are counted, and labels ("Objects:") say nothing.
            enclosing = [entry for entry in (headings[:-1] if level == 9 else headings) if entry['level'] < 9]
            if any(entry['mark'] == '>' for entry in enclosing):
                continue
            if enclosing and enclosing[-1]['mark'] == '+':
                mark = '+'
            elif level == 9:
                continue
            else:
                owner = id(headings[-1]) if headings else None
                if owner in moves:
                    moves[owner][1] += 1
                    continue
        elif mark == '>' and any(entry['mark'] == '>' for entry in headings[:-1]):
            continue
        count += 1
        if count > LIMIT:
            continue
        # The headings it is under, and the line it belongs to (a table's for a row), once.
        for entry in (headings[:-1] if level > 1 else headings) + above:
            if not entry['shown']:
                lines.append(entry['line'])
                entry['shown'] = True
        if mark == '+':
            lines.append('+ ' + _cut(new, 1000))
        elif mark == '-':
            lines.append('- ' + _cut(old, 200))
        elif mark == '>':
            if level > 1:
                was = old.split('  ')[0].lstrip('# ')
                lines.append('> %s  (moved%s)' % (new, '' if new.startswith(old.split('  ')[0]) else ': was ' + was))
            else:
                moves[id(headings[-1]) if headings else None] = [len(lines), 1]
                lines.append(None)
        else:
            lines.append('~ ' + _inline(old, new, PLACES + (CELLS if _moved(old, new) else [])))
    for index, number in moves.values():
        lines[index] = '> %d line%s in a new order, the same otherwise' % (number, '' if number == 1 else 's')
    if count > LIMIT:
        lines.append('... and %d more changed lines: read the document for all of it.' % (count - LIMIT))
    return lines, count


def _when(seconds):
    then = time.localtime(seconds)
    ago = max(0, time.time() - seconds)
    if ago < 90:
        text = 'just now'
    elif ago < 3600 * 1.5:
        text = '%d minutes ago' % round(ago / 60.0)
    elif ago < 86400 * 1.5:
        text = '%d hours ago' % round(ago / 3600.0)
    else:
        return 'the read of %s' % time.strftime('%Y-%m-%d %H:%M', then)
    return 'the read at %s (%s)' % (time.strftime('%H:%M', then), text)


def report(path, scope, made_by, text, name=None):
    """What --changes prints for a new read (its full text), and the new read
    kept for the next time; None when there is no read to compare with."""
    kept = load(path, scope, made_by)
    keep(path, scope, made_by, text)
    if kept is None:
        return None
    lines, count = changes_text(kept.get('text') or '', text)
    name = name or os.path.basename(path)
    if not count:
        return '# %s: no changes since %s.' % (name, _when(kept.get('time') or 0))
    head = '# %s: %d change%s since %s' % (name, count, '' if count == 1 else 's', _when(kept.get('time') or 0))
    return '\n'.join([head] + lines)


NO_EARLIER_READ = ('(No earlier read of this document%s to compare with: here is all of it. '
                   'The next --changes compares with this read.)')
