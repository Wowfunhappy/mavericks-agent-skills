#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Run AppleScript in Pages, Keynote or Numbers with the full dictionary.

usage: run.py [--doc FILE] [--timeout SECONDS] [SCRIPT]

The script (a file, or standard input) is only the BODY: it is run inside

    tell application "<App>"
        using terms from script "<App> Scripting"
            ... your script ...
        end using terms from
    end tell

so every term of the dictionary (references/dictionary.md) can be used.
With --doc FILE the variable `theDoc` is the document for that file: the
one already open in the app if it is open (with any unsaved changes the
user has made), otherwise the file is opened. Nothing is saved or closed
unless the script does it (`save theDoc`, `close theDoc saving no`).

The comments and tracked changes the script makes are by "Claude": the
app's `scripting author` is set to that before the script runs (the user's
`author name` and what they do by hand stay theirs). A script that is to
make them under the user's name begins with
`set scripting author to missing value`.

The result is printed in AppleScript's source form. On an error the message
is printed with the line of the script it came from, and the exit status is 1.
"""
from __future__ import print_function, unicode_literals

import argparse
import os
import sys

sys.dont_write_bytecode = True    # nothing written into the skill's folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iwork  # noqa: E402

APP = None  # set by each skill's copy: 'Pages', 'Keynote' or 'Numbers'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--app', choices=sorted(iwork.APPS.values()), default=APP, help='the app (default: %s)' % APP)
    parser.add_argument('--doc', metavar='FILE', help='bind theDoc to the document for this file, opening it if it is not open')
    parser.add_argument('--timeout', type=int, default=600, help='seconds to wait for the script (default 600)')
    parser.add_argument('script', nargs='?', help='file with the script body (default: standard input)')
    arguments = parser.parse_args()

    app = arguments.app or (iwork.app_for_path(arguments.doc) if arguments.doc else None)
    if not app:
        iwork.die('Which app? Use --app Pages, --app Keynote or --app Numbers.')
    body = iwork.read_text(arguments.script) if arguments.script else iwork.u(sys.stdin.read())
    if not body.strip():
        iwork.die('No script given.')

    iwork.check_library(app)
    iwork.launch(app)
    preamble = ''
    if arguments.doc:
        if not os.path.exists(os.path.expanduser(arguments.doc)):
            iwork.die('No such file: %s' % arguments.doc)
        preamble, _ = iwork.document_preamble(arguments.doc)
    try:
        result = iwork.run(app, body, preamble, timeout=arguments.timeout, author=iwork.AUTHOR)
    except iwork.ScriptError as error:
        iwork.die(iwork.describe(error))
    if result:
        iwork.out(result)


if __name__ == '__main__':
    main()
