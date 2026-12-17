#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Read a Keynote presentation as text, slide by slide.

usage: read.py FILE [--slides 3-7] [--json] [--no-notes] [--changes]

Under the title: its password (if it has one), how the slideshow plays (when
not the usual way), what the user has selected, text that is cut off, and
the masters: what each shows, its tagged placeholders and guides, and the
slides that use it. For each slide: its master, title and body (outline
levels, formatting), every object with the name scripts use for it, its
position and size (text, fills, tables with their cells, charts with their
data, group contents, crops, adjustments, connection lines), builds with
their options and steps, comments on the slide, its objects, their text
and table cells,
its own background (color, gradient or image) and guides, presenter notes
and transition.

  ## Slide 3  [master: Title & Bullets]
  Title: Results
  Body:
    - Revenue up **12%**
      - mostly in [Europe]{#C00000}
  Objects:
  - object 1 (text item 1): title placeholder, at (75, 35), 874 x 170 pt
  - object 2 (text item 2): body placeholder, at (75, 205), 874 x 495 pt
  - object 3 (image 1): image "map.png", at (540, 220), 400 x 300 pt
  Builds:
    1. object 2 (the body): Dissolve, 1 s, By Bullet from 1 to 2, each on click
  Notes: Mention the new office.
  Transition: dissolve, 1 s

`object 3 (image 1)` is `iWork item 3 of slide 3 of theDoc`, also
`image 1 of slide 3 of theDoc`. Positions are in points from the top left
corner of the slide. A title or body placeholder is followed by what differs
from its master's (a fill or border, the look of most of its text); text
that Shrink Text to Fit has made smaller says how far ("text shrunk to 64%
to fit"). In text, ¶ is a return: the paragraphs of a box, the lines
of a comment.

If the presentation is open in Keynote, the open document is read as it is
now, and the header says which slide the window shows and what is selected
in it ("Selected by the user: shape 1, shape 2 of slide 5").

--changes prints only what changed since the last read of the deck (yours
or the user's), as lines marked + (new), - (gone), ~ (changed, with
[-old words-]{+new words+}) and > (moved), under their headings; with no
earlier read it prints all of it. Every read is kept for this, as text, in
~/Library/Caches/iwork-skills (more in changes.py).

--json prints what was gathered as JSON instead: `info` (name, size, theme,
current slide, selection, the slideshow's settings in `show`, and `masters`
with their items and text), and `slides`, each with `slide` (its
properties), `builds`, `steps`, `comments`, `item comments` and `items`
(each object's `properties`, `text` and `runs`, a chart's `series` and
axes, a table's `values`, `formulas` and `row looks`). Keys are the
dictionary's property names.
"""
from __future__ import print_function, unicode_literals

import argparse
import copy
import json
import os
import sys

sys.dont_write_bytecode = True    # nothing written into the skill's folder
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import iwork  # noqa: E402
import changes  # noqa: E402

APP = 'Keynote'

BODY = '''
set iwInfo to {|name|:name of theDoc, |width|:width of theDoc, |height|:height of theDoc, |slide count|:(count slides of theDoc), |opened|:iwOpened}
try
    set iwInfo to iwInfo & {|theme|:name of document theme of theDoc}
end try
try
    set iwInfo to iwInfo & {|current slide|:current slide of theDoc}
end try
try
    set iwInfo to iwInfo & {|show|:{presentation type, transition delay, build delay, auto play, auto loop, auto restart, maximum idle duration, soundtrack files, soundtrack playback, soundtrack volume, recorded} of theDoc}
end try
try
    set iwInfo to iwInfo & {|exit password|:exit password required}
end try
try
    set iwInfo to iwInfo & {|password protected|:password protected of theDoc, |password hint|:password hint of theDoc}
end try
try
    set iwInfo to iwInfo & {|warnings|:warnings of theDoc}
end try
set iwUsedMasters to {}
try
    set iwUsedMasters to name of base slide of every slide of theDoc
    set iwInfo to iwInfo & {|slide masters|:iwUsedMasters}
end try
try
    if not iwOpened then
        set iwSelection to selection of theDoc
        set iwInfo to iwInfo & {|selection|:iwSelection}
        if class of iwSelection is rich text then set iwInfo to iwInfo & {|selected text|:(iwSelection as text)}
    end if
end try
set iwMasters to {}
repeat with iwM from 1 to (count master slides of theDoc)
    tell master slide iwM of theDoc
        set iwMaster to {|name|:name}
        try
            set iwMaster to iwMaster & {|properties|:properties}
        end try
        try
            set iwMaster to iwMaster & {|items|:properties of every iWork item}
        end try
        -- Where its title and body are, and (for the masters slides use) how their text looks.
        try
            if title showing then
                set iwMaster to iwMaster & {|title box|:{position, width, height} of default title item}
                if iwUsedMasters contains (name as text) then set iwMaster to iwMaster & {|title text|:properties of object text of default title item}
            end if
        end try
        try
            if body showing then
                set iwMaster to iwMaster & {|body box|:{position, width, height} of default body item}
                if iwUsedMasters contains (name as text) then set iwMaster to iwMaster & {|body text|:properties of object text of default body item}
            end if
        end try
    end tell
    set end of iwMasters to iwMaster
end repeat
set iwInfo to iwInfo & {|masters|:iwMasters}
set iwSlides to {}
repeat with iwIndex from IW_FIRST to IW_LAST
    if iwIndex > (count slides of theDoc) then exit repeat
    set iwSlide to slide iwIndex of theDoc
    tell iwSlide
        set iwRecord to {|number|:iwIndex}
        try
            set iwRecord to iwRecord & {|slide|:properties}
        on error
            set iwRecord to iwRecord & {|slide|:{skipped:skipped, title showing:title showing, body showing:body showing}}
        end try
        try
            if title showing then set iwRecord to iwRecord & {|title box|:{position, width, height} of default title item}
        end try
        try
            if body showing then set iwRecord to iwRecord & {|body box|:{position, width, height} of default body item}
        end try
        try
            set iwRecord to iwRecord & {|builds|:properties of every build}
            set iwRecord to iwRecord & {|steps|:properties of every build step of every build}
        end try
        try
            set iwRecord to iwRecord & {|comments|:properties of every comment}
        end try
        try
            set iwRecord to iwRecord & {|item comments|:properties of every comment of every iWork item}
        end try
    end tell
    set iwItems to {}
    repeat with iwNumber from 1 to (count iWork items of iwSlide)
        set iwDescription to my iwDescribe(a reference to iWork item iwNumber of iwSlide, missing value)
        try
            set iwObject to get iWork item iwNumber of iwSlide
            set iwClass to class of iwObject
            if iwClass is shape or iwClass is text item then
                set iwDescription to iwDescription & {|runs|:properties of every attribute run of object text of iwObject}
                set iwDescription to iwDescription & {|comments|:properties of every comment of object text of iwObject}
            else if iwClass is chart then
                set iwDescription to iwDescription & {|series|:properties of every series of iwObject}
                try
                    set iwDescription to iwDescription & {|value axis|:properties of value axis of iwObject, |category axis|:properties of category axis of iwObject}
                end try
            end if
        end try
        set end of iwItems to iwDescription
    end repeat
    set iwRecord to iwRecord & {|items|:iwItems}
    set end of iwSlides to iwRecord
end repeat
set iwResult to {|info|:iwInfo, |slides|:iwSlides}
if iwOpened then close theDoc saving no
return iwResult
'''

# What a chart says beyond its geometry; the rest of its properties are noise here.
CHART_KEYS = ('chart type', 'group by', 'row names', 'column names', 'data')
FORMAT_KEYS = ('bold', 'italic', 'underline type', 'strikethrough type', 'color', 'size', 'font', 'shadow')
# The properties of an object that iwork.describe_item is given: where it is, its look, its crop, adjustments
# and connections. The rest (a table's style settings, a movie's file copy, …) is detail for --json.
SHOWN_KEYS = (set(iwork.GEOMETRY_KEYS) | set(iwork.ITEM_KEYS) | set(iwork.FILL_KEYS) | set(key for key, _ in iwork.IMAGE_ADJUSTMENTS)
              | set(['link']))
SHOW_KEYS = ('presentation type', 'transition delay', 'build delay', 'auto play', 'auto loop', 'auto restart',
             'maximum idle duration', 'soundtrack files', 'soundtrack playback', 'soundtrack volume', 'recorded')
# A build's options, as the Animate inspector shows them, and how to say each (None: leave it out).
BUILD_OPTIONS = (
    ('direction', lambda value: value),
    ('text delivery', lambda value: None if value == 'By Object' else value),
    ('text delivery order', lambda value: None if value == 'Forward' else value),
    ('bounce', lambda value: 'bounce' if value else None),
    ('decay', lambda value: 'decay' if value else None),
    ('repetitions', lambda value: '%s times' % value),
    ('intensity', lambda value: 'intensity %s' % value),
    ('build scale', lambda value: 'scale %g%%' % value),
    ('opacity', lambda value: 'opacity %g%%' % value),
    ('rotation angle', lambda value: '%g°' % value),
    ('acceleration', lambda value: None if value == 'None' else value),
)
TRANSITION_OPTIONS = (
    ('transition direction', lambda value: value),
    ('transition bounce', lambda value: 'bounce' if value else None),
    ('transition color', lambda value: 'color %s' % iwork.color_text(value)),
    ('twistiness', lambda value: 'twistiness %g' % value),
    ('text matching', lambda value: 'text matching %s' % value),
    ('fade unmatched objects', lambda value: 'fade unmatched objects' if value else None),
    ('transition acceleration', lambda value: None if value == 'None' else value),
)
CUT_OFF = '  <- text cut off: the box is too small for it'


def same_box(item, box):
    """Is this item the placeholder with that position and size?"""
    if not box:
        return False
    properties = item['properties']
    position = properties.get('position') or [None, None]
    return [position[0], position[1], properties.get('width'), properties.get('height')] == [box[0][0], box[0][1], box[1], box[2]]


def run_key(run):
    return tuple(iwork.value_text(run.get(key)) for key in FORMAT_KEYS)


def marked(text, start, end, pieces, base):
    """The text from start to end (0-based) with marks for formatting that differs from base."""
    out = []
    for piece_start, piece_end, run in pieces:
        low, high = max(start, piece_start), min(end, piece_end)
        if low >= high:
            continue
        chunk = text[low:high]
        if not chunk.strip():
            out.append(chunk)
            continue
        differs = [key for key, mine, theirs in zip(FORMAT_KEYS, run_key(run), base) if mine != theirs]
        notes = []
        for key in differs:
            value = run.get(key)
            if key == 'bold' and value:
                chunk = '**%s**' % chunk
            elif key == 'italic' and value:
                chunk = '*%s*' % chunk
            elif key == 'color':
                notes.append(iwork.color_text(value) or 'no color')
            elif key == 'size':
                notes.append('%g pt' % value)
            elif key in ('underline type', 'strikethrough type'):
                notes.append(value)
            elif key == 'shadow':
                notes.append('shadow' if value else 'no shadow')
            elif key == 'font' and not set(differs) & set(('bold', 'italic')):
                notes.append(value)         # (a bold or italic face is a font of its own: say it once)
        if run.get('link'):
            chunk = '[%s](%s)' % (chunk, run['link'])
        if notes:
            chunk = '[%s]{%s}' % (chunk, ', '.join(notes)) if not chunk.startswith('[') else chunk + '{%s}' % ', '.join(notes)
        out.append(chunk)
    return ''.join(out)


def usual_run(text, runs):
    """The formatting most of a text's characters have: the run that has it."""
    weights, first = {}, {}
    for run in runs or []:
        start = (run.get('character offset') or 1) - 1
        key = run_key(run)
        weights[key] = weights.get(key, 0) + len((text or '')[start:start + (run.get('length') or 0)].strip())
        first.setdefault(key, run)
    if not weights:
        return None
    return first[max(weights, key=lambda key: weights[key])]


def format_text(run):
    """`Helvetica-Light 112 pt #000000` and the rest of a text's look, for comparing with another."""
    parts = ['%s %g pt %s' % (run.get('font'), run.get('size') or 0, iwork.color_text(run.get('color')) or 'no color')]
    for key, word in (('bold', 'bold'), ('italic', 'italic'), ('shadow', 'shadow')):
        if run.get(key):
            parts.append(word)
    for key in ('underline type', 'strikethrough type'):
        if run.get(key) not in (None, 'no underline', 'no strikethrough'):
            parts.append(run[key])
    return ', '.join(parts)


def look_text(properties):
    """A box's fill, border, shadow and opacity in words: 'fill #0669CA, stroke #000000 2 pt solid'."""
    parts = []
    fill = iwork.fill_text(properties)
    if fill:
        parts.append('fill %s' % fill)
    elif properties.get('fill color') and properties.get('background fill type') in (None, 'color fill'):
        parts.append('fill %s' % iwork.color_text(properties['fill color']))
    if properties.get('stroke type') not in (None, 'no stroke') and properties.get('stroke width'):
        parts.append('stroke %s %g pt %s' % (iwork.color_text(properties.get('stroke color')) or '', properties['stroke width'], properties['stroke type']))
    if properties.get('shadow'):
        parts.append('shadow')
    if properties.get('opacity') not in (None, 100):
        parts.append('opacity %s%%' % properties['opacity'])
    return ', '.join(parts)


def placeholder_notes(item, master, role):
    """How a title or body placeholder differs from its master's: its box's look, its text's look
    (the formatting most of it has: what marks in the text don't say), and its text shrunk to fit."""
    notes = []
    properties = item['properties']
    box = (master or {}).get('title box' if role == 'title' else 'body box')
    theirs = next((other['properties'] for other in (master or {}).get('items') or [] if same_box(other, box)), None)
    mine = look_text(properties)
    if theirs is not None and mine != look_text(theirs):
        notes.append(mine or 'no fill or border')
    elif theirs is None and mine:
        notes.append(mine)
    run = usual_run(item.get('text'), item.get('runs'))
    model = (master or {}).get('title text' if role == 'title' else 'body text')
    if run and isinstance(model, dict) and (item.get('text') or '').strip():
        if [iwork.value_text(run.get(key)) for key in FORMAT_KEYS] != [iwork.value_text(model.get(key)) for key in FORMAT_KEYS]:
            notes.append('text %s (the master\'s: %s)' % (format_text(run), format_text(model)))
    return notes


def shrunk_text(properties):
    """`text shrunk to 66%` when Shrink Text to Fit has made its text smaller."""
    scale = properties.get('text scale')
    if isinstance(scale, (int, float)) and scale < 99.5:
        return 'text shrunk to %d%% to fit' % round(scale)
    return None


def formatted_paragraphs(text, paragraphs, runs):
    """[(level, marked text)] for each paragraph of a text, with marks where the formatting differs
    from the text's usual formatting (the one most of its characters have)."""
    text = text or ''
    rows = text.split('\n')
    levels = [((paragraphs[index].get('indent level') if index < len(paragraphs or []) else 1) or 1) for index in range(len(rows))]
    pieces = []
    weights = {}
    for run in runs or []:
        start = (run.get('character offset') or 1) - 1
        pieces.append((start, start + (run.get('length') or 0), run))
        weights[run_key(run)] = weights.get(run_key(run), 0) + len(text[start:start + (run.get('length') or 0)].strip())
    if not pieces:
        return list(zip(levels, rows))
    usual = max(weights, key=lambda key: weights[key])
    result, offset = [], 0
    for level, row in zip(levels, rows):
        result.append((level, marked(text, offset, offset + len(row), pieces, usual)))
        offset += len(row) + 1
    return result


def outline(item):
    lines = []
    for level, row in formatted_paragraphs(item.get('text'), item.get('paragraphs'), item.get('runs')):
        if row.strip():
            lines.append('  ' * level + '- ' + iwork.clean(row))
    return lines


def flat_text(item):
    return iwork.RETURN_MARK.join(row for _, row in formatted_paragraphs(item.get('text'), item.get('paragraphs'), item.get('runs')))


def class_names(items):
    """`shape 2`, `text item 1`, … for each item: the names scripts use."""
    counts = {}
    names = []
    for item in items:
        kind = item['properties'].get('class', 'iWork item')
        counts[kind] = counts.get(kind, 0) + 1
        names.append('%s %d' % (kind, counts[kind]))
    return names


def number_list(numbers):
    """1, 2, 3, 5 -> '1-3, 5'."""
    parts, start, previous = [], None, None
    for number in list(numbers) + [None]:
        if start is not None and number == previous + 1:
            previous = number
            continue
        if start is not None:
            parts.append('%d' % start if start == previous else '%d-%d' % (start, previous))
        start = previous = number
    return ', '.join(parts)


def background(properties):
    """The background of a slide or master: its fill terms, from its properties."""
    if not properties or 'background fill type' not in properties:
        return None
    return dict((key, properties.get(key)) for key in iwork.FILL_KEYS)


def background_key(background):
    """What tells two backgrounds apart (a fill image is a copy with a path of its own)."""
    if not background:
        return None
    return iwork.fill_text(background) or background.get('background fill type')


def background_text(background):
    """'color #FFFFFF', 'advanced gradient fill, radial, stops …', 'advanced image fill "Paper.jpg", tile 25%'."""
    text = iwork.fill_text(background)
    if text and text.startswith('#'):
        return 'color %s' % text
    return text or background.get('background fill type') or 'none'


def guides_text(properties):
    """'horizontal at 250, 500; vertical at 960' for the guides of a slide or master, or None."""
    parts = []
    for direction in ('horizontal', 'vertical'):
        values = (properties or {}).get('%s guides' % direction) or []
        if values:
            parts.append('%s at %s' % (direction, ', '.join('%g' % round(value, 1) for value in values)))
    return '; '.join(parts) or None


def point_text(point):
    return '(%g, %g)' % (round(point[0]), round(point[1]))


def describe_chart(item, label):
    properties = item['properties']
    position = properties.get('position') or [0, 0]
    lines = ['- %s: %s, at (%g, %g), %g x %g pt' % (label, properties.get('chart type', 'chart'), position[0], position[1],
                                                   properties.get('width') or 0, properties.get('height') or 0)]
    head = []
    if properties.get('title showing'):
        head.append('title "%s"' % iwork.clean(properties.get('title') or ''))
    else:
        head.append('no title')
    head.append('legend' if properties.get('legend showing') else 'no legend')
    for axis in ('value axis', 'category axis'):
        record = item.get(axis) or {}
        if record.get('title showing') and record.get('title'):
            head.append('%s "%s"' % (axis, iwork.clean(record['title'])))
    if properties.get('font size'):
        head.append('font size %g' % properties['font size'])
    lines.append('    ' + '; '.join(head))
    by_column = properties.get('group by') == 'chart column'
    series = item.get('series') or []
    pie = 'pie' in (properties.get('chart type') or '')
    names = []
    for one in series:
        notes = series_notes(one, pie)
        names.append('"%s"%s%s' % (iwork.clean(one.get('name') or ''), (' ' + iwork.color_text(one['fill color'])) if one.get('fill color') else '',
                                   (' (%s)' % '; '.join(notes)) if notes else ''))
    lines.append('    %s (%s): %s' % ('wedges' if pie else 'series', 'the columns' if by_column else 'the rows', ', '.join(names)))
    lines.append('    row names: %s; column names: %s' % (iwork.value_text(properties.get('row names') or []),
                                                          iwork.value_text(properties.get('column names') or [])))
    lines.append('    data: %s' % iwork.value_text(properties.get('data') or []))
    return lines


def series_notes(one, pie):
    """What a series' value labels show beyond its values, and for a wedge of a pie how it is drawn:
    ['value labels number, suffix " kg", 120% from the center', 'name shown', 'pulled out 10%']."""
    notes = []
    if one.get('value labels showing'):
        parts = []
        kind = {'nmbr': 'number', 'ctxt': 'text'}.get(one.get('format'), one.get('format'))
        if one.get('custom format name'):
            parts.append('custom format "%s"' % one['custom format name'])
        elif kind not in (None, 'automatic', 'number'):
            parts.append('%s' % kind)
        for key in ('prefix', 'suffix'):
            if one.get(key):
                parts.append('%s "%s"' % (key, iwork.clean(one[key])))
        if pie and one.get('label distance') is not None:
            parts.append('%g%% from the center' % one['label distance'])
        notes.append('value labels' + ((' ' + ', '.join(parts)) if parts else ''))
    if pie and one.get('name showing'):
        notes.append('name shown')
    if pie and one.get('wedge explosion'):
        notes.append('pulled out %g%%' % one['wedge explosion'])
    return notes


def media_note(item):
    """What describe_item is to say of a movie or sound beyond its frame: its file, how it plays."""
    properties = item['properties']
    notes = []
    if item['properties'].get('file name'):
        notes.append('file "%s"' % properties['file name'])
    repeat = properties.get('repetition method')
    if repeat and repeat != 'none':
        notes.append('plays %s' % ('in a loop' if repeat == 'loop' else repeat))
    volume = properties.get('movie volume', properties.get('clip volume'))
    if volume not in (None, 100):
        notes.append('volume %s%%' % volume)
    return ', '.join(notes)


def describe_items(items, slide, masters, indent='', group=None):
    """Lines for the objects of a slide (or of a group), with the names scripts use for them."""
    master = masters.get(slide.get('master')) or {}
    sample_texts = set((text or '').strip() for text in master.get('texts') or [] if (text or '').strip())
    sample_images = set(master.get('images') or [])
    lines = []
    for number, (item, name) in enumerate(zip(items, class_names(items))):
        properties = item['properties']
        kind = properties.get('class')
        cut_off = CUT_OFF if properties.get('text overflows') else ''
        if group:
            label = '%s of %s' % (name, group)
        else:
            label = 'object %d (%s)' % (number + 1, name)
        role = None
        if group is None and same_box(item, slide.get('title box')):
            role = 'title placeholder'
        elif group is None and same_box(item, slide.get('body box')):
            role = 'body placeholder'
        elif kind == 'text item' and (item.get('text') or '').strip() == '￼':
            role = 'slide number placeholder'
        if role:
            position = properties.get('position') or [0, 0]
            empty = '' if (item.get('text') or '').strip() else ' (empty)'
            notes = placeholder_notes(item, master, role.split()[0]) if role != 'slide number placeholder' else []
            if shrunk_text(properties):
                notes.append(shrunk_text(properties))
            lines.append('%s- %s: %s%s, at (%g, %g), %g x %g pt%s%s' % (indent, label, role, empty, position[0], position[1],
                                                                      properties.get('width') or 0, properties.get('height') or 0,
                                                                      ('; ' + '; '.join(notes)) if notes else '', cut_off))
            continue
        if kind == 'chart':
            lines.extend(indent + line for line in describe_chart(item, label))
            continue
        shown = dict(item)
        shown.pop('items', None)
        shown['properties'] = dict((key, value) for key, value in properties.items() if key in SHOWN_KEYS)
        shown['properties'].pop('placeholder', None)
        where = []
        if properties.get('placeholder tag'):
            where.append('%splaceholder "%s"' % ('media ' if kind in ('image', 'movie') else '', properties['placeholder tag']))
        elif properties.get('placeholder'):
            where.append('media placeholder')
        if kind in ('movie', 'audio clip'):
            where.append(media_note(item))
        shown['where'] = ', '.join(part for part in where if part) or None
        if item.get('text'):
            shown['text'] = flat_text(item)
        described = iwork.describe_item(shown, 0, indent)
        described[0] = described[0].replace('- object 0: ', '- %s: ' % label, 1)
        if shrunk_text(properties):
            described[0] += '; ' + shrunk_text(properties)
        if kind == 'image' and item.get('file name') in sample_images:
            described[0] += '  <- the master\'s sample photo: replace it (set file name) or delete it'
        if item.get('text') and item['text'].strip() in sample_texts:
            described[-1] += '  <- the master\'s sample text'
        lines.extend(described)
        if kind == 'group':
            lines.extend(describe_items(item.get('items') or [], slide, masters, indent + '    ', name + (' of ' + group if group else '')))
    return lines


def target_label(target, items, names, slide):
    """'object 2 (body)' for a build's target, a reference like `text item 2 of slide 4 of document …`."""
    kind, index = getattr(target, 'kind', None), getattr(target, 'name', None)
    wanted = '%s %s' % (kind, index)
    for number, (item, name) in enumerate(zip(items, names)):
        if name == wanted:
            if same_box(item, slide.get('title box')):
                return 'object %d (the title)' % (number + 1)
            if same_box(item, slide.get('body box')):
                return 'object %d (the body)' % (number + 1)
            return 'object %d (%s)' % (number + 1, name)
    return '%s' % target


def trigger_text(step):
    text = step.get('trigger') or 'on click'
    if step.get('build delay'):
        text += ', delay %g s' % step['build delay']
    return text


def build_lines(slide, items, names):
    """The builds of a slide in their build order, with the options of their effects and their steps."""
    lines = []
    steps_of = slide.get('steps') or []
    # When steps of builds are interleaved in the Build Order, each build says where its steps are.
    orders = [step.get('order') for steps in steps_of for step in steps]
    interleaved = orders != list(range(1, len(orders) + 1))
    for number, build in enumerate(slide.get('builds') or []):
        parts = [build.get('effect') or '?']
        if build.get('kind') and build['kind'] != 'build in':
            parts[0] += ' (%s)' % build['kind']
        if build.get('build duration') is not None:
            parts.append('%g s' % build['build duration'])
        for key, say in BUILD_OPTIONS:
            if build.get(key) is not None:
                text = say(build[key])
                if text:
                    parts.append(text)
        path = build.get('motion path')
        if isinstance(path, list) and path and isinstance(path[0], list):
            parts.append('path %s to %s%s' % (point_text(path[0]), point_text(path[-1]),
                                              (', %d points' % len(path)) if len(path) > 2 else ''))
        elif build.get('end position'):
            parts.append('to %s' % point_text(build['end position']))
        steps = steps_of[number] if number < len(steps_of) else []
        delivery = build.get('delivery')
        if delivery and delivery != 'All at Once':
            text = delivery
            if build.get('delivery start') is not None:
                text += ' from %s to %s' % (build['delivery start'], build.get('delivery end'))
            parts.append(text)
        if len(steps) > 1:
            triggers = [trigger_text(step) for step in steps]
            if len(set(triggers)) == 1:
                parts.append('each %s' % triggers[0])
            else:
                parts.append('steps: %s' % '; '.join(triggers))
        else:
            parts.append(trigger_text(steps[0] if steps else build))
        line = '  %s. %s: %s' % (build.get('index') or number + 1, target_label(build.get('target'), items, names, slide),
                                 ', '.join('%s' % part for part in parts))
        if interleaved and steps:
            line += ' (Build Order %s)' % ', '.join('%s' % step.get('order') for step in steps)
        lines.append(line)
    return lines


def short_reference(reference):
    """`shape 1 of slide 5` for `shape 1 of slide 5 of document "talk.key"`."""
    return ('%s' % reference).split(' of document ')[0]


def selection_text(selection, text, current):
    """What the user has selected, as references scripts can use; None when only the shown slide is."""
    if not selection:
        return None
    if not isinstance(selection, list):
        reference = short_reference(selection)
        if text is not None:
            return '%s ("%s")' % (reference, iwork.clean(text))
        return reference
    names = [short_reference(item) for item in selection]
    if all(name.startswith('slide ') for name in names):
        if current is not None and names == [short_reference(current)]:
            return None
        return ', '.join(names)
    # Objects of one slide: `shape 1, shape 2 of slide 5`.
    tails = set(name.partition(' of ')[2] for name in names)
    if len(tails) == 1:
        return '%s of %s' % (', '.join(name.partition(' of ')[0] for name in names), tails.pop())
    return ', '.join(names)


def show_text(show, exit_password):
    """How the slideshow plays, when that is not the usual way: None if it is."""
    show = dict(zip(SHOW_KEYS, show or [])) if isinstance(show, list) else (show or {})
    parts = []
    kind = show.get('presentation type')
    if kind == 'self playing':
        parts.append('self playing (each slide %g s, each build %g s)' % (show.get('transition delay') or 0, show.get('build delay') or 0))
    elif kind == 'links only':
        parts.append('links only (it moves on only by links)')
    if show.get('auto play'):
        parts.append('plays when opened')
    if show.get('auto loop'):
        parts.append('loops')
    if show.get('auto restart'):
        parts.append('restarts after %s min idle' % show.get('maximum idle duration'))
    files = show.get('soundtrack files') or []
    if files:
        parts.append('soundtrack %s (%s, volume %s%%)' % (', '.join('"%s"' % os.path.basename('%s' % name) for name in files),
                                                          show.get('soundtrack playback'), show.get('soundtrack volume')))
    if show.get('recorded'):
        parts.append('recorded (narration and timing; play it back with start, or set recorded to false to clear it)')
    if exit_password:
        parts.append('slideshows on this Mac ask for the exit password to end')
    return ('Slideshow: %s.' % '; '.join(parts)) if parts else None


def object_name(item):
    """`text item "ACME"`, `image "logo.png"`, `shape`: a master's own object, in a few words."""
    properties = item['properties']
    kind = properties.get('class', 'object')
    text = (properties.get('object text') or '').strip()
    if text:
        text = iwork.clean(text)
        return '%s "%s"' % (kind, text if len(text) <= 40 else text[:37] + '...')
    if properties.get('file name'):
        return '%s "%s"' % (kind, properties['file name'])
    return kind


def master_lines(info, read_all, slides):
    """One line per master: what it shows, its tagged placeholders, guides, and the slides using it."""
    used = {}
    for number, name in enumerate(info.get('slide masters') or []):
        used.setdefault(name, []).append(number + 1)
    if not used and read_all:
        for slide in slides:
            used.setdefault(slide.get('master'), []).append(slide['number'])
    lines = []
    for master in info.get('masters') or []:
        properties = master.get('properties') or {}
        parts = []
        shows = [label for key, label in (('title showing', 'title'), ('body showing', 'body'), ('slide number showing', 'slide number'),
                                          ('object placeholder showing', 'object placeholder')) if properties.get(key)]
        if shows:
            parts.append(', '.join(shows))
        if properties.get('layering allowed'):
            parts.append('slide objects can go behind its own')
        tagged, own = [], []
        for item, name in zip(master.get('items') or [], class_names(master.get('items') or [])):
            if item['properties'].get('placeholder tag'):
                tagged.append('"%s" (%s)' % (item['properties']['placeholder tag'], name))
            elif not (same_box(item, master.get('title box')) or same_box(item, master.get('body box'))
                      # (the slide number placeholder: empty on the master, a field on slides)
                      or (item['properties'].get('class') == 'text item' and (item['properties'].get('object text') or '').strip() in ('', '￼'))):
                own.append(object_name(item))
        if tagged:
            parts.append('placeholder%s %s' % ('s' if len(tagged) > 1 else '', ', '.join(tagged)))
        if own:
            parts.append('on every slide: %s' % ', '.join(own))
        guides = guides_text(properties)
        if guides:
            parts.append('guides %s' % guides)
        numbers = used.get(master.get('name'))
        if numbers:
            parts.append('slide%s %s' % ('s' if len(numbers) > 1 else '', number_list(numbers)))
        lines.append('- %s%s' % (master.get('name'), (': ' + '; '.join(parts)) if parts else ''))
    return lines


def prepare(slide):
    """Flatten what the script gathered for a slide into the keys the rest of this file uses."""
    properties = slide.get('slide') or {}
    for key in ('skipped', 'title showing', 'body showing', 'collapsed', 'indent level'):
        slide[key] = properties.get(key)
    base = properties.get('base slide')
    if base is not None:
        slide['master'] = getattr(base, 'name', None) or '%s' % base
    slide['notes'] = properties.get('presenter notes')
    slide['transition'] = properties.get('transition properties') or {}
    slide['background'] = background(properties)
    # A comment on an item is one of the item's comments (those on its text are its text's).
    for item, comments in zip(slide.get('items') or [], slide.get('item comments') or []):
        item['item comments'] = comments
    return slide


def render(data, arguments):
    lines = []
    add = lines.append
    info = data['info']
    masters = dict((master.get('name'), master) for master in info.get('masters') or [])
    for master in info.get('masters') or []:
        master['background'] = background(master.get('properties'))
        # What a slide shows from its master until it is changed: the master's sample texts and photos.
        items = [item for item in master.get('items') or [] if isinstance(item, dict)]
        master['items'] = [{'properties': item} for item in items]
        master['texts'] = [item.get('object text') for item in items if item.get('class') in ('text item', 'shape')]
        master['images'] = [item.get('file name') for item in items if item.get('class') == 'image']
    slides = [prepare(slide) for slide in data['slides']]
    add('# %s' % info['name'])
    add('Keynote presentation, %d slide%s, %g x %g pt%s.' % (
        info['slide count'], '' if info['slide count'] == 1 else 's', info['width'], info['height'],
        (', theme "%s"' % info['theme']) if info.get('theme') else ''))
    if info.get('password protected'):
        add('Password protected%s.' % ((' (hint: "%s")' % iwork.clean(info['password hint'])) if info.get('password hint') else ''))
    if info.get('warnings'):
        add(iwork.warnings_text(info['warnings']))
    show = show_text(info.get('show'), info.get('exit password'))
    if show:
        add(show)
    if not info.get('opened'):
        current = info.get('current slide')
        state = 'Open in Keynote'
        if getattr(current, 'name', None):
            state += '; the window shows slide %s' % current.name
        add(state + '.')
        selected = selection_text(info.get('selection'), info.get('selected text'), current)
        if selected:
            add('Selected by the user: %s' % selected)
    cut_off = []
    for slide in slides:
        items = slide.get('items') or []
        for number, (item, name) in enumerate(zip(items, class_names(items))):
            if item['properties'].get('text overflows'):
                cut_off.append('slide %d object %d (%s)' % (slide['number'], number + 1, name))
    if cut_off:
        add('Text cut off (the box is too small for its text): %s. Make the box bigger or the text shorter.' % ', '.join(cut_off))
    if masters:
        read_all = slides and slides[0]['number'] == 1 and len(slides) == info['slide count']
        add('Masters:')
        lines.extend(master_lines(info, read_all, slides))
    add('')
    for index, slide in enumerate(slides):
        head = '## Slide %d' % slide['number']
        if slide.get('master'):
            head += '  [master: %s]' % slide['master']
        if (slide.get('indent level') or 1) > 1:
            head += '  (indent level %d)' % slide['indent level']
        # (Only a slide with slides indented under it is collapsed: the next one, when it was read, says.)
        following = slides[index + 1] if index + 1 < len(slides) else None
        if slide.get('collapsed') and (following is None or (following.get('indent level') or 1) > (slide.get('indent level') or 1)):
            head += '  (collapsed: the slides indented under it move with it)'
        if slide.get('skipped'):
            head += '  (skipped)'
        add(head)
        items = slide.get('items') or []
        by_box = {}
        for item in items:
            if same_box(item, slide.get('title box')):
                by_box['title'] = item
            elif same_box(item, slide.get('body box')):
                by_box['body'] = item
        if slide.get('title showing'):
            title = by_box.get('title') or {}
            text = flat_text(title) if title.get('text') else ''
            add('Title: %s' % (iwork.clean(text) if text.strip() else '(empty placeholder: fill it, or set title showing to false)'))
        if slide.get('body showing'):
            body = by_box.get('body') or {}
            if (body.get('text') or '').strip():
                add('Body:')
                lines.extend(outline(body))
            else:
                add('Body: (empty placeholder: fill it, or set body showing to false)')
        if items:
            add('Objects:')
            lines.extend(describe_items(items, slide, masters))
        names = class_names(items)
        builds = build_lines(slide, items, names)
        if builds:
            add('Builds:')
            lines.extend(builds)
        comments = []
        for number, comment in enumerate(slide.get('comments') or []):
            position = comment.get('position') or [0, 0]
            comments.append('  - comment %d of slide %d, note at (%g, %g)%s: %s' % (
                number + 1, slide['number'], position[0], position[1],
                (' by %s' % comment['author']) if comment.get('author') else '', iwork.clean(comment.get('text'))))
        for number, (item, name) in enumerate(zip(items, names)):
            for comment in item.get('item comments') or []:
                comments.append('  - comment 1 of %s (object %d)%s: %s' % (
                    name, number + 1, (' by %s' % comment['author']) if comment.get('author') else '', iwork.clean(comment.get('text'))))
        for number, (item, name) in enumerate(zip(items, names)):
            for cell, text, author in iwork.cell_comments(item.get('cell comments'), item.get('cell comment authors'),
                                                          item['properties'].get('column count')):
                comments.append('  - comment of cell "%s" of %s (object %d)%s: %s' % (
                    cell, name, number + 1, (' by %s' % author) if author else '', iwork.clean(text)))
        for item, name in zip(items, names):
            for number, comment in enumerate(item.get('comments') or []):
                comments.append('  - comment %d of object text of %s, on "%s"%s: %s' % (
                    number + 1, name, iwork.clean('%s' % (comment.get('highlighted text') or '')),
                    (' by %s' % comment['author']) if comment.get('author') else '', iwork.clean(comment.get('text'))))
        if comments:
            add('Comments:')
            lines.extend(comments)
        own = background_key(slide.get('background'))
        inherited = background_key((masters.get(slide.get('master')) or {}).get('background'))
        if own and inherited is not None and own != inherited:
            add('Background: %s (its own; the master\'s is %s)' % (background_text(slide['background']),
                                                                    background_text(masters[slide['master']]['background'])))
        guides = guides_text(slide.get('slide'))
        if guides:
            add('Guides: %s' % guides)
        if slide.get('notes') and not arguments.no_notes:
            add('Notes: %s' % iwork.clean(slide['notes']))
        transition = slide.get('transition') or {}
        effect = transition.get('transition effect')
        if effect and effect != 'no transition effect':
            text = 'Transition: %s, %g s' % (effect, transition.get('transition duration') or 0)
            for key, say in TRANSITION_OPTIONS:
                value = (slide.get('slide') or {}).get(key)
                if value is not None and say(value):
                    text += ', %s' % say(value)
            if transition.get('automatic transition'):
                text += ', automatic after %g s' % (transition.get('transition delay') or 0)
            add(text)
        add('')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('file')
    parser.add_argument('--slides', metavar='M-N', help='only these slides (3, 3-7, 5-)')
    parser.add_argument('--json', action='store_true', help='print everything as JSON')
    parser.add_argument('--no-notes', action='store_true', help='leave out the presenter notes')
    parser.add_argument('--changes', action='store_true', help='only what changed since the last read of the deck with the same --slides')
    arguments = parser.parse_args()
    path = os.path.expanduser(arguments.file)
    if not os.path.exists(path):
        iwork.die('No such file: %s' % arguments.file)
    first, last = 1, 100000
    if arguments.slides:
        low, dash, high = arguments.slides.partition('-')
        try:
            first = int(low or 1)
            last = int(high) if high else (100000 if dash else first)
        except ValueError:
            iwork.die('--slides takes a number or a range, like 3 or 3-7.')
    iwork.check_library(APP)
    iwork.launch(APP)
    preamble, _ = iwork.document_preamble(path)
    body = BODY.replace('IW_FIRST', '%d' % first).replace('IW_LAST', '%d' % last)
    try:
        data = iwork.evaluate(APP, body, preamble, handlers=iwork.item_handler(APP))
    except iwork.ScriptError as error:
        iwork.die(iwork.describe(error))
    if not data['slides']:
        iwork.die('The presentation has %d slides; there is no slide %d.' % (data['info']['slide count'], first))
    # Every read is kept, with all of it shown, for the next --changes.
    full = argparse.Namespace(**vars(arguments))
    full.no_notes = False
    scope = ('--slides %d-%s' % (first, last if last < 100000 else '')) if arguments.slides else ''
    made_by = changes.version(os.path.join(HERE, 'read.py'), os.path.join(HERE, 'iwork.py'), os.path.join(HERE, 'changes.py'))
    whole = render(copy.deepcopy(data), full)
    if arguments.changes:
        report = changes.report(path, scope, made_by, whole)
        if report is not None:
            iwork.out(report)
            return
        iwork.out(changes.NO_EARLIER_READ % ((' with ' + scope) if scope else ''))
    else:
        changes.keep(path, scope, made_by, whole)
    if arguments.json:
        if isinstance(data['info'].get('show'), list):
            data['info']['show'] = dict(zip(SHOW_KEYS, data['info']['show']))
        iwork.out(json.dumps(data, indent=1, default=lambda value: '%s' % value, ensure_ascii=False))
    else:
        iwork.out(render(data, arguments))


if __name__ == '__main__':
    main()
