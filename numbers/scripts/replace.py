#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Find text everywhere in a Pages, Keynote or Numbers document, and replace it.

usage: replace.py FILE FIND [REPLACEMENT] [--ignore-case] [--whole-words] [--dry-run]

Looks in every piece of text of the document: the body text, headers,
footers and footnotes of a Pages document; the text of every shape and text
box (titles and bodies of slides included); presenter notes; and the cells
of every table. Each occurrence is replaced on its own, so the text around
it and its formatting stay as they are, and each takes the formatting of
the text it replaces.

Without REPLACEMENT, or with --dry-run, nothing is changed: the occurrences
are listed with where they are, which is the way to find text:

  body text of theDoc, character 340: ...the annual |report| for 2013...

If the document is open in its app, the open document is searched and
changed (and left unsaved, for the user or a later `save theDoc` to save);
a document opened for the purpose is saved and closed again. With change
tracking on, the replacements are tracked changes by "Claude", as with run.py.
"""
from __future__ import print_function, unicode_literals

import argparse
import os
import re
import sys

sys.dont_write_bytecode = True    # nothing written into the skill's folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iwork  # noqa: E402

# Scripts that return {{reference, text}, ...} for every piece of rich text of
# a document, and {{reference, value}, ...} for the text cells of its tables.
TEXTS = {
    'Pages': '''
set iwTexts to {}
if document body of theDoc then
    set end of iwTexts to {"body text of theDoc", body text of theDoc as text}
    repeat with iwNumber from 1 to (count footnotes of body text of theDoc)
        set end of iwTexts to {"footnote " & iwNumber & " of body text of theDoc", (footnote iwNumber of body text of theDoc) as text}
    end repeat
end if
repeat with iwNumber from 1 to (count sections of theDoc)
    tell section iwNumber of theDoc
        set iwParts to {{"left header", left header as text}, {"center header", center header as text}, {"right header", right header as text}, {"left footer", left footer as text}, {"center footer", center footer as text}, {"right footer", right footer as text}}
    end tell
    repeat with iwPart in iwParts
        if item 2 of iwPart is not "" then set end of iwTexts to {(item 1 of iwPart) & " of section " & iwNumber & " of theDoc", item 2 of iwPart}
    end repeat
end repeat
repeat with iwNumber from 1 to (count iWork items of theDoc)
    set iwTexts to iwTexts & my iwItemTexts(a reference to iWork item iwNumber of theDoc, "iWork item " & iwNumber & " of theDoc")
end repeat
return {iwOpened, iwTexts}
''',
    'Keynote': '''
set iwTexts to {}
repeat with iwSlide from 1 to (count slides of theDoc)
    repeat with iwNumber from 1 to (count iWork items of slide iwSlide of theDoc)
        if class of iWork item iwNumber of slide iwSlide of theDoc is not group then set iwTexts to iwTexts & my iwItemTexts(a reference to iWork item iwNumber of slide iwSlide of theDoc, "iWork item " & iwNumber & " of slide " & iwSlide & " of theDoc")
    end repeat
    -- (the items of groups, addressed through "group n")
    repeat with iwGroup from 1 to (count groups of slide iwSlide of theDoc)
        repeat with iwNumber from 1 to (count iWork items of group iwGroup of slide iwSlide of theDoc)
            set iwTexts to iwTexts & my iwItemTexts(a reference to iWork item iwNumber of group iwGroup of slide iwSlide of theDoc, "iWork item " & iwNumber & " of group " & iwGroup & " of slide " & iwSlide & " of theDoc")
        end repeat
    end repeat
    try
        set iwNotes to presenter notes of slide iwSlide of theDoc as text
        if iwNotes is not "" then set end of iwTexts to {"presenter notes of slide " & iwSlide & " of theDoc", iwNotes}
    end try
end repeat
return {iwOpened, iwTexts}
''',
    'Numbers': '''
set iwTexts to {}
repeat with iwSheet from 1 to (count sheets of theDoc)
    repeat with iwNumber from 1 to (count iWork items of sheet iwSheet of theDoc)
        set iwTexts to iwTexts & my iwItemTexts(a reference to iWork item iwNumber of sheet iwSheet of theDoc, "iWork item " & iwNumber & " of sheet " & iwSheet & " of theDoc")
    end repeat
end repeat
return {iwOpened, iwTexts}
''',
}

HANDLER = '''
on iwItemTexts(iwItem, iwReference)
    using terms from script IW_LIBRARY
        tell application IW_APP
            set iwFound to {}
            set iwClass to class of iwItem
            try
                if iwClass is shape or iwClass is text item then
                    set iwValue to object text of iwItem as text
                    if iwValue is not "" then set end of iwFound to {"object text of " & iwReference, iwValue}
                else if iwClass is table then
                    set iwRows to value of cell range of iwItem
                    set iwFormulas to formula of cell range of iwItem
                    repeat with iwRow from 1 to (count iwRows)
                        repeat with iwColumn from 1 to (count item iwRow of iwRows)
                            set iwValue to item iwColumn of item iwRow of iwRows
                            if class of iwValue is text and item iwColumn of item iwRow of iwFormulas is missing value then
                                set end of iwFound to {"cell " & iwColumn & " of row " & iwRow & " of " & iwReference, iwValue}
                            end if
                        end repeat
                    end repeat
                else if iwClass is group then
                    repeat with iwNumber from 1 to (count iWork items of iwItem)
                        set iwFound to iwFound & my iwItemTexts(a reference to iWork item iwNumber of iwItem, "iWork item " & iwNumber & " of " & iwReference)
                    end repeat
                end if
            end try
            return iwFound
        end tell
    end using terms from
end iwItemTexts
'''


def code_points(text, units):
    """How many characters (a surrogate pair is one) the first `units` UTF-16 units of text are."""
    count = 0
    index = 0
    while index < units:
        if 0xD800 <= ord(text[index]) <= 0xDBFF and index + 1 < len(text):
            index += 1
        index += 1
        count += 1
    return count


def utf16(text):
    """The text as a list of UTF-16 units, whatever this Python's strings are."""
    if sys.maxunicode == 0xFFFF:
        return text
    encoded = text.encode('utf-16-le')
    return ''.join(chr(encoded[index] | (encoded[index + 1] << 8)) for index in range(0, len(encoded), 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('file')
    parser.add_argument('find')
    parser.add_argument('replacement', nargs='?')
    parser.add_argument('--app', choices=sorted(iwork.APPS.values()), default=None)
    parser.add_argument('--ignore-case', action='store_true')
    parser.add_argument('--whole-words', action='store_true')
    parser.add_argument('--dry-run', action='store_true', help='list what would be replaced, and change nothing')
    arguments = parser.parse_args()

    path = os.path.expanduser(arguments.file)
    if not os.path.exists(path):
        iwork.die('No such file: %s' % arguments.file)
    app = arguments.app or iwork.app_for_path(path)
    if not app:
        iwork.die('Which app? Use --app Pages, --app Keynote or --app Numbers.')
    find = iwork.u(arguments.find)
    replacement = iwork.u(arguments.replacement) if arguments.replacement is not None else None
    if not find:
        iwork.die('Nothing to find.')
    changing = replacement is not None and not arguments.dry_run

    iwork.check_library(app)
    iwork.launch(app)
    preamble, _ = iwork.document_preamble(path)
    handlers = HANDLER.replace('IW_LIBRARY', iwork.quote(iwork.library(app))).replace('IW_APP', iwork.quote(app))
    try:
        opened, texts = iwork.evaluate(app, TEXTS[app], preamble, handlers=handlers)
    except iwork.ScriptError as error:
        iwork.die(iwork.describe(error))

    pattern = re.escape(find)
    if arguments.whole_words:
        pattern = r'(?<!\w)%s(?!\w)' % pattern
    flags = re.UNICODE | (re.IGNORECASE if arguments.ignore_case else 0)
    matcher = re.compile(pattern, flags)

    edits = []      # AppleScript statements, last occurrence first within each text
    cells = {}      # how many occurrences each cell has
    total = 0
    for reference, text in texts:
        text = iwork.u(text)
        units = utf16(text)
        matches = list(matcher.finditer(units))
        if not matches:
            continue
        total += len(matches)
        is_cell = reference.startswith('cell ')
        for match in matches:
            start = code_points(units, match.start()) + 1
            before = units[max(0, match.start() - 30):match.start()].replace('\n', ' ')
            after = units[match.end():match.end() + 30].replace('\n', ' ')
            iwork.out('%s%s: ...%s|%s|%s...' % (reference, '' if is_cell else ', character %d' % start, before, match.group(0), after))
        if not changing:
            continue
        if is_cell:
            # A cell can refuse the new text (a pop-up menu without such an item, a locked table): go on with the rest.
            cells[reference] = len(matches)
            edits.append('try\nset value of %s to %s\non error iwError\nset iwSkipped to iwSkipped & %s & ": " & iwError & linefeed\nend try' % (
                reference, iwork.quote(matcher.sub(lambda found: replacement, units)), iwork.quote(reference)))
        else:
            for match in reversed(matches):
                start = code_points(units, match.start()) + 1
                end = code_points(units, match.end())
                if replacement == '':
                    edits.append('delete characters %d thru %d of %s' % (start, end, reference))
                elif start == end:
                    edits.append('set character %d of %s to %s' % (start, reference, iwork.quote(replacement)))
                else:
                    edits.append('set characters %d thru %d of %s to %s' % (start, end, reference, iwork.quote(replacement)))

    if changing and edits:
        body = 'set iwSkipped to ""\n' + '\n'.join(edits) + ('\nsave theDoc\nclose theDoc saving no\n' if opened else '\n') + 'return iwSkipped\n'
        try:
            skipped = iwork.unquote(iwork.run(app, body, preamble, timeout=1800, author=iwork.AUTHOR) or '')
        except iwork.ScriptError as error:
            iwork.die('Some occurrences may have been replaced before this error.\n' + iwork.describe(error))
        skipped = [line for line in skipped.split('\n') if line.strip()]
        for line in skipped:
            total -= cells.get(line.split(': ')[0], 0)
            iwork.out('Not replaced: %s' % line)
        iwork.out('Replaced %d occurrence%s.' % (total, '' if total == 1 else 's'))
    else:
        iwork.out('%d occurrence%s%s.' % (total, '' if total == 1 else 's', '' if replacement is None else ' (nothing changed)'))
        if opened:
            # A document that was opened only to be searched is closed again.
            try:
                iwork.run(app, 'close theDoc saving no', preamble, timeout=120)
            except iwork.ScriptError:
                pass


if __name__ == '__main__':
    main()
