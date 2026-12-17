#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Convert a document with Pages, Keynote or Numbers.

usage: convert.py INPUT OUTPUT [--password PASSWORD] [--notes] [--skipped] [--sheet NAME] [--print]

The app is chosen by INPUT's extension, the format by OUTPUT's:

  Pages    .pages .doc .docx .txt        ->  .pages .pdf .docx .epub .txt  (.pages09 = Pages '09 format)
  Keynote  .key .ppt .pptx               ->  .key .pdf .pptx .html .m4v     (.key09; a folder name ending in / = slide images)
  Numbers  .numbers .xls .xlsx .csv      ->  .numbers .pdf .xlsx .csv       (.numbers09)

If INPUT is open in the app, the open document is exported as it is now
(unsaved changes included) and left open. To make a document in the app's
own format from another format, give OUTPUT the app's extension: the file
is opened (imported) and saved; what the app warned of on opening it (fonts
replaced, features left out) is printed after it.

A Numbers PDF has each sheet whole on a page of its own size, as File >
Export makes it. With --print it has the pages File > Print gives, each
sheet by its own Print Setup (paper, orientation, scale, headers and
footers); --sheet exports one sheet (by name or number).
"""
from __future__ import print_function, unicode_literals

import argparse
import os
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True    # nothing written into the skill's folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iwork  # noqa: E402

FORMATS = {
    'Pages': {'.pdf': 'PDF', '.docx': 'Microsoft Word', '.doc': 'Microsoft Word', '.epub': 'epub', '.txt': 'unformatted text', '.pages09': 'Pages 09'},
    'Keynote': {'.pdf': 'PDF', '.pptx': 'Microsoft PowerPoint', '.ppt': 'Microsoft PowerPoint', '.html': 'HTML', '.m4v': 'QuickTime movie', '.key09': 'Keynote 09', '/': 'slide images'},
    'Numbers': {'.pdf': 'PDF', '.xlsx': 'Microsoft Excel', '.xls': 'Microsoft Excel', '.csv': 'CSV', '.numbers09': 'Numbers 09'},
}
NATIVE = {'Pages': '.pages', 'Keynote': '.key', 'Numbers': '.numbers'}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('input')
    parser.add_argument('output')
    parser.add_argument('--app', choices=sorted(iwork.APPS.values()), default=None)
    parser.add_argument('--password', help='password to protect the exported file with (formats that have one)')
    parser.add_argument('--notes', action='store_true', help='Keynote, to PDF: each slide with its presenter notes below it')
    parser.add_argument('--skipped', action='store_true', help='Keynote, to PDF or images: include skipped slides')
    parser.add_argument('--sheet', metavar='NAME', help='Numbers, to PDF: only this sheet (its name or number)')
    parser.add_argument('--print', dest='printed', action='store_true', help='Numbers, to PDF: the pages as File > Print lays them out')
    arguments = parser.parse_args()

    source = os.path.expanduser(arguments.input)
    if not os.path.exists(source):
        iwork.die('No such file: %s' % arguments.input)
    app = arguments.app or iwork.app_for_path(source)
    if not app:
        iwork.die('No app here opens "%s" files. %s. (--app Pages, --app Keynote or --app Numbers tries anyway.)' % (
            os.path.splitext(source)[1], '; '.join('%s opens %s' % (name, ' '.join(iwork.EXTENSIONS[name])) for name in sorted(iwork.EXTENSIONS))))
    target = os.path.abspath(os.path.expanduser(arguments.output))
    as_folder = arguments.output.endswith('/')
    extension = '/' if as_folder else os.path.splitext(target)[1].lower()

    iwork.check_library(app)
    iwork.launch(app)
    preamble, _ = iwork.document_preamble(source)
    if extension == NATIVE[app]:
        # After `save ... in`, an imported document has the new file's name and
        # `theDoc` no longer finds it (a document in the app's own format keeps its
        # file, and the new file is a copy): the document to close is the one
        # whose file is the target or the source.
        real = os.path.join(os.path.realpath(os.path.dirname(target)), os.path.basename(target))
        opened = os.path.realpath(os.path.abspath(source))
        body = '\n'.join([
            'set iwWarnings to {}',
            'try',
            'set iwWarnings to warnings of theDoc',
            'end try',
            'save theDoc in (POSIX file %s)' % iwork.quote(target),
            'if iwOpened then',
            'repeat with iwNumber from (count documents) to 1 by -1',
            'try',
            'if (POSIX path of ((file of document iwNumber) as alias)) is in {%s, %s, %s, %s} then close document iwNumber saving no' % (
                iwork.quote(real), iwork.quote(real + '/'), iwork.quote(opened), iwork.quote(opened + '/')),
            'end try',
            'end repeat',
            'end if',
            'set AppleScript\'s text item delimiters to linefeed',
            'return iwWarnings as text',
        ])
    else:
        kind = FORMATS[app].get(extension)
        if not kind:
            iwork.die('%s cannot export "%s". It can make: %s' % (app, extension, ' '.join(sorted(list(FORMATS[app]) + [NATIVE[app]]))))
        if extension in ('.pages09', '.key09', '.numbers09'):
            target = target[:-2]
        options = []
        if arguments.password:
            options.append('password:%s' % iwork.quote(arguments.password))
        if arguments.notes:
            if app != 'Keynote' or kind != 'PDF':
                iwork.die('--notes is for Keynote presentations exported as PDF.')
            options.append('export style:SlideWithNotes')
        if arguments.skipped:
            if app != 'Keynote' or kind not in ('PDF', 'slide images'):
                iwork.die('--skipped is for Keynote presentations exported as PDF or images.')
            options.append('skipped slides:true')
        if kind == 'QuickTime movie':
            options.append('movie format:large')     # the default is 128 x 96 pixels
        if (arguments.sheet or arguments.printed) and (app != 'Numbers' or kind != 'PDF'):
            iwork.die('--sheet and --print are for Numbers documents exported as PDF.')
        if arguments.sheet or arguments.printed:
            work = tempfile.mkdtemp(prefix='iwork-convert-')
            try:
                body = iwork.sheet_pdfs_body(work, arguments.sheet, arguments.printed, ''.join(', ' + option for option in options))
                body += '\nif iwOpened then close theDoc saving no\nreturn iwCount'
                try:
                    count = int(iwork.run(app, body, preamble, timeout=1800))
                except iwork.ScriptError as error:
                    iwork.die(iwork.describe(error))
                if count > 1 and arguments.password:
                    iwork.die('--password with several sheets: give --sheet, or protect the joined PDF yourself.')
                iwork.join_pdfs(work, count, target)
            finally:
                shutil.rmtree(work, ignore_errors=True)
            iwork.out(target)
            return
        options = (' with properties {%s}' % ', '.join(options)) if options else ''
        # An export can take longer than the 2 minutes an Apple event waits by default (a movie plays the whole show).
        body = 'with timeout of 1800 seconds\nexport theDoc to (POSIX file %s) as %s%s\nend timeout\nif iwOpened then close theDoc saving no' % (iwork.quote(target), kind, options)
    try:
        result = iwork.run(app, body, preamble, timeout=1800)
    except iwork.ScriptError as error:
        iwork.die(iwork.describe(error))
    iwork.out(target)
    result = (result or '').strip()
    if len(result) > 1 and result[0] == result[-1] == '"':     # a string, as osascript -s s shows it
        result = result[1:-1].replace('\\"', '"').replace('\\\\', '\\')
    warnings = [line for line in result.splitlines() if line.strip()] if extension == NATIVE[app] else []
    if warnings:
        iwork.out(iwork.warnings_text(warnings))


if __name__ == '__main__':
    main()
