#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Read a Numbers spreadsheet as text: every sheet, table, cell and chart.

usage: read.py FILE [--sheet NAME_OR_NUMBER] [--table NAME] [--values] [--max-rows N] [--errors] [--json] [--changes]

For each sheet, every table with its size and position and its cells laid
out with their coordinates, as they are displayed; a cell with a formula is
shown as `value {=formula}`:

  ## Sheet 1 "Budget"
  print: portrait, auto fit; margins top 54, right 36, bottom 54, left 36, header 20, footer 20 pt
  footer: center "Page [page] of [pages]"
  ### Table "Expenses", 4 columns x 7 rows (1 header row, 1 footer row), at (50, 60), 392 x 132 pt, filtered
         A | B | C | (D)
    1  | Item | Jan | Feb | Total |
    2  | Rent | $1,200 | $1,200 | $2,400 {=SUM(B2:C2)} |
    3h | Old | $10 | #ERROR {=B3÷0} | $10 {=SUM(B3:C3)} |
    4f | Phone | $55 | $60 | $115 {=SUM(B4:C4)} |
    look: table style 2, Helvetica 10 pt, outline 0.35 pt #000000, alternating rows #F2F2F2
    merged: A7:B7
    hidden rows: 3 · filtered out: 4 · hidden columns: D
    formats: B2:D7 currency; A6 date and time (as typed); E2:E6 custom format "Thousands"
    fills: A1:D1 gradient #FFFFFF to #9CC3FF, 90°
    highlighting: B2:C6 number greater than 1000 → red fill
    filter: D number greater than 100 (on, rows that pass all rules)
    rich text: A6 **Note**: rent is [fixed]{color=#FF0000}
    comments: B2 by Dana: "Lease, fixed until 2016"
    formula errors: C3

`B2` of that table is `cell "B2" of table "Expenses" of sheet "Budget" of theDoc`.
A formula is shown with coordinates (`=SUM(B2:C2)`, `Inputs::B$4`), as it
can be written back, with `×` `÷` `−` `≤` `≥` `≠` for operators.
`#ERROR` is a cell whose formula has an error. A hidden row has `h` after
its number, a row the filter hides `f`, a hidden column its letter in
parentheses. A merged range shows its value in its first cell. The lines
after the grid appear only when there is something to say:
- look: the table's style, font, outline and the options that are not on.
- formats: the formats the cells show, but not `automatic`; "(as typed)"
  marks cells that have the automatic format and show one because of what
  was typed in them ("$5", "12%", a date), which a new value replaces.
  Cells with formulas follow their inputs and are left out unless they have
  a format of their own.
- fills: gradient and image fills (not plain colors).
- highlighting: conditional highlighting rules, with the cells they cover;
  a cell a rule compares with is shown as seen from the first of them, with
  "(relative)" if each cell compares with the cell as far from it ($ marks
  a column or row that stays the same: $D2 (relative) is column D of each row).
- rich text: cells whose text is formatted in parts: **bold**, *italic*,
  [text](link), [text]{...} for the rest.
- comments: each cell's comment, with who it is by. ¶ is a return in it
  (a new line); likewise in any text shown.
--values shows the underlying values (numbers unformatted, dates as
2015-03-01, true/false, durations in seconds) instead of the displayed text.

Then come the sheet's other objects, numbered as a script addresses them
(`chart 2 of sheet "Budget" of theDoc`): charts with their type, title,
the cells each series plots and what is set on them (trendlines with
their color and dash, error bars, fills, Chart Colors), axis labels that
are hidden, text boxes and shapes with their text and fills, images, and
the comments on these objects and on their text. Under each sheet's name are its print setup and its header
and footer, with [page], [pages] and [date ...] for the fields. Under the
title: the password, if the document has one.

--errors prints only the cells whose formulas have errors, and exits with
status 1 if there are any: run it after writing formulas.
--changes prints only what changed since the last read of the spreadsheet (yours
or the user's), as lines marked + (new), - (gone), ~ (changed, with
[-old words-]{+new words+}) and > (moved), under their headings; with no
earlier read it prints all of it. Every read is kept for this, as text, in
~/Library/Caches/iwork-skills (more in changes.py). Rows that only moved
(rows added above them, a sort) are not listed one by one.
--json prints everything as JSON instead: for each table `shown`, `values`,
`formulas`, `formats`, `automatic format`, `custom format names` (lists of
rows), `format runs`, `fills`, `highlight rules`, `filter rules`,
`rich text`, `comments`, `comment authors`, `errors`, `merged`, `hidden rows`,
`filtered out rows`, `hidden columns`; for each sheet its `print` setup and
`headers and footers`; for each chart its properties and series.

If the spreadsheet is open in Numbers, the open document is read as it is
now, and the user's selection and the sheet they are on are left as they were;
what they have selected is shown under the title ("Selected by the user:
range "G1:G10" of table "Monthly" of sheet "Budget"").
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

APP = 'Numbers'

# Cells whose text is formatted in parts are described up to this many per table.
RICH_LIMIT = 40

HEADER_FOOTER = ('left header', 'center header', 'right header', 'left footer', 'center footer', 'right footer')

# The page numbers, page counts and dates in a header or footer.
FIELDS = '''
        try
            tell IW_PART of iwSheet
                if (count characters) > 0 then
                    set iwPart to {|part|:"IW_PART", |page numbers|:(character offset of every page number), |page counts|:(character offset of every page count)}
                    try
                        set iwPart to iwPart & {|date offsets|:(character offset of every date field), |date lengths|:(length of every date field), |date styles|:(date style of every date field), |time styles|:(time style of every date field)}
                    end try
                    set end of iwFields to iwPart
                end if
            end tell
        end try
'''

# Reading the position of a chart or text item on a sheet that isn't showing
# made earlier versions of Numbers show that sheet and select the item, so
# what the user had selected is noted first and put back at the end.
BODY = '''
set iwInfo to {|name|:name of theDoc, |sheet count|:(count sheets of theDoc)}
try
    set iwInfo to iwInfo & {|password protected|:password protected of theDoc, |password hint|:password hint of theDoc}
end try
try
    set iwInfo to iwInfo & {|warnings|:warnings of theDoc}
end try
set iwActive to missing value
set iwSelection to missing value
try
    set iwActive to name of active sheet of theDoc
    set iwInfo to iwInfo & {|active sheet|:iwActive}
end try
if not iwOpened then
    try
        set iwSelection to selection of theDoc
        set iwInfo to iwInfo & {|selection|:iwSelection}
    end try
end if
if IW_FULL then
    try
        set iwInfo to iwInfo & {|paper|:paper name of theDoc, |page size|:{page width of theDoc, page height of theDoc}, |prints all sheets|:prints all sheets of theDoc}
        set iwInfo to iwInfo & {|printer|:target printer of theDoc}
    end try
    try
        set iwInfo to iwInfo & {|custom formats|:properties of every custom format of theDoc}
    end try
end if
set iwSheets to {}
repeat with iwIndex from 1 to (count sheets of theDoc)
    set iwSheet to sheet iwIndex of theDoc
    set iwRecord to {|number|:iwIndex, |name|:name of iwSheet}
    if IW_FULL then
        try
            set iwRecord to iwRecord & {|print|:properties of iwSheet}
        end try
        set iwFields to {}
IW_FIELDS
        set iwRecord to iwRecord & {|fields|:iwFields}
    end if
    set iwTables to {}
    repeat with iwTable in tables of iwSheet
        tell iwTable
            set iwOne to {|properties|:properties}
            set iwOne to iwOne & {|shown|:formatted value of cell range, |values|:value of cell range, |formulas|:coordinate formula of cell range}
            try
                set iwOne to iwOne & {|error list|:formula error of every cell}
            end try
            try
                set iwOne to iwOne & {|format list|:format of every cell}
            end try
            try
                set iwList to comment of every cell
                set iwOne to iwOne & {|comment list|:iwList}
                if (count (every text of iwList)) > 0 then set iwOne to iwOne & {|comment author list|:comment author of every cell}
            end try
            set iwMerged to {}
            try
                set iwMerged to name of every merged range
            end try
            set iwOne to iwOne & {|merged|:iwMerged}
            try
                set iwOne to iwOne & {|hidden rows|:(address of every row whose hidden is true), |hidden columns|:(address of every column whose hidden is true)}
            end try
            if IW_FULL then
                try
                    if filtered then set iwOne to iwOne & {|filtered out|:(address of every row whose filtered out is true)}
                end try
                try
                    set iwOne to iwOne & {|automatic list|:automatic format of every cell}
                    set iwList to custom format name of every cell
                    if (count (every text of iwList)) > 0 then set iwOne to iwOne & {|custom list|:iwList}
                end try
                try
                    set iwList to background fill type of every cell
                    if iwList contains gradient fill or iwList contains advanced gradient fill or iwList contains image fill or iwList contains advanced image fill then set iwOne to iwOne & {|fill list|:iwList}
                end try
                try
                    set iwFilterRules to properties of every filter rule
                    if iwFilterRules is not {} then set iwOne to iwOne & {|filter rules|:iwFilterRules, |column names|:name of every column}
                end try
                -- Conditional highlighting: for each column that has rules, the rules
                -- of the column and the conditions of each of its cells.
                set iwRules to {}
                try
                    set iwColumnRules to condition of every highlight rule of every column
                    repeat with iwColumn from 1 to (count iwColumnRules)
                        if (count item iwColumn of iwColumnRules) > 0 then set end of iwRules to {iwColumn, properties of every highlight rule of column iwColumn, condition of every highlight rule of every cell of column iwColumn}
                    end repeat
                end try
                set iwOne to iwOne & {|highlight rules|:iwRules}
                -- The attribute runs of the cells of the columns that have text below
                -- the header rows, and of the header cells of the others.
                set iwRuns to {}
                try
                    set iwHeaderRows to header row count
                    set iwRowCount to row count
                    repeat with iwColumn from 1 to column count
                        try
                            set iwCount to 0
                            if iwHeaderRows < iwRowCount then set iwCount to count (every text of (items (iwHeaderRows + 1) thru -1 of (get value of column iwColumn)))
                            if iwCount > 0 then
                                set end of iwRuns to {iwColumn, every attribute run of object text of every cell of column iwColumn}
                            else if iwHeaderRows > 0 then
                                set end of iwRuns to {iwColumn, every attribute run of object text of cells 1 thru iwHeaderRows of column iwColumn}
                            end if
                        end try
                    end repeat
                end try
                set iwOne to iwOne & {|run lists|:iwRuns}
            end if
        end tell
        set end of iwTables to iwOne
    end repeat
    set iwItems to {}
    set iwCharts to {}
    if IW_FULL then
        repeat with iwNumber from 1 to (count iWork items of iwSheet)
            set iwClass to class of iWork item iwNumber of iwSheet
            -- The comments of an item (one at most), and of its text.
            set iwComments to {}
            if iwClass is not table then
                try
                    set iwComments to {|item comments|:properties of every comment of (get iWork item iwNumber of iwSheet)}
                end try
                if iwClass is shape or iwClass is text item then
                    try
                        set iwComments to iwComments & {|text comments|:properties of every comment of object text of (get iWork item iwNumber of iwSheet)}
                    end try
                end if
            end if
            if iwClass is chart then
                set end of iwItems to {|chart|:(count iwCharts) + 1} & iwComments
            else if iwClass is not table then
                set end of iwItems to (my iwDescribe(a reference to iWork item iwNumber of iwSheet, missing value)) & iwComments
            end if
            if iwClass is chart then
                set iwChart to chart ((count iwCharts) + 1) of iwSheet
                set iwOne to {|properties|:properties of iwChart}
                set iwSeries to {}
                repeat with iwNumber2 from 1 to (count series of iwChart)
                    set end of iwSeries to properties of series iwNumber2 of iwChart
                end repeat
                set iwOne to iwOne & {|series|:iwSeries}
                try
                    set iwOne to iwOne & {|value axis|:properties of value axis of iwChart}
                end try
                try
                    set iwOne to iwOne & {|category axis|:properties of category axis of iwChart}
                end try
                try
                    set iwOne to iwOne & {|second value axis|:properties of second value axis of iwChart}
                end try
                try
                    set iwOne to iwOne & {|plot area fill|:properties of plot area fill of iwChart}
                end try
                try
                    set iwOne to iwOne & {|legend fill|:properties of legend fill of iwChart}
                end try
                set end of iwCharts to iwOne
            end if
        end repeat
    end if
    set end of iwSheets to iwRecord & {|tables|:iwTables, |items|:iwItems, |charts|:iwCharts}
end repeat
if iwOpened then
    close theDoc saving no
else
    try
        if iwActive is not missing value and name of active sheet of theDoc is not iwActive then set active sheet of theDoc to sheet iwActive of theDoc
    end try
    try
        if iwSelection is not missing value and selection of theDoc is not iwSelection then set selection of theDoc to iwSelection
    end try
end if
return {|info|:iwInfo, |sheets|:iwSheets}
'''

# What there is to know about some places, each {kind, sheet, table, cell or column}:
# "cell", the properties of a cell (the first of a run of pop-up menus, sliders,
# numeral systems, gradient or image fills); "runs", the attribute runs of a
# cell's text; "rules", the highlighting rules of each cell of a column.
DETAILS = '''
set iwAnswers to {}
repeat with iwSpot in %s
    try
        set iwKind to item 1 of iwSpot
        tell table (item 3 of iwSpot) of sheet (item 2 of iwSpot) of theDoc
            if iwKind is "cell" then
                set end of iwAnswers to properties of cell (item 4 of iwSpot)
            else if iwKind is "runs" then
                set end of iwAnswers to properties of every attribute run of object text of cell (item 4 of iwSpot)
            else
                set end of iwAnswers to properties of every highlight rule of every cell of column (item 4 of iwSpot)
            end if
        end tell
    on error
        set end of iwAnswers to missing value
    end try
end repeat
if iwOpened then close theDoc saving no
return iwAnswers
'''

FILLS = ('gradient fill', 'advanced gradient fill', 'image fill', 'advanced image fill')
DETAILED_FORMATS = ('pop up menu', 'numeral system', 'slider', 'stepper')
RUN_KEYS = ('font', 'size', 'color', 'underline type', 'strikethrough type', 'superscript', 'subscript',
            'character background color', 'baseline shift', 'capitalization type')


def value_text(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, float):
        return '%g' % value if abs(value) < 1e15 and value == float('%g' % value) else repr(value)
    if hasattr(value, 'strftime'):
        return value.strftime('%Y-%m-%d %H:%M:%S').replace(' 00:00:00', '')
    return '%s' % value


def address(row, column):
    """Zero-based row and column as B2."""
    return '%s%d' % (iwork.column_name(column + 1), row + 1)


def grid(flat, rows):
    """A flat list of one value per cell, row by row, as a list of rows."""
    if not flat or not rows:
        return None
    width = len(rows[0])
    if width == 0 or len(flat) != width * len(rows):
        return None
    return [flat[start:start + width] for start in range(0, len(flat), width)]


def spans(numbers):
    """[3, 4, 5, 9] as ['3-5', '9']."""
    parts = []
    numbers = sorted(numbers)
    index = 0
    while index < len(numbers):
        end = index
        while end + 1 < len(numbers) and numbers[end + 1] == numbers[end] + 1:
            end += 1
        parts.append('%d' % numbers[index] if end == index else '%d-%d' % (numbers[index], numbers[end]))
        index = end + 1
    return parts


def key_runs(keys):
    """The cells of a grid whose key is not None, as [(range name, key, (row, column) of its first cell)]:
    runs down each column, joined across neighbouring columns that have the same run."""
    if not keys:
        return []
    runs = []       # [first column, last column, first row, last row, key]
    for column in range(len(keys[0])):
        row = 0
        while row < len(keys):
            key = keys[row][column]
            end = row
            while end + 1 < len(keys) and keys[end + 1][column] == key:
                end += 1
            if key is not None:
                for run in runs:
                    if run[1] == column - 1 and run[2:4] == [row, end] and run[4] == key:
                        run[1] = column
                        break
                else:
                    runs.append([column, column, row, end, key])
            row = end + 1
    result = []
    for first_column, last_column, first_row, last_row, key in runs:
        name = address(first_row, first_column)
        if (first_column, first_row) != (last_column, last_row):
            name += ':' + address(last_row, last_column)
        result.append((name, key, (first_row, first_column)))
    return result


def column_number(name):
    number = 0
    for letter in name:
        number = number * 26 + ord(letter) - ord('A') + 1
    return number


def cell_order(name):
    """A sort key for B12: by row, then column."""
    return int(re.sub(r'\D', '', name) or 0), column_number(re.sub(r'\d', '', name))


def color_text(color):
    return iwork.color_text(color) if isinstance(color, list) else None


def format_grid(table):
    """A key for each cell, saying what format it shows when it isn't automatic."""
    formats = table.get('formats')
    if not formats:
        return None
    automatic = table.get('automatic format') or []
    customs = table.get('custom format names') or []
    formulas = table.get('formulas') or []
    header_rows = table['properties'].get('header row count') or 0
    header_columns = table['properties'].get('header column count') or 0
    keys = []
    for row_index, row in enumerate(formats):
        line = []
        for column_index, kind in enumerate(row):
            custom = customs[row_index][column_index] if row_index < len(customs) else None
            own = not (automatic[row_index][column_index] if row_index < len(automatic) else False)
            formula = formulas[row_index][column_index] if row_index < len(formulas) else None
            key = None
            if custom:
                key = 'custom format %s' % iwork.quote(custom)
            elif kind and kind != 'automatic':
                key = kind
            if key and not own:
                # Shown so because of what was typed, or (for a formula) because of its inputs.
                key = None if formula else key + ' (as typed)'
            # The text format is what header cells have.
            if key == 'text' and (row_index < header_rows or column_index < header_columns):
                key = None
            line.append(key)
        keys.append(line)
    return keys


def rule_value(value, here, own, fixed=False):
    """A value a rule compares with, as a key: a cell is kept as its distance from the cell of the rule,
    or as itself if it is the same from every cell (fixed), and the table it is in, if it is another."""
    if isinstance(value, iwork.Reference) and value.kind == 'cell' and value.name:
        # $D2: the column is fixed (Preserve Column), the row as far from each cell.
        match = re.match(r'^(\$?)([A-Z]+)(\$?)(\d+)$', '%s' % value.name)
        other = re.search(r' of table ("(?:[^"\\]|\\.)*"|\d+)', value)
        if match:
            where = other.group(1) if other and other.group(1) not in own else None
            if fixed or (match.group(1) and match.group(3)):
                return ('fixed cell', '%s' % value.name, where)
            column = ('$', match.group(2)) if match.group(1) else column_number(match.group(2)) - 1 - here[1]
            row = ('$', match.group(4)) if match.group(3) else int(match.group(4)) - 1 - here[0]
            return ('cell', column, row, where)
    if isinstance(value, list):
        return tuple(value)
    return value


def rule_key(rule, here, own, fixed=()):
    return tuple((key, rule_value(rule.get(key), here, own, (rule.get('condition'), key) in fixed))
                 for key in sorted(rule) if key != 'class')


def rule_text(rule, first, tables):
    """A highlight or filter rule in words: condition, values, style."""
    def shown(value):
        if isinstance(value, tuple) and value and value[0] == 'cell':
            column, row = value[1], value[2]
            name = ('$%s' % column[1] if isinstance(column, tuple) else iwork.column_name(first[1] + column + 1)) + (
                '$%s' % row[1] if isinstance(row, tuple) else '%d' % (first[0] + row + 1))
            table = tables.get(value[3])
            return 'cell %s%s (relative)' % ('%s::' % table if table else '', name)
        if isinstance(value, tuple) and value and value[0] == 'fixed cell':
            table = tables.get(value[2])
            return 'cell %s%s' % ('%s::' % table if table else '', value[1])
        if isinstance(value, iwork.text_type) and not isinstance(value, iwork.Reference):
            return iwork.quote(iwork.clean(value))
        return value_text(value)
    rule = dict(rule)
    text = '%s' % rule.get('condition')
    if rule.get('value') is not None:
        text += ' ' + shown(rule['value'])
    if rule.get('second value') is not None:
        text += ' and ' + shown(rule['second value'])
    if rule.get('unit'):
        text += ' ' + rule['unit']
    if rule.get('ago'):
        text += ' ago'
    style = rule.get('highlight style')
    if style is None:
        return text
    if style == 'custom':
        looks = []
        for key in ('bold', 'italic'):
            if rule.get(key):
                looks.append(key)
        if rule.get('underline type') not in (None, 'no underline'):
            looks.append(rule['underline type'])
        if rule.get('strikethrough type') not in (None, 'no strikethrough'):
            looks.append(rule['strikethrough type'])
        if rule.get('text color'):
            looks.append('text %s' % iwork.color_text(rule['text color']))
        if rule.get('background color'):
            looks.append('fill %s' % iwork.color_text(rule['background color']))
        style = 'custom: %s' % ', '.join(looks) if looks else 'custom'
    return '%s → %s' % (text, style)


def unclear_rules(entry):
    """Whether the rules of a column can't be told apart by their conditions, or compare
    with cells, which may be the same cell for all or one as far from each (their cells
    are then read one by one)."""
    rules = entry[1] or []
    conditions = [rule.get('condition') for rule in rules]
    if len(conditions) != len(set(conditions)):
        return True
    return any(isinstance(rule.get(key), iwork.Reference) for rule in rules for key in ('value', 'second value'))


def fixed_cells(column_rules):
    """The cells that the rules of the cells of a column compare with, by condition, when
    it is the same cell from every cell that has the rule (an absolute reference)."""
    seen = {}
    for rules in column_rules:
        for rule in rules or []:
            for key in ('value', 'second value'):
                value = rule.get(key)
                if isinstance(value, iwork.Reference):
                    seen.setdefault((rule.get('condition'), key), []).append('%s' % value)
    return set(spot for spot, cells in seen.items() if len(set(cells)) == 1)


def highlight_runs(table):
    """[(range name, [rule, ...], first cell, the rules as read from it)] for the cells that have
    highlighting rules; a rule's cell is the distance from the cell (see rule_value).

    Each column comes as (column, the rules of the column, the conditions of each of
    its cells), and, if its rules have the same condition, the rules of each cell."""
    columns = table.pop('highlight rules', None) or []
    cell_rules = table.pop('cell rules', {})
    if not columns:
        return []
    rows = len(table.get('shown') or [])
    width = len(table['shown'][0]) if rows else 0
    own = ('%d' % table['index'], iwork.quote(table['properties'].get('name') or ''))
    keys = [[None] * width for _ in range(rows)]
    originals = {}
    for entry in columns:
        column, union, conditions = entry[0], entry[1] or [], entry[2] or []
        if column > width:
            continue
        if column in cell_rules:
            fixed = fixed_cells(cell_rules[column] or [])
            for row_index, rules in enumerate(cell_rules[column] or []):
                if rules and row_index < rows:
                    here = (row_index, column - 1)
                    keys[row_index][column - 1] = tuple(rule_key(rule, here, own, fixed) for rule in rules)
                    originals[here] = rules
            continue
        # The rules of a column give a cell they compare with as seen from its first cell.
        by_condition = dict((rule.get('condition'), (rule_key(rule, (0, column - 1), own), rule)) for rule in union)
        for row_index, names in enumerate(conditions):
            if names and row_index < rows and all(name in by_condition for name in names):
                keys[row_index][column - 1] = tuple(by_condition[name][0] for name in names)
                originals[(row_index, column - 1)] = [by_condition[name][1] for name in names]
    return [(name, [dict(pair) for pair in key], first, originals.get(first)) for name, key, first in key_runs(keys)]


# A fill in words (cells, chart parts, shapes): shared with the other readers.
fill_text = iwork.fill_text


def format_details(kind, properties):
    """What there is to add to a run of a format: menu items, a slider's range, a numeral system's base."""
    if not isinstance(properties, dict):
        return None
    if kind == 'pop up menu':
        items = properties.get('pop up menu items') or []
        text = ', '.join(iwork.quote(iwork.clean(item)) if isinstance(item, iwork.text_type) else value_text(item) for item in items)
        if properties.get('pop up menu starts blank'):
            text += ', starts blank'
        return text or None
    if kind == 'numeral system':
        text = 'base %s' % properties.get('numeral base')
        if properties.get('base places'):
            text += ', %s places' % properties['base places']
        if properties.get('twos complement'):
            text += ", two's complement"
        return text
    if kind in ('slider', 'stepper'):
        text = '%s to %s, step %s' % (value_text(properties.get('minimum value')), value_text(properties.get('maximum value')), value_text(properties.get('increment')))
        if properties.get('control format') not in (None, 'number', 'nmbr'):
            text += ', %s' % properties['control format']
        return text
    return None


def run_markup(text, run, base):
    """One attribute run of a cell's text with what differs from the rest of the cell, as markup."""
    for character, mark in iwork.MARKS.items():
        text = text.replace(character, mark)
    if not text.strip():
        return text
    attributes = []
    for key in RUN_KEYS:
        value, default = run.get(key), base.get(key)
        if value == default or (value is None and not default):
            continue
        if key in ('color', 'character background color'):
            if color_text(value) == color_text(default):
                continue
            attributes.append('%s=%s' % ('color' if key == 'color' else 'background', color_text(value) or 'none'))
        elif key == 'font':
            # Bold and italic are other fonts of the same family.
            if (value or '').split('-')[0] != (default or '').split('-')[0]:
                attributes.append('font="%s"' % value)
        elif isinstance(value, bool):
            attributes.append(key if value else 'not ' + key)
        elif key in ('underline type', 'strikethrough type', 'capitalization type'):
            attributes.append('%s' % value)
        elif isinstance(value, (int, float)):
            if isinstance(default, (int, float)) and abs(value - default) < 0.005:
                continue
            attributes.append('%s=%g' % (key, value))
        else:
            attributes.append('%s=%s' % (key, value))
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    middle = text.strip()
    if attributes:
        middle = '[%s]{%s}' % (middle, ' '.join(attributes))
    if run.get('link'):
        middle = '[%s](%s)' % (middle, run['link'])
    bold = bool(run.get('bold')) and not base.get('bold')
    italic = bool(run.get('italic')) and not base.get('italic')
    if run.get('bold') is False and base.get('bold'):
        middle = '[%s]{not bold}' % middle
    if bold and italic:
        middle = '***%s***' % middle
    elif bold:
        middle = '**%s**' % middle
    elif italic:
        middle = '*%s*' % middle
    return lead + middle + trail


def rich_cells(table):
    """(row, column, texts of the runs), zero-based, of the cells whose text has more than one attribute run."""
    found = []
    for column, lists in table.pop('run lists', None) or []:
        for row_index, texts in enumerate(lists or []):
            if isinstance(texts, list) and len(texts) > 1:
                found.append((row_index, column - 1, texts))
    return sorted(found)


def rich_text(entry):
    """(cell, markup) for a cell whose text has several runs: markup is '' when they all
    look the same (runs also end where a paragraph does), None when they weren't read."""
    row, column, texts, runs = entry
    name = address(row, column)
    if runs is None:
        return name, None
    if len(texts) != len(runs) or not runs:
        return name, ''
    # What most of the text looks like, one attribute at a time, is the cell's own
    # look; the rest is marked.
    base = {}
    for key in RUN_KEYS + ('bold', 'italic'):
        counts, values, order = {}, {}, []
        for text, run in zip(texts, runs):
            value = run.get(key)
            look = color_text(value) if key in ('color', 'character background color') else repr(value)
            if look not in counts:
                counts[look] = 0
                values[look] = value
                order.append(look)
            counts[look] += len(text.strip())
        if order:
            # On a tie, the look the text starts with.
            base[key] = values[max(order, key=lambda look: (counts[look], -order.index(look)))]
    markup = iwork.clean(''.join(run_markup(text, run, base) for text, run in zip(texts, runs)))
    return name, '' if markup == iwork.clean(''.join(texts)) else markup


def field_text(text, fields):
    """The text of a header or footer, with [page], [pages] and [date ...] for its fields."""
    if not text:
        return ''
    if not fields:
        return text
    marks = []
    for offset in fields.get('page numbers') or []:
        marks.append((offset, 1, '[page]'))
    for offset in fields.get('page counts') or []:
        marks.append((offset, 1, '[pages]'))
    offsets = fields.get('date offsets') or []
    lengths = fields.get('date lengths') or []
    date_styles = fields.get('date styles') or []
    time_styles = fields.get('time styles') or []
    for index, offset in enumerate(offsets):
        length = lengths[index] if index < len(lengths) else 0
        styles = []
        if index < len(date_styles) and date_styles[index] not in (None, 'none'):
            styles.append('date %s' % date_styles[index])
        if index < len(time_styles) and time_styles[index] not in (None, 'none'):
            styles.append('time %s' % time_styles[index])
        marks.append((offset, length, '[%s: %s]' % (', '.join(styles) or 'date', text[offset - 1:offset - 1 + length])))
    for offset, length, mark in sorted(marks, reverse=True):
        if 1 <= offset <= len(text):
            text = text[:offset - 1] + mark + text[offset - 1 + length:]
    return text


def prepare(data):
    """Turn what the script gathered into what is printed: per table the
    grids of errors and formats, the comments, and the displayed text with
    errors marked and merged cells shown once."""
    for sheet in data['sheets']:
        fields = dict((part.get('part'), part) for part in sheet.pop('fields', None) or [])
        setup = sheet.get('print')
        if isinstance(setup, dict):
            sheet['headers and footers'] = dict((part, field_text(setup.pop(part, '') or '', fields.get(part))) for part in HEADER_FOOTER)
            for key in ('class', 'name'):
                setup.pop(key, None)
        for index, table in enumerate(sheet['tables']):
            rows = table.get('shown') or []
            table['index'] = index + 1
            errors = grid(table.pop('error list', None), rows)
            table['formats'] = grid(table.pop('format list', None), rows)
            for row in table['formats'] or []:
                # `number` and `text` come back as the four-character codes they share with classes.
                row[:] = [{'nmbr': 'number', 'ctxt': 'text'}.get(kind, kind) for kind in row]
            table['automatic format'] = grid(table.pop('automatic list', None), rows)
            table['custom format names'] = grid(table.pop('custom list', None), rows)
            fills = grid(table.pop('fill list', None), rows)
            comments = grid(table.pop('comment list', None), rows)
            authors = grid(table.pop('comment author list', None), rows)
            table['errors'] = []
            table['comments'] = {}
            table['comment authors'] = {}
            table['formula count'] = sum(1 for row in table.get('formulas') or [] for formula in row if formula)
            for row_index, row in enumerate(rows):
                for column_index in range(len(row)):
                    error = errors[row_index][column_index] if errors else None
                    if error is not None:
                        table['errors'].append(address(row_index, column_index))
                        table['formula count'] += 0 if table['formulas'][row_index][column_index] else 1
                        row[column_index] = '#ERROR'
                        table['values'][row_index][column_index] = '#ERROR'
                        if not table['formulas'][row_index][column_index]:
                            # A formula that could not be parsed is kept as what was typed.
                            table['formulas'][row_index][column_index] = '=' + error
                    comment = comments[row_index][column_index] if comments else None
                    if comment:
                        table['comments'][address(row_index, column_index)] = comment
                        if authors and authors[row_index][column_index]:
                            table['comment authors'][address(row_index, column_index)] = authors[row_index][column_index]
            table['covered'] = set()
            for name in table.get('merged') or []:
                match = re.match(r'^([A-Z]+)(\d+):([A-Z]+)(\d+)$', name)
                if not match:
                    continue
                first_column, last_column = column_number(match.group(1)), column_number(match.group(3))
                for row_index in range(int(match.group(2)) - 1, int(match.group(4))):
                    for column_index in range(first_column - 1, last_column):
                        if (row_index, column_index) != (int(match.group(2)) - 1, first_column - 1):
                            table['covered'].add((row_index, column_index))
            table['filtered out rows'] = table.pop('filtered out', None) or []
            table['runs'] = key_runs(format_grid(table))
            fill_keys = [[kind if kind in FILLS else None for kind in row] for row in fills] if fills else None
            table['fill runs'] = key_runs(fill_keys)
            table['rich cells'] = rich_cells(table)
    return data


def details(data, preamble):
    """What is asked for in a second script, once per run of cells: the items of
    pop-up menus, the ranges of sliders, the colors of fills; the formatting of
    the cells whose text has several runs; the rules of cells that can't be told
    from the rules of their column."""
    spots = []
    for sheet in data['sheets']:
        for table in sheet['tables']:
            where = (sheet['number'], table['index'])
            for name, kind, first in table['runs']:
                if kind.split(' (')[0] in DETAILED_FORMATS:
                    spots.append(('cell', where, iwork.quote(address(*first)), table, 'format', name, kind.split(' (')[0]))
            for name, kind, first in table['fill runs']:
                spots.append(('cell', where, iwork.quote(address(*first)), table, 'fill', name, kind))
            for index, (row, column, texts) in enumerate(table['rich cells'][:RICH_LIMIT]):
                spots.append(('runs', where, iwork.quote(address(row, column)), table, 'runs', index, None))
            for entry in table.get('highlight rules') or []:
                if unclear_rules(entry):
                    spots.append(('rules', where, '%d' % entry[0], table, 'rules', entry[0], None))
    if not spots:
        return
    script = DETAILS % ('{' + ', '.join('{"%s", %d, %d, %s}' % (spot[0], spot[1][0], spot[1][1], spot[2]) for spot in spots) + '}')
    try:
        answers = iwork.evaluate(APP, script, preamble)
    except iwork.ScriptError:
        return
    for spot, answer in zip(spots, answers or []):
        table, kind, name = spot[3], spot[4], spot[5]
        if kind == 'format':
            text = format_details(spot[6], answer)
            if text:
                table.setdefault('format details', {})[name] = text
        elif kind == 'fill':
            table.setdefault('fill details', {})[name] = fill_text(answer, 'background color') or spot[6]
        elif kind == 'runs':
            table.setdefault('rich runs', {})[name] = answer if isinstance(answer, list) else None
        elif isinstance(answer, list):
            table.setdefault('cell rules', {})[name] = answer


def finish(data):
    """The highlighting and the rich text of each table, once all is read."""
    for sheet in data['sheets']:
        for table in sheet['tables']:
            table['highlight runs'] = highlight_runs(table)
            runs = table.pop('rich runs', {})
            table['rich text'] = [rich_text((row, column, texts, runs.get(index))) for index, (row, column, texts) in enumerate(table.pop('rich cells', []))]


_REFERENCE = re.compile(r'^(?:range|cell|column|row) (?:"((?:[^"\\]|\\.)*)"|(\d+)) of table (?:"((?:[^"\\]|\\.)*)"|(\d+)) of sheet (?:"((?:[^"\\]|\\.)*)"|(\d+))')


def reference_parts(reference, data):
    """(sheet name, table name, cells) of a reference to cells, or None."""
    match = _REFERENCE.match('%s' % reference)
    if not match:
        return None
    cells = iwork.unquote('"%s"' % match.group(1)) if match.group(1) is not None else match.group(2)
    sheet = None
    for candidate in data['sheets']:
        if (match.group(6) and candidate['number'] == int(match.group(6))) or (match.group(5) is not None and candidate['name'] == match.group(5)):
            sheet = candidate
    if sheet is None:
        return None
    table_name = match.group(3)
    if match.group(4):
        number = int(match.group(4))
        if not 1 <= number <= len(sheet['tables']):
            return None
        table_name = sheet['tables'][number - 1]['properties'].get('name')
    return sheet['name'], table_name, cells


def reference_text(reference, data, here):
    """A reference to cells as a formula would write it: Table::B2:B9, with the sheet if it is another."""
    if reference is None:
        return None
    references = reference if isinstance(reference, list) else [reference]
    parts = [reference_parts(one, data) for one in references]
    if not parts or any(part is None for part in parts):
        return ', '.join('%s' % one for one in references)
    # Single cells in a row or a column (a pie's wedges) read better as one range.
    cells = [part[2] for part in parts]
    if len(parts) > 1 and len(set(part[:2] for part in parts)) == 1:
        spots = [re.match(r'^([A-Z]+)(\d+)$', cell) for cell in cells]
        if all(spots):
            columns = [column_number(spot.group(1)) for spot in spots]
            rows = [int(spot.group(2)) for spot in spots]
            steps = set(zip([b - a for a, b in zip(columns, columns[1:])], [b - a for a, b in zip(rows, rows[1:])]))
            if steps in ({(0, 1)}, {(1, 0)}):
                cells = ['%s:%s' % (cells[0], cells[-1])]
                parts = parts[:1]
    texts = []
    for part, cell in zip(parts, cells):
        prefix = part[1] if part[0] == here else '%s::%s' % (part[0], part[1])
        texts.append('%s::%s' % (prefix, cell))
    return ', '.join(texts)


def label_format(properties):
    """The format of the labels of an axis or a series, when it isn't the data's."""
    if properties.get('custom format name'):
        return 'custom format %s' % iwork.quote(properties['custom format name'])
    kind = {'nmbr': 'number'}.get(properties.get('format'), properties.get('format'))
    if kind not in (None, 'automatic'):
        return 'format %s' % kind
    return None


def error_bars_text(one, prefix, data, here):
    setting = one.get(prefix + 'error bars')
    if setting in (None, 'no error bars'):
        return None
    kind = one.get(prefix + 'error bar kind')
    text = '%serror bars %s, %s' % (prefix, setting, kind)
    if kind == 'percentage':
        text += ' %g%%' % (one.get(prefix + 'error bar percentage') or 0)
    elif kind == 'fixed value':
        text += ' %g' % (one.get(prefix + 'error bar fixed value') or 0)
    elif kind == 'standard deviation':
        text += ' %g' % (one.get(prefix + 'error bar deviations') or 0)
    elif kind == 'custom values':
        cells = [reference_text(one.get(prefix + key), data, here) for key in ('positive errors reference', 'negative errors reference')]
        text += ' %s' % ' / '.join(cell for cell in cells if cell)
    return text


def series_notes(one, kind, data, here):
    """What is set on a series, as [(group, text)]: the group of a fill is "fill" and its kind."""
    notes = []
    if one.get('series type') and one['series type'] != kind:
        notes.append(one['series type'])
    if one.get('on second value axis'):
        notes.append('second value axis')
    if one.get('value labels showing'):
        notes.append('value labels' + (' %s' % one['value label position'] if one.get('value label position') else ''))
    text = label_format(one)
    if text:
        notes.append(text)
    if one.get('trendline') not in (None, 'no trendline'):
        text = one['trendline']
        if one['trendline'] == 'polynomial trendline':
            text += ' order %s' % one.get('trendline order')
        elif one['trendline'] == 'moving average':
            text += ' period %s' % one.get('trendline period')
        shows = [word for key, word in (('trendline equation showing', 'equation'), ('trendline r squared showing', 'R²')) if one.get(key)]
        if shows:
            text += ' with ' + ' and '.join(shows)
        # Its line: a trendline is drawn in its series' color unless given its own.
        color = color_text(one.get('trendline color'))
        near = lambda first, second: (isinstance(first, list) and isinstance(second, list)
                                      and max(abs(a - b) for a, b in zip(first[:3], second[:3])) <= 2000)
        if color and any(near(one.get('trendline color'), one.get(key)) for key in ('stroke color', 'fill color')):
            color = "the series' color"
        stroke = ' '.join(part for part in (('%g pt' % one['trendline width']) if one.get('trendline width') else None,
                                            one.get('trendline stroke type')) if part)
        line = [part for part in (color, stroke) if part]
        if line:
            text += ', ' + ', '.join(line)
        notes.append(text)
    for prefix in ('', 'x '):
        text = error_bars_text(one, prefix, data, here)
        if text:
            notes.append(text)
    if one.get('opacity') not in (None, 100):
        notes.append('opacity %s%%' % one['opacity'])
    notes = [(text, text) for text in notes]
    if one.get('background fill type') == 'color fill' and one.get('fill color'):
        # A color of its own (or of the chart's colors): said for each series, unless all have it.
        text = 'fill %s' % color_text(one['fill color'])
        notes.append(('color ' + text, text))
    elif one.get('background fill type') != 'color fill':
        text = fill_text(one)
        if text:
            notes.append(('fill %s' % (one.get('background fill type') or 'texture'), text))
    return notes


FILL_PLURALS = {'gradient fill': 'gradient fills', 'advanced gradient fill': 'advanced gradient fills',
                'image fill': 'image fills', 'advanced image fill': 'advanced image fills', 'texture': 'textures'}


def shared_notes(all_notes):
    """What every series has (said once for the chart), and what is left for each:
    the same kind of fill on every series (a chart style's gradients) counts as shared."""
    if len(all_notes) < 2:
        return [], [[text for _, text in notes] for notes in all_notes]
    sets = [set(group for group, _ in notes) for notes in all_notes]
    shared = set.intersection(*sets)
    fills = set(next((group for group, _ in notes if group.startswith('fill ')), None) for notes in all_notes)
    common = [text for group, text in all_notes[0] if group in shared and not group.startswith('fill ')]
    if len(fills) == 1 and None not in fills:
        common.append(FILL_PLURALS.get(fills.pop()[5:], 'fills'))
        shared.update(group for notes in all_notes for group, _ in notes if group.startswith('fill '))
    return common, [[text for group, text in notes if group not in shared] for notes in all_notes]


def describe_chart(chart, number, data, here):
    properties = chart['properties']
    kind = properties.get('chart type') or 'chart'
    head = '- chart %d "%s" (%s%s)' % (number, iwork.clean(properties.get('title') or ''), kind, '' if properties.get('title showing') else ', title hidden')
    position = properties.get('position')
    if position:
        head += ', at (%g, %g)' % (position[0], position[1])
    head += ', %g x %g pt' % (properties.get('width') or 0, properties.get('height') or 0)
    if properties.get('locked'):
        head += ', locked'
    lines = [head]
    series = chart.get('series') or []
    names = [one.get('name reference') for one in series]
    values = [one.get('values reference') for one in series]
    wedges = kind in ('pie chart', 'three D pie chart') and len(series) > 1
    common, own_notes = shared_notes([series_notes(one, kind, data, here) for one in series])
    if wedges:
        line = '    %d wedges (one series each)' % len(series)
        if all(name is not None for name in names):
            line += ': names %s' % reference_text(names, data, here)
        if all(value is not None for value in values):
            line += ', values %s' % reference_text(values, data, here)
        else:
            line += ', values %s' % ', '.join(value_text((one.get('values') or [None])[0]) for one in series)
        lines.append(line)
        # What is set on single wedges.
        for index, one in enumerate(series):
            if own_notes[index]:
                lines.append('    wedge %d "%s": %s' % (index + 1, iwork.clean(one.get('name') or ''), '; '.join(own_notes[index])))
    else:
        labels = reference_text(properties.get('category labels reference'), data, here)
        if labels and kind not in ('scatter chart', 'bubble chart', 'interactive scatter chart', 'interactive bubble chart'):
            lines.append('    categories: %s' % labels)
        for index, one in enumerate(series):
            line = '    series %d "%s": ' % (index + 1, iwork.clean(one.get('name') or ''))
            if one.get('values reference') is not None:
                line += reference_text(one['values reference'], data, here)
            else:
                shown = [value_text(value) for value in (one.get('values') or [])]
                line += 'values ' + ', '.join(shown[:12]) + (', ...' if len(shown) > 12 else '')
            if one.get('x values reference') is not None:
                line += ' against x %s' % reference_text(one['x values reference'], data, here)
            if one.get('size values reference') is not None:
                line += ', sizes %s' % reference_text(one['size values reference'], data, here)
            if own_notes[index]:
                line += ' (%s)' % '; '.join(own_notes[index])
            lines.append(line)
    extras = []
    if common:
        extras.append('every %s: %s' % ('wedge' if wedges else 'series', ', '.join(common)))
    for key, label in (('value axis', 'value axis'), ('category axis', 'category axis'), ('second value axis', 'second value axis')):
        axis = chart.get(key)
        if not isinstance(axis, dict):
            continue
        notes = []
        if axis.get('title showing') and axis.get('title'):
            notes.append('"%s"' % iwork.clean(axis['title']))
        if axis.get('minimum value') is not None or axis.get('maximum value') is not None:
            notes.append('%s to %s' % (value_text(axis.get('minimum value')) or 'auto', value_text(axis.get('maximum value')) or 'auto'))
        if axis.get('scale type') not in (None, 'linear scale'):
            notes.append(axis['scale type'])
        text = label_format(axis)
        if text:
            notes.append(text)
        if axis.get('labels showing') is False:
            notes.append('labels hidden')
        if notes:
            extras.append('%s %s' % (label, ' '.join(notes)))
    legend = properties.get('legend position')
    if properties.get('legend showing') and legend:
        extras.append('legend at (%g, %g)' % (legend[0], legend[1]))
    elif not properties.get('legend showing'):
        extras.append('no legend')
    if properties.get('group by') == 'chart row' and not wedges:
        extras.append('series are rows')
    for key in ('chart colors', 'chart images', 'chart textures'):
        if properties.get(key) is not None:
            extras.append('%s %s' % (key, iwork.quote('%s' % properties[key])))
    if properties.get('background fill type') not in (None, 'no fill'):
        extras.append('background %s' % (fill_text(properties, 'background color') or properties['background fill type']))
    for key, label in (('plot area fill', 'plot area'), ('legend fill', 'legend')):
        text = fill_text(chart.get(key))
        if text:
            extras.append('%s %s' % (label, text))
    for key, label in (('plot area opacity', 'plot area'), ('legend opacity', 'legend')):
        if properties.get(key) not in (None, 100):
            extras.append('%s opacity %s%%' % (label, properties[key]))
    if (properties.get('stroke width') or 0) > 0 and properties.get('stroke type') not in (None, 'no stroke'):
        extras.append('border %g pt %s' % (properties['stroke width'], color_text(properties.get('stroke color')) or ''))
    if properties.get('pie rotation'):
        extras.append('pie rotation %g°' % properties['pie rotation'])
    if properties.get('depth') is not None:
        extras.append('3D depth %g%s' % (properties['depth'], (', %s' % properties['lighting']) if properties.get('lighting') else ''))
    if extras:
        lines.append('    ' + '; '.join(extras))
    return lines


def table_lines(table, arguments):
    """The grid of a table, with coordinates; hidden rows and columns marked."""
    rows = table['values'] if arguments.values else table['shown']
    formulas = table.get('formulas') or []
    filtered = set(table.get('filtered out rows') or [])
    hidden_rows = set(table.get('hidden rows') or []) - filtered
    hidden_columns = set(table.get('hidden columns') or [])
    lines = []
    if rows:
        width = max(len(row) for row in rows)
        letters = [iwork.column_name(index + 1) for index in range(width)]
        lines.append('       ' + ' | '.join('(%s)' % letter if index + 1 in hidden_columns else letter for index, letter in enumerate(letters)))
    for row_index, row in enumerate(rows[:arguments.max_rows]):
        cells = []
        for column_index, value in enumerate(row):
            if (row_index, column_index) in table['covered']:
                cells.append('')
                continue
            text = iwork.clean(value_text(value) if arguments.values else ('' if value is None else '%s' % value))
            formula = formulas[row_index][column_index] if row_index < len(formulas) and column_index < len(formulas[row_index]) else None
            cells.append('%s {%s}' % (text, iwork.clean(formula.replace('\n', ' '))) if formula else text)
        mark = 'f' if row_index + 1 in filtered else 'h' if row_index + 1 in hidden_rows else ' '
        lines.append('  %3d%s | %s |' % (row_index + 1, mark, ' | '.join(cells)))
    if len(rows) > arguments.max_rows:
        lines.append('  ... %d more rows (use --max-rows)' % (len(rows) - arguments.max_rows))
    return lines


def look_text(properties):
    """The table's style and the Table inspector's options that are not the usual ones."""
    parts = []
    if properties.get('table style'):
        parts.append('table style %s' % properties['table style'])
    if properties.get('font name'):
        parts.append('%s %g pt' % (properties['font name'], properties.get('font size') or 0))
    outline = properties.get('outline')
    if isinstance(outline, dict) and outline.get('stroke type') not in (None, 'no stroke'):
        text = 'outline %g pt %s' % (outline.get('stroke width') or 0, iwork.color_text(outline.get('stroke color')) or '')
        if outline.get('stroke type') != 'solid':
            text += ' ' + outline['stroke type']
        if properties.get('name outlined'):
            text += ', name outlined'
        parts.append(text)
    elif 'outline' in properties:
        parts.append('no outline')
    if properties.get('alternating rows'):
        parts.append('alternating rows %s' % (iwork.color_text(properties.get('alternating row color')) or '').strip())
    off = [word for key, word in (('horizontal gridlines', 'horizontal'), ('vertical gridlines', 'vertical'),
                                  ('header row gridlines', 'header row'), ('header column gridlines', 'header column'),
                                  ('footer row gridlines', 'footer row')) if properties.get(key) is False]
    if len(off) == 5:
        parts.append('gridlines off')
    elif off:
        parts.append('%s gridlines off' % ', '.join(off))
    if properties.get('header row count') and properties.get('header rows repeated') is False:
        parts.append('header rows repeated off')
    if properties.get('header column count') and properties.get('header columns repeated') is False:
        parts.append('header columns repeated off')
    if properties.get('auto fit rows') is False:
        parts.append('auto fit rows off')
    if properties.get('right to left'):
        parts.append('right to left')
    if properties.get('name visible') is False:
        parts.append('name hidden')
    return ', '.join(parts)


def filter_column(table, rule):
    """The letter of a filter rule's column (Numbers may name a column after its header)."""
    name = getattr(rule.get('column'), 'name', None)
    names = table.get('column names') or []
    if name in names:
        return address(0, names.index(name))[:-1]
    return name or '?'


def filter_text(table):
    rules = table.get('filter rules') or []
    if not rules:
        return None
    texts = []
    for rule in rules:
        column = filter_column(table, rule)
        text = '%s %s' % (column, rule_text(rule, (0, 0), {}))
        if rule.get('enabled') is False:
            text += ' (disabled)'
        texts.append(text)
    mode = 'all rules' if table['properties'].get('filter mode') != 'any rule' else 'any rule'
    state = 'on, rows that pass %s' % mode if table['properties'].get('filtered') else 'off'
    return '%s (%s)' % ('; '.join(texts), state)


def print_lines(sheet):
    """The sheet's Print Setup, and its header and footer."""
    setup = sheet.get('print')
    if not isinstance(setup, dict):
        return []
    parts = []
    if setup.get('page orientation'):
        parts.append(setup['page orientation'].replace(' orientation', ''))
    if setup.get('auto fit'):
        parts.append('auto fit')
    elif setup.get('content scale') is not None:
        parts.append('content scale %g%%' % setup['content scale'])
    if setup.get('page order') == 'across then down':
        parts.append('pages across then down')
    if setup.get('page number start') is not None:
        parts.append('page number start %s' % setup['page number start'])
    if setup.get('headers repeated') is False:
        parts.append('headers repeated off')
    margins = ['%s %g' % (side, setup[side + ' margin']) for side in ('top', 'right', 'bottom', 'left', 'header', 'footer') if setup.get(side + ' margin') is not None]
    line = 'print: %s' % ', '.join(parts)
    if margins:
        line += '; margins %s pt' % ', '.join(margins)
    lines = [line]
    texts = []
    for side in ('header', 'footer'):
        sides = []
        for position in ('left', 'center', 'right'):
            text = (sheet.get('headers and footers') or {}).get('%s %s' % (position, side))
            if text:
                sides.append('%s %s' % (position, iwork.quote(iwork.clean(text))))
        if sides:
            texts.append('%s: %s' % (side, ', '.join(sides)))
    if texts:
        lines.append('; '.join(texts))
    return lines


def selection_text(data):
    """What the user has selected, with the names a script uses:
    range "B2:C6" of table "Expenses" of sheet "Budget"."""
    selection = data['info'].get('selection')
    if not selection:
        return None
    items = selection if isinstance(selection, list) else [selection]
    texts = []
    for item in items:
        text = re.sub(r' of document "[^"]*"$', '', '%s' % item)
        match = re.search(r' of sheet (\d+)$', text)
        if match and int(match.group(1)) <= len(data['sheets']):
            sheet = data['sheets'][int(match.group(1)) - 1]
            text = text[:match.start()] + ' of sheet %s' % iwork.quote(sheet['name'])
            inner = re.search(r' of table (\d+) of sheet ', text)
            if inner and int(inner.group(1)) <= len(sheet['tables']):
                name = sheet['tables'][int(inner.group(1)) - 1]['properties'].get('name')
                text = text[:inner.start()] + ' of table %s' % iwork.quote(name) + text[inner.end() - len(' of sheet '):]
        texts.append(text)
    return texts[0] if len(texts) == 1 else '{%s}' % ', '.join(texts)


def listing(texts, limit=16):
    return '; '.join(texts[:limit]) + (('; ... %d more (use --json)' % (len(texts) - limit)) if len(texts) > limit else '')


def render(data, arguments):
    lines = []
    add = lines.append
    info = data['info']
    add('# %s' % info['name'])
    summary = 'Numbers spreadsheet, %d sheet%s%s.' % (
        info['sheet count'], '' if info['sheet count'] == 1 else 's',
        (', showing "%s"' % info['active sheet']) if info.get('active sheet') else '')
    if info.get('paper'):
        size = info.get('page size') or [0, 0]
        summary += ' Paper: %s, %g x %g pt' % (info['paper'], size[0] or 0, size[1] or 0)
        if info.get('printer'):
            summary += ', printer %s' % iwork.quote(info['printer'])
        if info.get('prints all sheets'):
            summary += ', prints all sheets'
        summary += '.'
    add(summary)
    if info.get('password protected'):
        add('Password protected%s.' % ((' (hint: "%s")' % iwork.clean(info['password hint'])) if info.get('password hint') else ''))
    if info.get('warnings'):
        add(iwork.warnings_text(info['warnings']))
    if info.get('custom formats'):
        add('Custom formats: %s' % '; '.join('%s (%s) %s' % (iwork.quote(one.get('name') or ''), {'nmbr': 'number', 'ctxt': 'text'}.get(one.get('format'), one.get('format')), one.get('format code')) for one in info['custom formats']))
    if info.get('selected'):
        add('Selected by the user: %s' % info['selected'])
    add('')
    for sheet in data['sheets']:
        add('## Sheet %d "%s"' % (sheet['number'], sheet['name']))
        if not arguments.table:
            lines.extend(print_lines(sheet))
        names = dict(('%d' % (number + 1), table['properties'].get('name')) for number, table in enumerate(sheet['tables']))
        names.update(dict((iwork.quote(name), name) for name in names.values()))
        for table in sheet['tables']:
            properties = table['properties']
            head = '### Table "%s", %s columns x %s rows' % (properties.get('name'), properties.get('column count'), properties.get('row count'))
            parts = []
            for key, word in (('header row count', 'header row'), ('header column count', 'header column'), ('footer row count', 'footer row')):
                if properties.get(key):
                    parts.append('%s %s%s' % (properties[key], word, '' if properties[key] == 1 else 's'))
            if parts:
                head += ' (%s)' % ', '.join(parts)
            position = properties.get('position')
            if position:
                head += ', at (%g, %g)' % (position[0], position[1])
            head += ', %g x %g pt' % (properties.get('width') or 0, properties.get('height') or 0)
            if properties.get('locked'):
                head += ', locked'
            if properties.get('filtered'):
                head += ', filtered'
            add(head)
            lines.extend(table_lines(table, arguments))
            look = look_text(properties)
            if look:
                add('    look: %s' % look)
            if table.get('merged'):
                add('    merged: %s' % ', '.join(table['merged']))
            hidden = []
            filtered = set(table.get('filtered out rows') or [])
            hidden_rows = set(table.get('hidden rows') or []) - filtered
            if hidden_rows:
                hidden.append('hidden rows: %s' % ', '.join(spans(hidden_rows)))
            if filtered:
                hidden.append('filtered out: %s' % ', '.join(spans(filtered)))
            if table.get('hidden columns'):
                hidden.append('hidden columns: %s' % ', '.join(iwork.column_name(column) for column in table['hidden columns']))
            if hidden:
                add('    ' + ' · '.join(hidden))
            runs = table.get('runs') or []
            if runs:
                texts = []
                for name, kind, _ in runs:
                    extra = (table.get('format details') or {}).get(name)
                    texts.append('%s %s%s' % (name, kind, (' (%s)' % extra) if extra else ''))
                add('    formats: %s' % listing(texts))
            if table.get('fill runs'):
                texts = ['%s %s' % (name, (table.get('fill details') or {}).get(name, kind)) for name, kind, _ in table['fill runs']]
                add('    fills: %s' % listing(texts))
            if table.get('highlight runs'):
                # Ranges with the same rules are listed together.
                ranges, order = {}, []
                for name, rules, first, _ in table['highlight runs']:
                    text = ', then '.join(rule_text(rule, first, names) for rule in rules)
                    if text not in ranges:
                        ranges[text] = []
                        order.append(text)
                    ranges[text].append(name)
                texts = ['%s %s' % (', '.join(ranges[text]), text) for text in order]
                add('    highlighting: %s' % listing(texts))
            text = filter_text(table)
            if text:
                add('    filter: %s' % text)
            rich = table.get('rich text') or []
            shown = ['%s %s' % (name, markup) for name, markup in rich if markup]
            more = [name for name, markup in rich if markup is None]
            if shown or more:
                text = listing(shown, 12)
                if more:
                    text += '%s%d more cells: %s' % ('; ' if shown else '', len(more), ', '.join(more[:20]) + (', ...' if len(more) > 20 else ''))
                add('    rich text: %s' % text)
            if table.get('comments'):
                authors = table.get('comment authors') or {}
                add('    comments: %s' % '; '.join('%s%s %s' % (cell, (' by %s:' % authors[cell]) if authors.get(cell) else '', iwork.quote(iwork.clean(text)))
                                                   for cell, text in sorted(table['comments'].items(), key=lambda pair: cell_order(pair[0]))))
            if table.get('errors'):
                add('    formula errors: %s' % ', '.join(table['errors']))
            add('')
        if sheet.get('items') and not arguments.table:
            add('### Other objects')
            counts = {}
            for item in sheet['items']:
                if 'chart' in item:
                    lines.extend(describe_chart(sheet['charts'][item['chart'] - 1], item['chart'], data, sheet['name']))
                    lines.extend(comment_lines(item))
                    continue
                kind = item['properties'].get('class', 'item')
                counts[kind] = counts.get(kind, 0) + 1
                described = iwork.describe_item(item)
                # Numbered as a script addresses it: `text item 2 of sheet "Budget" of theDoc`.
                if described and described[0].startswith('- ' + kind):
                    described[0] = '- %s %d%s' % (kind, counts[kind], described[0][2 + len(kind):])
                lines.extend(described)
                lines.extend(comment_lines(item))
            add('')
    return '\n'.join(lines)


def comment_lines(item):
    """The comment on an object, and those on its text: `    comment by Dana: …`, `    comment on "rent" by Dana: …`."""
    lines = []
    for comment in item.get('item comments') or []:
        lines.append('    comment%s: %s' % ((' by %s' % comment['author']) if comment.get('author') else '', iwork.clean(comment.get('text'))))
    for comment in item.get('text comments') or []:
        lines.append('    comment on "%s"%s: %s' % (iwork.clean('%s' % (comment.get('highlighted text') or '')),
                                                   (' by %s' % comment['author']) if comment.get('author') else '', iwork.clean(comment.get('text'))))
    return lines


def error_report(data):
    """The cells whose formulas have errors; returns (text, how many)."""
    lines = []
    total = 0
    formulas = 0
    for sheet in data['sheets']:
        for table in sheet['tables']:
            formulas += table.get('formula count', 0)
            for cell in table.get('errors') or []:
                match = re.match(r'^([A-Z]+)(\d+)$', cell)
                formula = table['formulas'][int(match.group(2)) - 1][column_number(match.group(1)) - 1]
                lines.append('%s of table "%s" of sheet "%s": %s' % (cell, table['properties'].get('name'), sheet['name'], iwork.clean(formula or '')))
                total += 1
    if total:
        lines.append('%d formula error%s in %d formula%s.' % (total, '' if total == 1 else 's', formulas, '' if formulas == 1 else 's'))
    else:
        lines.append('No formula errors in %d formula%s.' % (formulas, '' if formulas == 1 else 's'))
    return '\n'.join(lines), total


def select(data, arguments):
    """Keep only the sheets and tables asked for; stop if there are none."""
    if arguments.sheet:
        data['sheets'] = [sheet for sheet in data['sheets'] if arguments.sheet in (sheet['name'], '%d' % sheet['number'])]
        if not data['sheets']:
            iwork.die('No sheet "%s". The sheets are: %s' % (arguments.sheet, ', '.join('"%s"' % name for name in data['sheet names'])))
    if arguments.table:
        names = ['"%s"' % table['properties'].get('name') for sheet in data['sheets'] for table in sheet['tables']]
        for sheet in data['sheets']:
            sheet['tables'] = [table for table in sheet['tables'] if table['properties'].get('name') == arguments.table]
        data['sheets'] = [sheet for sheet in data['sheets'] if sheet['tables']]
        if not data['sheets']:
            iwork.die('No table "%s". The tables are: %s' % (arguments.table, ', '.join(names)))
    return data


def json_default(value):
    if isinstance(value, (set, frozenset)):
        return sorted(value)
    if hasattr(value, 'strftime'):
        return value.strftime('%Y-%m-%d %H:%M:%S').replace(' 00:00:00', '')
    return '%s' % value


def json_text(value, indent=0):
    """JSON with a list of plain values (a row of cells) on one line."""
    pad = ' ' * indent
    if isinstance(value, dict):
        if not value:
            return '{}'
        parts = ['%s %s: %s' % (pad, json.dumps('%s' % key, ensure_ascii=False), json_text(value[key], indent + 1)) for key in sorted(value)]
        return '{\n' + ',\n'.join(parts) + '\n' + pad + '}'
    if isinstance(value, (list, tuple)) and any(isinstance(element, (dict, list, tuple)) for element in value):
        return '[\n' + ',\n'.join('%s %s' % (pad, json_text(element, indent + 1)) for element in value) + '\n' + pad + ']'
    return json.dumps(value, default=json_default, ensure_ascii=False)


def json_tables(data):
    """The tables as --json gives them: what was gathered, with the runs in words."""
    for sheet in data['sheets']:
        names = dict(('%d' % (number + 1), table['properties'].get('name')) for number, table in enumerate(sheet['tables']))
        for table in sheet['tables']:
            format_details_ = table.pop('format details', {})
            table['format runs'] = [dict([('range', name), ('format', kind)] + ([('details', format_details_[name])] if name in format_details_ else [])) for name, kind, _ in table.pop('runs', [])]
            fill_details = table.pop('fill details', {})
            table['fills'] = [{'range': name, 'fill': fill_details.get(name, kind)} for name, kind, _ in table.pop('fill runs', [])]
            table['highlight rules'] = [{'range': name, 'rules': [rule_text(rule, first, names) for rule in rules], 'properties': originals}
                                        for name, rules, first, originals in table.pop('highlight runs', [])]
            for rule in table.get('filter rules') or []:
                rule['column'] = filter_column(table, rule)
            table.pop('column names', None)
            table['rich text'] = dict((name, markup) for name, markup in table.get('rich text') or [] if markup)
            for key in ('covered', 'index', 'formula count'):
                table.pop(key, None)
        sheet['items'] = [item for item in sheet['items'] if 'chart' not in item]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.print_help = lambda file=None: iwork.out(parser.format_help())   # the help isn't ASCII
    parser.add_argument('file')
    parser.add_argument('--sheet', metavar='NAME_OR_NUMBER', help='only this sheet')
    parser.add_argument('--table', metavar='NAME', help='only the tables of this name')
    parser.add_argument('--values', action='store_true', help='show underlying values instead of the displayed text')
    parser.add_argument('--max-rows', type=int, default=200, help='rows to show of each table (default 200)')
    parser.add_argument('--errors', action='store_true', help='list only the cells whose formulas have errors; exit status 1 if there are any')
    parser.add_argument('--json', action='store_true', help='print everything as JSON')
    parser.add_argument('--changes', action='store_true', help='only what changed since the last read of the document with the same --sheet and --table')
    arguments = parser.parse_args()
    arguments.sheet = iwork.u(arguments.sheet) if arguments.sheet else None
    arguments.table = iwork.u(arguments.table) if arguments.table else None
    path = os.path.expanduser(arguments.file)
    if not os.path.exists(path):
        iwork.die('No such file: %s' % arguments.file)
    iwork.check_library(APP)
    iwork.launch(APP)
    preamble, _ = iwork.document_preamble(path)
    body = BODY.replace('IW_FIELDS', ''.join(FIELDS.replace('IW_PART', part) for part in HEADER_FOOTER))
    body = body.replace('IW_FULL', 'false' if arguments.errors else 'true')
    try:
        data = iwork.evaluate(APP, body, preamble, handlers=iwork.item_handler(APP))
    except iwork.ScriptError as error:
        iwork.die(iwork.describe(error))
    data['sheet names'] = [sheet['name'] for sheet in data['sheets']]
    data['info']['selected'] = selection_text(data)     # before --sheet leaves sheets out
    data['info'].pop('selection', None)
    prepare(data)
    if arguments.errors:
        text, total = error_report(select(data, arguments))
        iwork.out(text)
        sys.exit(1 if total else 0)
    select(data, arguments)
    details(data, preamble)
    finish(data)
    # Every read is kept, with all of it shown, for the next --changes.
    full = argparse.Namespace(**vars(arguments))
    full.values, full.max_rows = False, 10 ** 7
    scope = ' '.join('--%s %s' % (option, iwork.quote(value)) for option, value in (('sheet', arguments.sheet), ('table', arguments.table)) if value)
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
        del data['sheet names']
        json_tables(data)
        iwork.out(json_text(data))
    else:
        iwork.out(render(data, arguments))


if __name__ == '__main__':
    main()
