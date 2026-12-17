#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Read a Pages document as annotated text.

usage: read.py FILE [--json] [--styles] [--no-objects] [--paragraphs 10-40] [--spelling] [--changes]

Prints the document's text, paragraph by paragraph, with what a reader of
the page would see and a script needs to know:

  P12 @340 [Heading 2]  Results for **2013**
  |   |    |            |
  |   |    |            the text: **bold**, *italic*, [text](url) for links,
  |   |    |            [text]{...} for other formatting that differs from the
  |   |    |            paragraph's style (style "Name" for a character style)
  |   |    paragraph style, then anything set on the paragraph itself
  |   |    (alignment, list style and level, border, spacing ...)
  |   character offset of the paragraph in the body text (1-based)
  paragraph number: `paragraph 12 of body text of theDoc`

Marks in the text: <page break>, <column break> and <section break> at the
end of the paragraph they end, <line break>, <tab>, [^1] for a footnote or
endnote, <table of contents [styles listed; page numbers]: entry · entry …>,
<object N> for an item that is inline in the text and <anchor N> for the
place an item that moves with the text is tied to (both listed under
Objects), <page number>, <page count> and <date: the date shown> for
fields, <field> for another one; in a quote or a comment, ¶ is a return
(a paragraph's end, a new line). [text]{placeholder 2} is a template's
placeholder text, to be typed over: placeholder text 2 of the body text.
While tracked changes are pending,
[text]{deleted} is still in the text and [text]{inserted} is new.
Lines like "--- page 2 ---" say where a page (or a section) begins.

After the text come the headers and footers, footnotes, comments (on text,
objects and table cells), tracked changes, the lists in use, and the objects (shapes,
images, tables with their cells, charts) with their size, position and
placement, then the items of the section masters. "object N" is
`iWork item N of theDoc`. A text box whose text does not all show is flagged
"<- text cut off" and named under the title.

If the document is open in Pages, the open document is read as it is now,
and what the user has selected in it is shown under the title ("Selected by
the user: characters 187 thru 273 of body text (in P4–P5): ...").
A selected object is named as in the Objects list ("object 1 (image 1 of
page 1)"). --no-objects reads only the text, with its notes, comments and
changes (quicker). --styles also lists the named paragraph, character and
list styles. --spelling also lists the misspelled words of the body text,
with the spell checker's suggestions (slower).

--changes prints only what changed since the last read of the document (yours
or the user's), as lines marked + (new), - (gone), ~ (changed, with
[-old words-]{+new words+}) and > (moved), under their headings; with no
earlier read it prints all of it. Every read is kept for this, as text, in
~/Library/Caches/iwork-skills (more in changes.py).

--json prints what was gathered as JSON instead: `info` (the header: name,
page size, margins, selection), `sections` (offset, length, headers and
footers, section masters' items), `styles` (the paragraph styles'
properties), `paragraphs` (the properties of each paragraph of the body
text), `text` and `fields`, `runs` and `run text` (its attribute runs),
`pages` (where each page starts), `footnotes`, `comments`, `item comments`,
`cell comments`, `changes`, `items` (each object's `properties` and `text`,
a table's `values`, `formulas`, `row looks` and `cell comments`),
`anchors`, `overflowing`, `contents` (tables of contents), `list levels`,
`placeholders`, `misspelled`. Keys are the dictionary's property names.
"""
from __future__ import print_function, unicode_literals

import argparse
import copy
import json
import os
import re
import sys

sys.dont_write_bytecode = True    # nothing written into the skill's folder
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import iwork  # noqa: E402
import changes  # noqa: E402

APP = 'Pages'

CHARACTER_KEYS = ('font', 'size', 'color', 'bold', 'italic', 'underline type', 'strikethrough type', 'superscript',
                  'subscript', 'capitalization type', 'character background color', 'outline', 'shadow', 'tracking', 'baseline shift')
PARAGRAPH_KEYS = ('alignment', 'first line indent', 'left indent', 'right indent', 'line spacing', 'line spacing type',
                  'space before', 'space after', 'keep lines together', 'keep with next paragraph', 'start new page',
                  'paragraph background color', 'default tab spacing', 'decimal tab character')
BORDER_KEYS = ('paragraph border type', 'paragraph border color', 'paragraph border width', 'paragraph border position',
               'paragraph border offset')
# How the numbers of a list level look.
NUMBER_LABELS = {'number paren zero': '1.', 'number paren one': '(1)', 'number paren two': '1)',
                 'roman upper paren zero': 'I.', 'roman upper paren one': '(I)', 'roman upper paren two': 'I)',
                 'roman lower paren zero': 'i.', 'roman lower paren one': '(i)', 'roman lower paren two': 'i)',
                 'letter upper paren zero': 'A.', 'letter upper paren one': '(A)', 'letter upper paren two': 'A)',
                 'letter lower paren zero': 'a.', 'letter lower paren one': '(a)', 'letter lower paren two': 'a)'}
MARKS = iwork.MARKS
color_text, clean, date_text = iwork.color_text, iwork.clean, iwork.date_text

BODY = '''
set iwInfo to {|name|:name of theDoc, |body|:document body of theDoc, |page count|:(count pages of theDoc)}
set iwInfo to iwInfo & {|page width|:page width of theDoc, |page height|:page height of theDoc}
set iwInfo to iwInfo & {|margins|:{top margin, bottom margin, left margin, right margin, header margin, footer margin} of theDoc}
set iwInfo to iwInfo & {|header showing|:header showing of theDoc, |footer showing|:footer showing of theDoc, |change tracking|:change tracking of theDoc}
try
    set iwInfo to iwInfo & {|footnote type|:footnote type of theDoc, |footnote format|:footnote format of theDoc, |footnote numbering|:footnote numbering of theDoc}
    set iwInfo to iwInfo & {|password protected|:password protected of theDoc, |password hint|:password hint of theDoc, |hyphenation|:hyphenation of theDoc, |use ligatures|:use ligatures of theDoc}
end try
try
    set iwInfo to iwInfo & {|markup view|:markup view of theDoc, |warnings|:warnings of theDoc}
end try
if not iwOpened then
    try
        set iwSelection to selection of theDoc
        set iwInfo to iwInfo & {|selection|:iwSelection}
        set iwInfo to iwInfo & {|selection offset|:character offset of iwSelection, |selection length|:(count characters of iwSelection)}
    end try
    -- Selected items: which of the document's items they are (`object N`), told by class, position and size.
    try
        if class of iwSelection is list and iwSelection is not {} then
            set iwKeys to {}
            repeat with iwThing in iwSelection
                set iwThing to contents of iwThing
                set end of iwKeys to {class of iwThing, position of iwThing, width of iwThing, height of iwThing}
            end repeat
            set iwFound to {}
            repeat with iwKey in iwKeys
                set end of iwFound to missing value
            end repeat
            repeat with iwNumber from 1 to (count iWork items of theDoc)
                set iwThing to iWork item iwNumber of theDoc
                set iwKey to {class of iwThing, position of iwThing, width of iwThing, height of iwThing}
                repeat with iwSlot from 1 to (count iwKeys)
                    if item iwSlot of iwFound is missing value and item iwSlot of iwKeys = iwKey then
                        set item iwSlot of iwFound to iwNumber
                        exit repeat
                    end if
                end repeat
                if iwFound does not contain missing value then exit repeat
            end repeat
            set iwInfo to iwInfo & {|selected objects|:iwFound}
        end if
    end try
end if
set iwSections to {}
repeat with iwSectionNumber from 1 to (count sections of theDoc)
    tell section iwSectionNumber of theDoc
        set iwSectionInfo to {|length|:length of body text}
        try
            set iwSectionInfo to iwSectionInfo & {|offset|:character offset of body text}
        end try
    end tell
    if IW_FULL then
        tell section iwSectionNumber of theDoc
            set iwHeaders to {left header as text, center header as text, right header as text}
            set iwFooters to {left footer as text, center footer as text, right footer as text}
            set iwSectionInfo to iwSectionInfo & {|headers|:iwHeaders, |footers|:iwFooters, |different first page|:different first page, |page number start|:page number start}
            try
                set iwSectionInfo to iwSectionInfo & {|page number format|:page number format}
            end try
            -- The fields in the headers and footers (only those with text can have any).
            set iwSectionFields to {}
            repeat with iwPart from 1 to 6
                set iwPartFields to missing value
                if item iwPart of (iwHeaders & iwFooters) is not "" then
                    if iwPart = 1 then set iwPartFields to my iwFields(a reference to left header)
                    if iwPart = 2 then set iwPartFields to my iwFields(a reference to center header)
                    if iwPart = 3 then set iwPartFields to my iwFields(a reference to right header)
                    if iwPart = 4 then set iwPartFields to my iwFields(a reference to left footer)
                    if iwPart = 5 then set iwPartFields to my iwFields(a reference to center footer)
                    if iwPart = 6 then set iwPartFields to my iwFields(a reference to right footer)
                end if
                set end of iwSectionFields to iwPartFields
            end repeat
            set iwSectionInfo to iwSectionInfo & {|fields|:iwSectionFields}
            -- The items of its section masters, drawn on its pages behind the text.
            set iwMasters to {}
            try
                repeat with iwMaster from 1 to (count section masters)
                    set iwMasterItems to {}
                    repeat with iwNumber from 1 to (count iWork items of section master iwMaster)
                        set end of iwMasterItems to my iwDescribe(a reference to iWork item iwNumber of section master iwMaster of section iwSectionNumber of theDoc, missing value)
                    end repeat
                    set end of iwMasters to {|shown on|:shown on of section master iwMaster, |items|:iwMasterItems}
                end repeat
            end try
            set iwSectionInfo to iwSectionInfo & {|masters|:iwMasters}
        end tell
    end if
    set end of iwSections to iwSectionInfo
end repeat
-- Where the text of each page begins.
set iwPages to {}
try
    if document body of theDoc then
        repeat with iwPage from 1 to (count pages of theDoc)
            set end of iwPages to character offset of body text of page iwPage of theDoc
        end repeat
    end if
end try
set iwStyleNames to {|character|:{}, |list|:{}}
try
    set iwStyleNames to {|character|:name of every character style of theDoc, |list|:name of every list style of theDoc}
end try
set iwListLevels to {}
if IW_FULL then
    try
        set iwListLevels to properties of every list level of every list style of theDoc
    end try
end if
set iwStyles to {}
repeat with iwStyle in paragraph styles of theDoc
    set end of iwStyles to properties of iwStyle
end repeat
set iwParagraphs to {}
set iwRuns to {}
set iwRunText to {}
set iwFootnotes to {}
set iwComments to {}
set iwChanges to {}
set iwText to ""
set iwContentsList to {}
set iwBodyFields to missing value
set iwPlaceholders to {}
set iwMisspelled to {}
if document body of theDoc then
    set iwBodyFields to my iwFields(a reference to body text of theDoc)
    tell body text of theDoc
        set iwText to it as text
        set iwParagraphs to properties of every paragraph
        set iwRuns to properties of every attribute run
        set iwRunText to every attribute run
        try
            set iwPlaceholders to {character offset of every placeholder text, length of every placeholder text}
        end try
        if IW_SPELLING then set iwMisspelled to properties of every misspelled word
        repeat with iwNote in footnotes
            set end of iwFootnotes to {|offset|:character offset of iwNote, |text|:(iwNote as text)}
        end repeat
        repeat with iwComment in comments
            set end of iwComments to {|text|:text of iwComment, |author|:author of iwComment, |date|:creation date of iwComment, |offset|:character offset of highlighted text of iwComment, |about|:(highlighted text of iwComment as text)}
        end repeat
        repeat with iwChange in changes
            set end of iwChanges to {|kind|:kind of iwChange, |author|:author of iwChange, |date|:creation date of iwChange, |offset|:character offset of changed text of iwChange, |text|:(changed text of iwChange as text)}
        end repeat
    end tell
    repeat with iwNumber from 1 to (count tables of contents of theDoc)
        tell table of contents iwNumber of theDoc
            set iwContents to {|offset|:character offset, |entries|:entries}
            try
                set iwContents to iwContents & {|scope|:scope, |styles|:name of every entry style, |page numbers|:showing page numbers of every entry style}
            end try
        end tell
        set end of iwContentsList to iwContents
    end repeat
end if
-- The items of the document, in its order: those on the pages (page by page),
-- then the ones that are inline in the text. An item is read through the
-- document, where its position and size are right whether or not its page
-- has been laid out; the pages say how many of the items each has.
-- The document lists them in another order than the pages do: an item is
-- matched to its page by class, position and size.
set iwItems to {}
set iwAnchors to {}
set iwPageOf to {}
set iwPageKeys to {}
repeat with iwPage from 1 to (count pages of theDoc)
    repeat with iwThing in (get iWork items of page iwPage of theDoc)
        set end of iwPageOf to iwPage
        try
            set end of iwPageKeys to {class of iwThing, position of iwThing, width of iwThing, height of iwThing}
        on error
            set end of iwPageKeys to missing value
        end try
    end repeat
end repeat
set iwPlacements to {}
set iwOffsets to {}
set iwItemComments to {}
set iwCellComments to {}
set iwOverflowing to {}
repeat with iwNumber from 1 to (count iWork items of theDoc)
    set end of iwPlacements to placement of iWork item iwNumber of theDoc
    set end of iwOffsets to character offset of iWork item iwNumber of theDoc
end repeat
repeat with iwNumber from 1 to (count iwPlacements)
    set iwWhere to missing value
    if item iwNumber of iwPlacements is not inline then
        try
            set iwThing to iWork item iwNumber of theDoc
            set iwKey to {class of iwThing, position of iwThing, width of iwThing, height of iwThing}
            repeat with iwSlot from 1 to (count iwPageKeys)
                if item iwSlot of iwPageKeys is not missing value and item iwSlot of iwPageKeys = iwKey then
                    set iwWhere to "page " & (item iwSlot of iwPageOf)
                    set item iwSlot of iwPageKeys to missing value
                    exit repeat
                end if
            end repeat
        end try
    end if
    if item iwNumber of iwPlacements is not fixed then set end of iwAnchors to {|number|:iwNumber, |placement|:item iwNumber of iwPlacements, |offset|:item iwNumber of iwOffsets}
    if IW_FULL then
        set iwItem to my iwDescribe(a reference to iWork item iwNumber of theDoc, iwWhere)
        set end of iwItems to iwItem & {|number|:iwNumber}
    else
        try
            if text overflows of iWork item iwNumber of theDoc then set end of iwOverflowing to iwNumber
        end try
        -- (iwDescribe gathers the comments of a table's cells; here they are gathered without it.)
        try
            if class of iWork item iwNumber of theDoc is table then
                tell (get iWork item iwNumber of theDoc)
                    set iwList to comment of every cell
                    if (count (every text of iwList)) > 0 then set end of iwCellComments to {|number|:iwNumber, |properties|:{|name|:name, |column count|:column count}, |cell comments|:iwList, |cell comment authors|:comment author of every cell}
                end tell
            end if
        end try
    end if
    -- An item can have a comment of its own (a table's are on its cells).
    try
        set iwComment to properties of every comment of iWork item iwNumber of theDoc
        if iwComment is not {} then set end of iwItemComments to {|number|:iwNumber, |class|:class of iWork item iwNumber of theDoc, |comments|:iwComment}
    end try
end repeat
set iwResult to {|info|:iwInfo, |sections|:iwSections, |styles|:iwStyles, |style names|:iwStyleNames, |list levels|:iwListLevels, |paragraphs|:iwParagraphs, |runs|:iwRuns, |run text|:iwRunText, |text|:iwText, |pages|:iwPages, |footnotes|:iwFootnotes, |comments|:iwComments, |item comments|:iwItemComments, |cell comments|:iwCellComments, |changes|:iwChanges, |items|:iwItems, |anchors|:iwAnchors, |contents|:iwContentsList, |fields|:iwBodyFields, |placeholders|:iwPlaceholders, |misspelled|:iwMisspelled, |overflowing|:iwOverflowing}
if iwOpened then close theDoc saving no
return iwResult
'''

# Where the page numbers, page counts and date fields of some text are.
FIELDS_HANDLER = '''
on iwFields(iwText)
    tell application "Pages"
        using terms from script IW_LIBRARY
            try
                tell iwText
                    return {|page numbers|:character offset of every page number, |page counts|:character offset of every page count, |date offsets|:character offset of every date field, |date lengths|:length of every date field}
                end tell
            end try
            return missing value
        end using terms from
    end tell
end iwFields
'''

def name_of(value):
    """The name a style reference ends in."""
    return getattr(value, 'name', None) or (value if value else None)


def paragraph_label(properties, style_defaults):
    """The paragraph's style, and what is set on the paragraph beyond it."""
    style = name_of(properties.get('paragraph style')) or '?'
    extras = []
    defaults = style_defaults.get(style, {})
    list_style = name_of(properties.get('list style'))
    if list_style and list_style != 'None':
        extras.append('%s, level %s' % (list_style, properties.get('indent level', 1)))
        if properties.get('list number start') is not None:
            extras[-1] += ', numbered from %s' % properties['list number start']
    elif properties.get('indent level', 1) not in (1, None):
        extras.append('level %s' % properties.get('indent level'))
    border = border_text(properties)
    if border != border_text(defaults):
        extras.append(border or 'no border')
    for key in PARAGRAPH_KEYS:
        value, default = properties.get(key), defaults.get(key)
        if key == 'paragraph background color' and value is None and default and 'paragraph background color' in properties:
            extras.append('no background')
            continue
        if value is None or value == default:
            continue
        if isinstance(value, float) and isinstance(default, (int, float)) and abs(value - default) < 0.005:
            continue
        if key == 'alignment':
            extras.append(value)
        elif key == 'paragraph background color':
            extras.append('background %s' % color_text(value))
        elif isinstance(value, bool):
            if value:
                extras.append(key)
        elif key == 'line spacing type':
            extras.append('line spacing %s' % value)
        else:
            extras.append('%s %s' % (key, ('%g' % value) if isinstance(value, float) else value))
    return style, extras


def border_text(properties):
    """A paragraph's (or style's) border or rules: 'rule below 1 pt #000000'."""
    position = properties.get('paragraph border position')
    kind = properties.get('paragraph border type')
    if not position or kind in (None, 'no stroke') or not properties.get('paragraph border width'):
        return None
    text = '%s %g pt %s' % (position, properties['paragraph border width'], color_text(properties.get('paragraph border color')) or '')
    if kind != 'solid':
        text += ' ' + kind
    if properties.get('paragraph border offset'):
        text += ' offset %g' % properties['paragraph border offset']
    return text


def run_markup(text, run, base, placeholder=False):
    """One run of text with its formatting as markup."""
    for character, mark in MARKS.items():
        text = text.replace(character, mark)
    change = run.get('change')
    if not text.strip() and not change:
        return text
    # A footnote's mark is small and raised by itself.
    if text.startswith('[^') and text.endswith(']') and text.count('[') == 1:
        return text
    attributes = []
    if placeholder:
        attributes.append('placeholder %d' % placeholder)
    if change:
        attributes.append(change)
    character_style = name_of(run.get('character style'))
    if character_style and character_style != 'None':
        attributes.append('style "%s"' % character_style)
    for key in CHARACTER_KEYS:
        if key in ('bold', 'italic'):
            continue
        value, default = run.get(key), base.get(key)
        if value == default or (value is None and not default):
            continue
        if key in ('color', 'character background color'):
            if color_text(value) == color_text(default):
                continue
            attributes.append('%s=%s' % ('color' if key == 'color' else 'background', color_text(value) or 'none'))
        elif isinstance(value, bool):
            attributes.append(key if value else 'not ' + key)
        elif key in ('underline type', 'strikethrough type', 'capitalization type'):
            attributes.append(value)
        elif key == 'font':
            # Bold and italic are other fonts of the same family.
            if (value or '').split('-')[0] != (default or '').split('-')[0]:
                attributes.append('font="%s"' % value)
        elif isinstance(value, (int, float)):
            if isinstance(default, (int, float)) and abs(value - default) < 0.005:
                continue
            attributes.append('%s=%g' % (key, value))
        else:
            attributes.append('%s=%s' % (key, value))
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    middle = text.strip()
    if change:
        # Spaces deleted or inserted are part of the change: `years.[ Her successor]{deleted}`.
        lead, trail, middle = '', '', text
    if attributes:
        middle = '[%s]{%s}' % (middle, ' '.join(attributes))
    if run.get('link'):
        middle = '[%s](%s)' % (middle, run['link'])
    bold = bool(run.get('bold')) and not base.get('bold')
    italic = bool(run.get('italic')) and not base.get('italic')
    if bold and italic:
        middle = '***%s***' % middle
    elif bold:
        middle = '**%s**' % middle
    elif italic:
        middle = '*%s*' % middle
    return lead + middle + trail


def mark_objects(text, start, footnotes, inline):
    """Footnote marks and attachment characters, by their offsets."""
    if '\u000e' not in text and '￼' not in text:
        return text
    result = []
    for index, character in enumerate(text):
        offset = start + index
        if character == '\u000e':
            result.append('[^%s]' % footnotes.get(offset, '?'))
        elif character == '￼':
            result.append(inline.get(offset, '<field>'))
        else:
            result.append(character)
    return ''.join(result)


def starts(offsets, position):
    """Which of the stretches that begin at these offsets the position is in (1-based)."""
    number = 0
    for index, offset in enumerate(offsets):
        if offset is not None and offset <= position:
            number = index + 1
    return number or 1


def date_marks(text, fields):
    """{offset: (length, '<date: …>')} for the date fields of some text."""
    marks = {}
    fields = fields or {}
    for offset, length in zip(fields.get('date offsets') or [], fields.get('date lengths') or []):
        marks[offset] = (length, '<date: %s>' % clean(text[offset - 1:offset - 1 + length]))
    return marks


def field_text(text, fields):
    """A header's or footer's text with its fields marked."""
    if not fields:
        return clean(text)
    marks = dict((offset, '<page number>') for offset in fields.get('page numbers') or [])
    marks.update((offset, '<page count>') for offset in fields.get('page counts') or [])
    dates = date_marks(text, fields)
    result, offset = [], 1
    while offset <= len(text):
        if offset in dates:
            result.append(dates[offset][1])
            offset += max(1, dates[offset][0])
            continue
        result.append(marks.get(offset) or clean(text[offset - 1]))
        offset += 1
    return ''.join(result)


MARKED = re.compile(r'^\[([^\[\]]*)\]\{([^{}]*)\}$')


def merged(pieces):
    """Runs that read the same joined: [Attention]{placeholder 2}[:]{placeholder 2} as [Attention:]{placeholder 2}."""
    result = []
    for piece in pieces:
        last = MARKED.match(result[-1]) if result else None
        this = MARKED.match(piece)
        if last and this and last.group(2) == this.group(2):
            result[-1] = '[%s%s]{%s}' % (last.group(1), this.group(1), this.group(2))
        else:
            result.append(piece)
    return result


def paragraph_number(paragraphs, offset):
    """The number of the paragraph that the character at this offset is in."""
    number = 1
    for index, paragraph in enumerate(paragraphs):
        if paragraph['character offset'] > offset:
            break
        number = index + 1
    return number


def body_lines(data, arguments, style_defaults, footnote_offsets, inline):
    """The paragraphs of the body text, each with its runs."""
    lines = []
    wanted = None
    if arguments.paragraphs:
        first, _, last = arguments.paragraphs.partition('-')
        wanted = (int(first or 1), int(last or first or 10 ** 9))
    # Characters by offset, each with the run it belongs to.
    characters = {}
    for run, text in zip(data['runs'], data['run text']):
        start = run['character offset']
        for index, character in enumerate(text):
            characters[start + index] = (character, run)
    # Date fields stand as one mark; placeholder text is marked with its number.
    dates = date_marks(data.get('text') or '', data.get('fields'))
    placeholder = {}
    if data.get('placeholders'):
        for number, (offset, length) in enumerate(zip(*data['placeholders'])):
            for each in range(offset, offset + length):
                placeholder[each] = number + 1
    # Tracked changes: deleted text is still there, inserted text is marked.
    inserted = [(change['offset'], change['offset'] + len(change['text'])) for change in data['changes'] if change.get('kind') == 'insertion']
    for run in data['runs']:
        if run.get('deleted'):
            run['change'] = 'deleted'
        elif any(first <= run['character offset'] < last for first, last in inserted):
            run['change'] = 'inserted'
    section_starts = [section.get('offset') for section in data['sections']]
    page_starts = data.get('pages') or []
    full_text = data.get('text') or ''
    section_number = page_number = None
    for index, paragraph in enumerate(data['paragraphs']):
        start = paragraph['character offset']
        end = start + paragraph['length']
        style, extras = paragraph_label(paragraph, style_defaults)
        base = style_defaults.get(style, {})
        pieces = []
        current_key, current_text, current_start = None, [], start
        offset = start
        while offset < end:
            if offset in dates:
                if current_text:
                    marked = mark_objects(''.join(current_text), current_start, footnote_offsets, inline)
                    pieces.append(run_markup(marked, current_key[0] or {}, base, current_key[1]))
                    current_key, current_text = None, []
                pieces.append(dates[offset][1])
                offset += max(1, dates[offset][0])
                continue
            character, run = characters.get(offset, ('', None))
            key = (run, placeholder.get(offset))
            if current_key is None or key[0] is not current_key[0] or key[1] != current_key[1]:
                if current_text:
                    marked = mark_objects(''.join(current_text), current_start, footnote_offsets, inline)
                    pieces.append(run_markup(marked, current_key[0] or {}, base, current_key[1]))
                current_key, current_text, current_start = key, [], offset
            current_text.append(character)
            offset += 1
        if current_text:
            marked = mark_objects(''.join(current_text), current_start, footnote_offsets, inline)
            pieces.append(run_markup(marked, current_key[0] or {}, base, current_key[1]))
        pieces = merged(pieces)
        # The break that ends the paragraph, if it isn't an ordinary one.
        ending = full_text[end - 1:end]
        if ending in ('\u0005', '\u000c', '\u0004'):
            pieces.append(MARKS[ending])
        if wanted is None or wanted[0] <= index + 1 <= wanted[1]:
            if len(section_starts) > 1 and starts(section_starts, start) != section_number:
                section_number = starts(section_starts, start)
                lines.append('--- section %d ---' % section_number)
            if len(page_starts) > 1 and starts(page_starts, start) != page_number:
                page_number = starts(page_starts, start)
                lines.append('--- page %d ---' % page_number)
            label = style + ''.join('; ' + extra for extra in extras)
            lines.append('P%d @%d [%s]  %s' % (index + 1, start, label, ''.join(pieces)))
    return lines


def selection_text(data):
    """What the user has selected in the open document, as a script can address it."""
    info = data['info']
    selection = info.get('selection')
    if not selection:
        return None
    items = selection if isinstance(selection, list) else [selection]
    numbers = info.get('selected objects') or []
    texts = []
    for index, item in enumerate(items):
        text = re.sub(r' of document "[^"]*"$', '', '%s' % item)
        text = text.replace('cins next of ', 'after ').replace('cins prev of ', 'before ')
        if index < len(numbers) and numbers[index]:
            # As the Objects list names it: `object 1 (image 1 of page 1)`.
            text = 'object %d (%s)' % (numbers[index], text)
        texts.append(text)
    text = ', '.join(texts)
    if len(items) > 1:
        text = '{%s}' % text
    # Which paragraph of the body text, and the words selected.
    start = info.get('selection offset')
    match = re.match(r'(?:after|before) character (\d+) of body text$', text)
    if start is None and match:
        start = int(match.group(1))
    if start is not None and text.endswith(' of body text'):
        length = info.get('selection length') or 0
        first = last = None
        for index, paragraph in enumerate(data['paragraphs']):
            if paragraph['character offset'] <= start <= paragraph['character offset'] + paragraph['length']:
                first = index + 1
            end = start + max(length, 1) - 1
            if paragraph['character offset'] <= end <= paragraph['character offset'] + paragraph['length']:
                last = index + 1
                break
        if first:
            text += ' (in P%d%s)' % (first, ('\u2013P%d' % last) if last and last != first else '')
        if length:
            words = changed_text(data, start, length)
            text += ': "%s"' % (words if len(words) <= 120 else words[:117] + '...')
    return text


def changed_text(data, start, length):
    """Some of the body text on one line, with pending tracked changes marked as in the paragraphs."""
    text = data.get('text') or ''
    states = {}
    for run, run_text in zip(data.get('runs') or [], data.get('run text') or []):
        if run.get('deleted'):
            for offset in range(run['character offset'], run['character offset'] + len(run_text)):
                states[offset] = 'deleted'
    for change in data.get('changes') or []:
        if change.get('kind') == 'insertion':
            for offset in range(change['offset'], change['offset'] + len(change.get('text') or '')):
                states[offset] = 'inserted'
    pieces, current, stretch = [], None, []
    for offset in range(start, start + length):
        state = states.get(offset)
        if state != current and stretch:
            pieces.append(('[%s]{%s}' % (clean(''.join(stretch)), current)) if current else clean(''.join(stretch)))
            stretch = []
        current = state
        stretch.append(text[offset - 1:offset])
    if stretch:
        pieces.append(('[%s]{%s}' % (clean(''.join(stretch)), current)) if current else clean(''.join(stretch)))
    return ''.join(pieces)


def cell_comment_lines(data):
    """The comments of the cells of the tables, as `- comment of cell "B3" of table "Costs" (object 2) by …: …`."""
    lines = []
    tables = [item for item in data['items'] if item.get('cell comments')] + list(data.get('cell comments') or [])
    for table in sorted(tables, key=lambda entry: entry['number']):
        properties = table.get('properties') or {}
        for cell, text, author in iwork.cell_comments(table.get('cell comments'), table.get('cell comment authors'), properties.get('column count')):
            lines.append('- comment of cell "%s" of table "%s" (object %d)%s: %s' % (
                cell, properties.get('name'), table['number'], (' by %s' % author) if author else '', clean(text)))
    return lines


def plural(count, noun):
    return '%d %s%s' % (count, noun, '' if count == 1 else 's')


def overflowing(data):
    """The text boxes and shapes that have more text than they show."""
    found = ['object %d' % number for number in data.get('overflowing') or []]
    for item in data['items']:
        if item['properties'].get('text overflows'):
            found.append('object %d' % item['number'])
        for inside in item.get('items') or []:
            if inside['properties'].get('text overflows'):
                found.append('a %s in object %d' % (inside['properties'].get('class'), item['number']))
    for index, section in enumerate(data['sections']):
        for number, master in enumerate(section.get('masters') or []):
            for place, item in enumerate(master.get('items') or []):
                if item['properties'].get('text overflows'):
                    found.append('item %d of section master %d of section %d' % (place + 1, number + 1, index + 1))
    return found


def contents_mark(contents):
    """<table of contents [Heading, Heading 2; page numbers]: Intro · Results>"""
    entries = [clean(entry) for entry in contents.get('entries') or []]
    listed = ' · '.join(entries[:8]) + (' · …' if len(entries) > 8 else '')
    settings = []
    styles = contents.get('styles')
    if styles is not None:
        settings.append(', '.join(styles) or 'no styles')
        numbers = contents.get('page numbers') or []
        if numbers and all(numbers):
            settings.append('page numbers')
        elif numbers and not any(numbers):
            settings.append('no page numbers')
        elif numbers:
            settings.append('page numbers for ' + ', '.join(style for style, shown in zip(styles, numbers) if shown))
    if contents.get('scope') not in (None, 'entire document'):
        settings.append(contents['scope'])
    return '<table of contents%s: %s>' % ((' [%s]' % '; '.join(settings)) if settings else '', listed or 'empty')


def level_text(level):
    """How one level of a list style labels its paragraphs: '"1."', '"a)" tiered', '"•"'."""
    kind = level.get('label type')
    if kind == 'numbered':
        style = level.get('number label style')
        return '"%s"' % NUMBER_LABELS.get(style, style or '1.') + (' tiered' if level.get('number label tiered') else '')
    if kind == 'text bullet':
        return '"%s"' % clean(level.get('text label string'))
    if kind == 'image bullet':
        return 'image bullet'
    return 'no label'


def list_lines(data):
    """The list styles the body text uses, with the labels of the levels it uses."""
    used = {}
    for paragraph in data['paragraphs']:
        name = name_of(paragraph.get('list style'))
        if name and name != 'None':
            used.setdefault(name, set()).add(paragraph.get('indent level') or 1)
    names = (data.get('style names') or {}).get('list') or []
    levels = dict(zip(names, data.get('list levels') or []))
    lines = []
    for name in names:
        if name not in used:
            continue
        own = levels.get(name) or []
        labels = ['level %d %s' % (number, level_text(own[number - 1])) for number in sorted(used[name]) if 0 < number <= len(own)]
        lines.append('- %s: %s' % (name, ', '.join(labels)))
    return lines


def render(data, arguments):
    lines = []
    add = lines.append
    info = data['info']
    margins = info['margins']
    add('# %s' % info['name'])
    kind = 'word processing' if info['body'] else 'page layout (no body text)'
    add('Pages document, %s, %d page%s. Page %g x %g pt; margins top %g, bottom %g, left %g, right %g; header %g, footer %g.' % (
        kind, info['page count'], '' if info['page count'] == 1 else 's', info['page width'], info['page height'],
        margins[0], margins[1], margins[2], margins[3], margins[4], margins[5]))
    item_comments = sum(len(entry['comments']) for entry in data.get('item comments') or [])
    cell_comments = cell_comment_lines(data)
    item_comments += len(cell_comments)
    notes = []
    if info.get('password protected'):
        notes.append('password protected' + (' (hint: "%s")' % clean(info['password hint']) if info.get('password hint') else ''))
    if info.get('change tracking'):
        notes.append('change tracking is on')
    if data['changes']:
        view = '%s' % (info.get('markup view') or 'markup')
        notes.append(plural(len(data['changes']), 'tracked change') + ('' if view == 'markup' else ' (shown %s, also in PDFs)' % (
            'as final' if view == 'final' else 'without deletions')))
    if data['comments'] or item_comments:
        notes.append(plural(len(data['comments']) + item_comments, 'comment'))
    if info.get('hyphenation'):
        notes.append('hyphenation on')
    if info.get('use ligatures') is False:
        notes.append('ligatures off')
    # What is left of a template: text and pictures to be replaced.
    placeholders = len((data.get('placeholders') or [[]])[0])
    media = [item['number'] for item in data['items'] if item['properties'].get('placeholder')]
    if placeholders or media:
        notes.append('template placeholders to replace: %s' % ', '.join(
            ([plural(placeholders, 'placeholder text')] if placeholders else []) +
            (['%s (object%s %s)' % (plural(len(media), 'media placeholder'), '' if len(media) == 1 else 's',
                                    ', '.join('%d' % number for number in media))] if media else [])))
    if notes:
        text = '; '.join(notes) + '.'
        add(text[0].upper() + text[1:])
    if info.get('warnings'):
        add(iwork.warnings_text(info['warnings']))
    cut = overflowing(data)
    if cut:
        add('Text cut off (the box is too small for its text): %s.' % ', '.join(cut))
    selected = selection_text(data)
    if selected:
        add('Selected by the user: %s' % selected)
    add('')

    style_defaults = dict((style.get('name'), style) for style in data['styles'])
    footnote_offsets = dict((note['offset'], index + 1) for index, note in enumerate(data['footnotes']))
    inline = {}
    for anchor in data.get('anchors') or []:
        if anchor.get('offset'):
            inline[anchor['offset']] = '<%s %d>' % ('object' if anchor.get('placement') == 'inline' else 'anchor', anchor['number'])
    for contents in data.get('contents') or []:
        inline[contents['offset']] = contents_mark(contents)
    fields = data.get('fields') or {}
    inline.update((offset, '<page number>') for offset in fields.get('page numbers') or [])
    inline.update((offset, '<page count>') for offset in fields.get('page counts') or [])

    if info['body']:
        add('## Body text')
        add('')
        lines.extend(body_lines(data, arguments, style_defaults, footnote_offsets, inline))
        add('')

    shown = False
    for index, section in enumerate(data['sections']):
        parts = []
        fields = section.get('fields') or [None] * 6
        for label, texts, part_fields in (('header', section.get('headers') or [], fields[:3]), ('footer', section.get('footers') or [], fields[3:])):
            if any(texts):
                parts.append('%s: left "%s" | center "%s" | right "%s"' % (
                    (label,) + tuple(field_text(text, one) for text, one in zip(texts, part_fields))))
        if section.get('page number start'):
            parts.append('page numbers start at %s' % section['page number start'])
        if section.get('page number format') not in (None, 'decimal page numbers'):
            parts.append(section['page number format'])
        if section.get('different first page'):
            parts.append('no header or footer on its first page')
        if parts:
            if not shown:
                add('## Headers and footers')
                shown = True
            add('- section %d: %s' % (index + 1, '; '.join(parts)))
    if shown:
        if not info.get('header showing'):
            add('- (headers are turned off for the document)')
        if not info.get('footer showing'):
            add('- (footers are turned off for the document)')
        add('')

    if data['footnotes']:
        heading = {'document endnotes': 'Endnotes (at the end of the document)',
                   'section endnotes': 'Endnotes (at the end of each section)'}.get(info.get('footnote type'), 'Footnotes')
        settings = []
        if info.get('footnote format') not in (None, 'arabic numerals'):
            settings.append('marked with %s' % info['footnote format'])
        if info.get('footnote numbering') not in (None, 'continuous'):
            settings.append('numbering restarts on each %s' % info['footnote numbering'].split()[-1])
        add('## %s%s' % (heading, (' - ' + ', '.join(settings)) if settings else ''))
        for index, note in enumerate(data['footnotes']):
            add('[^%d] @%d  %s' % (index + 1, note['offset'], clean(note['text'])))
        add('')
    if data['comments'] or item_comments:
        add('## Comments')
        for index, comment in enumerate(data['comments']):
            add('- comment %d @%d by %s (%s) on "%s": %s' % (
                index + 1, comment['offset'], comment['author'], date_text(comment['date']), clean(comment['about']), clean(comment['text'])))
        for entry in data.get('item comments') or []:
            for comment in entry['comments']:
                add('- comment on object %d (%s) by %s (%s): %s' % (
                    entry['number'], entry.get('class'), comment.get('author'), date_text(comment.get('creation date')), clean(comment.get('text'))))
        lines.extend(cell_comments)
        add('')
    if data['changes']:
        add('## Tracked changes')
        for index, change in enumerate(data['changes']):
            add('- change %d @%d %s by %s (%s): "%s"' % (
                index + 1, change['offset'], change['kind'], change['author'], date_text(change['date']), clean(change['text'])))
        add('')
    lists = list_lines(data) if not arguments.no_objects else []
    if lists:
        add('## Lists')
        lines.extend(lists)
        add('')
    if data['items']:
        add('## Objects')
        for item in data['items']:
            lines.extend(iwork.describe_item(item, item['number']))
        add('')
    masters = [(index, number, master) for index, section in enumerate(data['sections'])
               for number, master in enumerate(section.get('masters') or []) if master.get('items')]
    if masters:
        add('## Section masters (their items are drawn behind the text of the pages that show them)')
        for index, number, master in masters:
            add('- section master %d of section %d (%s):' % (number + 1, index + 1, master.get('shown on')))
            for place, item in enumerate(master['items']):
                described = iwork.describe_item(item, place + 1, '    ')
                described[0] = described[0].replace('- object %d: ' % (place + 1), '- item %d: ' % (place + 1), 1)
                lines.extend(described)
        add('')
    if arguments.spelling:
        words = data.get('misspelled') or []
        add('## Misspelled words in the body text (%d)' % len(words))
        text = data.get('text') or ''
        for word in words:
            offset, length = word.get('character offset'), word.get('length') or 0
            add('- P%d @%d "%s": %s' % (paragraph_number(data['paragraphs'], offset), offset, text[offset - 1:offset - 1 + length],
                                         ', '.join(word.get('suggestions') or []) or '(no suggestions)'))
        add('')
    if arguments.styles:
        names = data.get('style names') or {}
        if names.get('list'):
            add('## List styles')
            add(', '.join(names['list']))
            add('')
        if names.get('character'):
            add('## Character styles')
            add(', '.join(names['character']))
            add('')
        add('## Paragraph styles')
        for style in data['styles']:
            add('- %s: %s %g pt %s%s%s%s; %s; space before %g, after %g; line spacing %g %s%s%s' % (
                style.get('name'), style.get('font'), style.get('size') or 0, color_text(style.get('color')) or '',
                ' bold' if style.get('bold') else '', ' italic' if style.get('italic') else '', ' shadow' if style.get('shadow') else '',
                style.get('alignment'), style.get('space before') or 0, style.get('space after') or 0, style.get('line spacing') or 0,
                style.get('line spacing type'), ('; ' + border_text(style)) if border_text(style) else '',
                ('; background %s' % color_text(style['paragraph background color'])) if style.get('paragraph background color') else ''))
        add('')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.print_help = lambda file=None: iwork.out(parser.format_help())   # the help isn't ASCII
    parser.add_argument('file')
    parser.add_argument('--json', action='store_true', help='print everything as JSON')
    parser.add_argument('--styles', action='store_true', help='also list the named paragraph, character and list styles')
    parser.add_argument('--no-objects', action='store_true', help='only the text, its comments, notes and changes: no objects, headers and footers, lists or section masters (faster)')
    parser.add_argument('--paragraphs', metavar='M-N', help='only show these paragraphs of the body text')
    parser.add_argument('--spelling', action='store_true', help='also list the misspelled words of the body text (slower)')
    parser.add_argument('--changes', action='store_true', help='only what changed since the last read of the document with the same --no-objects and --spelling')
    arguments = parser.parse_args()
    path = os.path.expanduser(arguments.file)
    if not os.path.exists(path):
        iwork.die('No such file: %s' % arguments.file)
    iwork.check_library(APP)
    iwork.launch(APP)
    preamble, _ = iwork.document_preamble(path)
    body = BODY.replace('IW_FULL', 'false' if arguments.no_objects else 'true')
    body = body.replace('IW_SPELLING', 'true' if arguments.spelling else 'false')
    handlers = iwork.item_handler(APP) + FIELDS_HANDLER.replace('IW_LIBRARY', iwork.quote(iwork.library(APP)))
    try:
        data = iwork.evaluate(APP, body, preamble, handlers=handlers)
    except iwork.ScriptError as error:
        iwork.die(iwork.describe(error))
    # Every read is kept, with all of it shown, for the next --changes.
    full = argparse.Namespace(**vars(arguments))
    full.styles, full.paragraphs = True, None
    scope = ' '.join(option for option, on in (('--no-objects', arguments.no_objects), ('--spelling', arguments.spelling)) if on)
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
        iwork.out(json.dumps(data, indent=1, default=lambda value: '%s' % value, ensure_ascii=False))
    else:
        iwork.out(render(data, arguments))


if __name__ == '__main__':
    main()
