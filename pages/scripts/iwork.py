# -*- coding: utf-8 -*-
"""Shared plumbing for the iWork skill scripts.

Talks to Pages, Keynote and Numbers ('13: Pages 5, Keynote 6, Numbers 3) with
AppleScript through osascript. Works with the system Python 2.7 of OS X 10.9
and with Python 3.
"""
from __future__ import print_function, unicode_literals

import io
import os
import re
import subprocess
import sys
import time

APPS = {
    'pages': 'Pages',
    'keynote': 'Keynote',
    'numbers': 'Numbers',
}

EXTENSIONS = {
    'Pages': ('.pages', '.doc', '.docx', '.txt'),      # not .rtf: Pages 5 refuses it, with a dialog
    'Keynote': ('.key', '.ppt', '.pptx', '.pps', '.ppsx'),
    'Numbers': ('.numbers', '.xls', '.xlsx', '.csv', '.tsv', '.tab', '.ofx'),
}

PY2 = sys.version_info[0] == 2
if PY2:
    text_type = unicode  # noqa: F821
else:
    text_type = str


class ScriptError(Exception):
    """An AppleScript error: message, number, and the place in the script."""

    def __init__(self, message, number=None, span=None):
        Exception.__init__(self, message)
        self.message = message
        self.number = number
        self.span = span


def u(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return value


def out(text):
    """Print text as UTF-8 whatever the terminal says."""
    data = u(text).encode('utf-8')
    stream = getattr(sys.stdout, 'buffer', sys.stdout)
    stream.write(data + b'\n')
    stream.flush()


def die(message, code=1):
    stream = getattr(sys.stderr, 'buffer', sys.stderr)
    stream.write(u(message).encode('utf-8') + b'\n')
    sys.exit(code)


def quote(value):
    """An AppleScript string literal."""
    value = u(value)
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"') + '"'


def app_for_path(path, default=None):
    extension = os.path.splitext(path)[1].lower()
    for app, extensions in EXTENSIONS.items():
        if extension in extensions:
            return app
    return default


def library(app):
    # IWORK_SCRIPTING_SUFFIX is for trying out a development build of the plugin.
    suffix = os.environ.get('IWORK_SCRIPTING_SUFFIX', '')
    return '%s Scripting%s' % (app, (' ' + suffix) if suffix else '')


# Who the comments, cell comments and tracked changes that the skills' scripts
# make are by, so that they can be told from the user's own. It is set as the
# app's `scripting author`, which only script commands use and which lasts
# until the app quits; the user's `author name`, and what they do by hand,
# are left alone.
AUTHOR = 'Claude'


_ERROR = re.compile(r'^(?:.*?:)?(\d+):(\d+): (?:execution|script|syntax) error: (.*?)(?: \((-?\d+)\))?\s*$', re.S)
_ERROR_NO_PLACE = re.compile(r'^(?:execution|script|syntax) error: (.*?)(?: \((-?\d+)\))?\s*$', re.S)


def osascript(source, timeout=None, flags=('-s', 's')):
    """Run AppleScript source; return what it returned, as AppleScript text."""
    args = ['/usr/bin/osascript'] + list(flags) + ['-']
    process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    deadline = time.time() + timeout if timeout else None
    data = u(source).encode('utf-8')
    if deadline is None:
        stdout, stderr = process.communicate(data)
    else:
        process.stdin.write(data)
        process.stdin.close()
        while process.poll() is None:
            if time.time() > deadline:
                process.kill()
                raise ScriptError('The script did not finish within %d seconds. The app may be showing a dialog.' % timeout)
            time.sleep(0.05)
        stdout, stderr = process.stdout.read(), process.stderr.read()
    stdout, stderr = u(stdout), u(stderr)
    if process.returncode != 0:
        match = _ERROR.match(stderr.strip())
        if match:
            number = int(match.group(4)) if match.group(4) else None
            raise ScriptError(match.group(3).strip(), number, (int(match.group(1)), int(match.group(2))))
        match = _ERROR_NO_PLACE.match(stderr.strip())
        if match:
            raise ScriptError(match.group(1).strip(), int(match.group(2)) if match.group(2) else None)
        raise ScriptError(stderr.strip() or 'osascript failed')
    if stdout.endswith('\n'):
        stdout = stdout[:-1]
    return stdout


def is_running(app):
    return subprocess.call(['/usr/bin/pgrep', '-x', app], stdout=subprocess.PIPE) == 0


def launch(app):
    """Start the app in the background if it isn't running, and wait for it."""
    if not is_running(app):
        subprocess.call(['/usr/bin/open', '-g', '-j', '-a', app])
    deadline = time.time() + 60
    while time.time() < deadline:
        try:
            osascript('tell application %s to count documents' % quote(app), timeout=20)
            return
        except ScriptError:
            time.sleep(0.5)
    die('%s did not start.' % app)


def check_library(app):
    """Stop with instructions if the plugin's script library isn't installed."""
    name = library(app) + '.scptd'
    for folder in ('/Library/Script Libraries', os.path.expanduser('~/Library/Script Libraries')):
        if os.path.exists(os.path.join(folder, name)):
            return
    die('The script library "%s" is not installed in /Library/Script Libraries.\n'
        'It comes with the iWorkScripting plugin (build.sh in the plugin\'s folder makes it).' % library(app))


def frame(app, body, preamble='', handlers='', author=None):
    """Wrap a script body so that it is addressed to the app with the full dictionary.

    handlers is AppleScript to go after the frame (handler definitions, which
    can't be inside a tell block; the body calls them with `my`). With author,
    the app's scripting author is set to it first, so that the comments and
    tracked changes the body makes are by that name.
    Returns the source and the offset of the body within it."""
    head = 'tell application %s\nusing terms from script %s\n' % (quote(app), quote(library(app)))
    if author:
        head += 'set scripting author to %s\n' % quote(author)
    head += preamble
    source = head + u(body).rstrip('\n') + '\nend using terms from\nend tell\n' + handlers
    return source, len(head)


def run(app, body, preamble='', timeout=None, author=None):
    """Run a script body inside the app's frame; return the result text.

    With author, what the script makes (comments, tracked changes) is by
    that name (see AUTHOR). Errors are re-raised with line and column
    numbers relative to the body."""
    source, offset = frame(app, body, preamble, author=author)
    try:
        return osascript(source, timeout=timeout)
    except ScriptError as error:
        if error.span:
            start = error.span[0] - offset
            body_text = u(body)
            if 0 <= start <= len(body_text):
                line = body_text.count('\n', 0, start) + 1
                column = start - (body_text.rfind('\n', 0, start) + 1) + 1
                snippet = body_text[start:max(start, error.span[1] - offset)]
                error.where = (line, column, snippet)
        raise


def describe(error):
    text = error.message
    if error.number is not None:
        text += ' (%d)' % error.number
    where = getattr(error, 'where', None)
    if where:
        text = 'line %d, column %d: %s' % (where[0], where[1], text)
        if where[2].strip():
            text += '\n    near: %s' % where[2].strip().split('\n')[0][:120]
    return text


def sheet_pdfs_body(folder, sheet=None, printed=False, options=''):
    """A script body that exports sheets of a Numbers document theDoc, each to its
    own PDF, folder/sheet-1.pdf, ...: every sheet, or the one named or numbered;
    each whole on one page as File > Export makes it or, printed, on the pages
    File > Print gives (the sheet's Print Setup). It returns how many it made."""
    if sheet is None:
        which = 'every sheet of theDoc'
    elif u(sheet).isdigit():
        which = '{sheet %s of theDoc}' % sheet
    else:
        which = '{sheet %s of theDoc}' % quote(sheet)
    return '\n'.join([
        'set iwSheets to %s' % which,
        'set iwCount to 0',
        'repeat with iwSheet in iwSheets',
        'set iwCount to iwCount + 1',
        'with timeout of 1800 seconds',
        'export theDoc to (POSIX file (%s & iwCount & ".pdf")) as PDF with properties {sheet:(contents of iwSheet)%s%s}' % (
            quote(os.path.join(folder, 'sheet-')), ', paginated:true' if printed else '', options),
        'end timeout',
        'end repeat',
    ])


def join_pdfs(folder, count, target):
    """folder/sheet-1.pdf ... sheet-<count>.pdf, one after the other, into target."""
    paths = [os.path.join(folder, 'sheet-%d.pdf' % number) for number in range(1, count + 1)]
    if count == 1:
        import shutil
        shutil.copyfile(paths[0], target)    # as it is (a password stays)
        return
    from Foundation import NSURL
    from Quartz import PDFDocument
    whole = PDFDocument.alloc().initWithURL_(NSURL.fileURLWithPath_(paths[0]))
    for path in paths[1:]:
        part = PDFDocument.alloc().initWithURL_(NSURL.fileURLWithPath_(path))
        for index in range(part.pageCount()):
            whole.insertPage_atIndex_(part.pageAtIndex_(index), whole.pageCount())
    if not whole.writeToFile_(target):
        die('Could not write %s.' % target)


def document_preamble(path, variable='theDoc'):
    """AppleScript that sets `variable` to the document for a file.

    The document that is already open is used as it is, with whatever unsaved
    changes it has; otherwise the file is opened."""
    full = os.path.realpath(os.path.abspath(os.path.expanduser(path)))
    lines = [
        'set %s to missing value' % variable,
        'repeat with iwDoc in documents',
        'try',
        'if (POSIX path of ((file of iwDoc) as alias)) is in {%s, %s} then set %s to (contents of iwDoc)' % (quote(full), quote(full + '/'), variable),
        'end try',
        'end repeat',
        'set iwOpened to (%s is missing value)' % variable,
        'if iwOpened then set %s to (open (POSIX file %s))' % (variable, quote(full)),
    ]
    return '\n'.join(lines) + '\n', full


def split_list(text):
    """Split the text of an AppleScript list of strings/numbers, one level deep."""
    text = text.strip()
    if text.startswith('{') and text.endswith('}'):
        text = text[1:-1]
    items, current, depth, quoted, escaped = [], [], 0, False, False
    for character in text:
        if quoted:
            current.append(character)
            if escaped:
                escaped = False
            elif character == '\\':
                escaped = True
            elif character == '"':
                quoted = False
            continue
        if character == '"':
            quoted = True
            current.append(character)
        elif character in '{(':
            depth += 1
            current.append(character)
        elif character in '})':
            depth -= 1
            current.append(character)
        elif character == ',' and depth == 0:
            items.append(''.join(current).strip())
            current = []
        else:
            current.append(character)
    tail = ''.join(current).strip()
    if tail:
        items.append(tail)
    return items


def unquote(text):
    text = text.strip()
    if len(text) >= 2 and text.startswith('"') and text.endswith('"'):
        return text[1:-1].replace('\\"', '"').replace('\\\\', '\\')
    return text


def read_text(path):
    with io.open(path, encoding='utf-8') as handle:
        return handle.read()


# ---------------------------------------------------------------------------
# Structured results
#
# run() gives the result as text. evaluate() gives it as Python values, by
# running the script in-process and decoding the Apple event descriptor it
# returns: lists and records become lists and dicts, with the keys of
# records and the names of enumerators taken from the app's dictionary.

_terms = {}


def _fourcc(code):
    code = (code or '').ljust(4)[:4]
    return (ord(code[0]) << 24) | (ord(code[1]) << 16) | (ord(code[2]) << 8) | ord(code[3])


def _code_text(number):
    return ''.join(chr((number >> shift) & 0xFF) for shift in (24, 16, 8, 0))


def terms(app):
    """Names for the four-character codes of the app's dictionary:
    {'property': {code: name}, 'class': {...}, 'enumerator': {...}}."""
    if app in _terms:
        return _terms[app]
    import xml.etree.ElementTree as ET
    tables = {'property': {}, 'class': {}, 'enumerator': {}}
    name = library(app)
    for folder in ('/Library/Script Libraries', os.path.expanduser('~/Library/Script Libraries')):
        path = os.path.join(folder, name + '.scptd', 'Contents', 'Resources', name + '.sdef')
        if os.path.exists(path):
            root = ET.parse(path).getroot()
            for suite in root.iter('suite'):
                for element in suite:
                    if element.tag in ('class', 'record-type', 'value-type') and element.get('code'):
                        tables['class'].setdefault(_fourcc(element.get('code')), element.get('name'))
                    for child in element:
                        if child.tag == 'property' and child.get('code'):
                            tables['property'].setdefault(_fourcc(child.get('code')), child.get('name'))
                        elif child.tag == 'enumerator' and child.get('code'):
                            tables['enumerator'].setdefault(_fourcc(child.get('code')), child.get('name'))
            break
    tables['property'].setdefault(_fourcc('pcls'), 'class')
    tables['property'].setdefault(_fourcc('pALL'), 'properties')
    tables['property'].setdefault(_fourcc('ID  '), 'id')
    tables['property'].setdefault(_fourcc('pnam'), 'name')
    _terms[app] = tables
    return tables


class Reference(text_type):
    """An object reference, as readable text: 'paragraph style "Body" of document "x"'.

    .name is the name or index it ends in ("Body"), .kind its class."""
    name = None
    kind = None


def _decode(descriptor, tables):
    kind = _code_text(descriptor.descriptorType())
    if kind in ('utxt', 'TEXT', 'utf8', 'ut16'):
        return descriptor.stringValue()
    if kind in ('long', 'shor', 'comp', 'magn'):
        return int(descriptor.int32Value())
    if kind in ('doub', 'sing', 'exte'):
        return _double(descriptor)
    if kind == 'true':
        return True
    if kind == 'fals':
        return False
    if kind == 'bool':
        return bool(descriptor.booleanValue())
    if kind == 'null':
        return None
    if kind == 'enum':
        code = descriptor.enumCodeValue()
        return tables['enumerator'].get(code, _code_text(code))
    if kind == 'type':
        code = descriptor.typeCodeValue()
        if code == _fourcc('msng'):
            return None
        return tables['class'].get(code) or tables['property'].get(code) or _code_text(code)
    if kind == 'list':
        return [_decode(descriptor.descriptorAtIndex_(index), tables) for index in range(1, descriptor.numberOfItems() + 1)]
    if kind == 'reco':
        record = {}
        for index in range(1, descriptor.numberOfItems() + 1):
            keyword = descriptor.keywordForDescriptorAtIndex_(index)
            value = descriptor.descriptorAtIndex_(index)
            if keyword == _fourcc('usrf'):
                # user fields: a list of alternating names and values
                for pair in range(1, value.numberOfItems(), 2):
                    record[value.descriptorAtIndex_(pair).stringValue()] = _decode(value.descriptorAtIndex_(pair + 1), tables)
            else:
                record[tables['property'].get(keyword, _code_text(keyword))] = _decode(value, tables)
        return record
    if kind == 'obj ':
        return _reference(descriptor, tables)
    if kind == 'ldt ':
        date = descriptor.dateValue() if hasattr(descriptor, 'dateValue') else None
        return _date(descriptor) if date is None else date
    if kind in ('furl', 'alis', 'fss ', 'bmrk'):
        coerced = descriptor.coerceToDescriptorType_(_fourcc('furl'))
        if coerced is not None:
            from Foundation import NSURL, NSString
            data = coerced.data()
            url = NSURL.URLWithString_(NSString.alloc().initWithData_encoding_(data, 4))
            if url is not None and url.path():
                return url.path()
    # A record that has a class (the result of `properties of ...`) is a
    # descriptor of that class.
    record = descriptor.coerceToDescriptorType_(_fourcc('reco'))
    if record is not None and record.numberOfItems() > 0:
        decoded = _decode(record, tables)
        if isinstance(decoded, dict):
            code = descriptor.descriptorType()
            decoded.setdefault('class', tables['class'].get(code, _code_text(code)))
            return decoded
    coerced = descriptor.coerceToDescriptorType_(_fourcc('utxt'))
    if coerced is not None and coerced.stringValue() is not None:
        return coerced.stringValue()
    return '<%s>' % kind


def _double(descriptor):
    import struct
    coerced = descriptor.coerceToDescriptorType_(_fourcc('doub'))
    data = bytes(coerced.data()) if coerced is not None else b''
    return struct.unpack(str('=d'), data)[0] if len(data) == 8 else 0.0


def _date(descriptor):
    import struct
    import datetime
    data = bytes(descriptor.data())
    if len(data) != 8:
        return None
    seconds = struct.unpack(str('=q'), data)[0]     # since 1904, local time
    return datetime.datetime(1904, 1, 1) + datetime.timedelta(seconds=seconds)


def _reference(descriptor, tables):
    """Object specifiers as the text AppleScript would show."""
    parts = []
    last_name, last_kind = None, None
    first = True
    while descriptor is not None and _code_text(descriptor.descriptorType()) == 'obj ':
        want = descriptor.descriptorForKeyword_(_fourcc('want'))
        form = descriptor.descriptorForKeyword_(_fourcc('form'))
        selector = descriptor.descriptorForKeyword_(_fourcc('seld'))
        form_code = _code_text(form.enumCodeValue()) if form is not None else ''
        want_code = want.typeCodeValue() if want is not None else 0
        if form_code == 'prop':
            code = selector.typeCodeValue()
            text = tables['property'].get(code, _code_text(code))
            name = None
        else:
            class_name = tables['class'].get(want_code, _code_text(want_code))
            name = _decode(selector, tables)
            if form_code == 'name':
                text = '%s %s' % (class_name, quote(name))
            elif form_code == 'ID  ':
                text = '%s id %s' % (class_name, quote(name) if isinstance(name, text_type) else name)
            elif form_code == 'rang':
                start = _decode(selector.descriptorForKeyword_(_fourcc('star')), tables)
                stop = _decode(selector.descriptorForKeyword_(_fourcc('stop')), tables)
                text = '%ss %s thru %s' % (class_name, getattr(start, 'name', start), getattr(stop, 'name', stop))
            else:
                text = '%s %s' % (class_name, name)
            if first:
                last_kind = class_name
        if first:
            last_name = name
            first = False
        parts.append(text)
        descriptor = descriptor.descriptorForKeyword_(_fourcc('from'))
    reference = Reference(' of '.join(parts))
    reference.name = last_name
    reference.kind = last_kind
    return reference


def evaluate(app, body, preamble='', handlers=''):
    """Run a script body in the app's frame and return its result as Python
    values (see the note above). Raises ScriptError."""
    try:
        from Foundation import NSAppleScript
    except ImportError:
        die('This needs the system Python (/usr/bin/python), which has PyObjC.')
    source, offset = frame(app, body, preamble, handlers)
    script = NSAppleScript.alloc().initWithSource_(source)
    result, error = script.executeAndReturnError_(None)
    if result is None:
        message = error.get('NSAppleScriptErrorMessage') or error.get('NSAppleScriptErrorBriefMessage') or 'The script failed.'
        failure = ScriptError(message, error.get('NSAppleScriptErrorNumber'))
        span = error.get('NSAppleScriptErrorRange')
        if span is not None:
            start = span.rangeValue().location - offset
            body_text = u(body)
            if 0 <= start <= len(body_text):
                line = body_text.count('\n', 0, start) + 1
                column = start - (body_text.rfind('\n', 0, start) + 1) + 1
                failure.where = (line, column, body_text[start:start + span.rangeValue().length])
        raise failure
    return _decode(result, terms(app))


# ---------------------------------------------------------------------------
# What the readers share: describing the objects on a page, slide or sheet.

MARKS = {'\u0005': '<page break>', '\u000c': '<column break>', '\u0004': '<section break>', '\u2028': '<line break>', '\t': '<tab>'}

# An AppleScript handler that gathers what there is to say about one item.
# IW_APP and IW_LIBRARY are filled in by item_handler().
_ITEM_HANDLER = '''
on iwDescribe(iwItem, iwWhere)
    tell application IW_APP
        using terms from script IW_LIBRARY
            set iwRecord to {|where|:iwWhere, |properties|:properties of iwItem}
            set iwClass to class of iwItem
            try
                if iwClass is shape or iwClass is text item then
                    set iwRecord to iwRecord & {|text|:(object text of iwItem as text)}
                    set iwRecord to iwRecord & {|paragraphs|:properties of every paragraph of object text of iwItem}
                end if
            end try
            try
                if iwClass is image then set iwRecord to iwRecord & {|file name|:(file name of iwItem as text)}
            end try
            try
                if iwClass is image then set iwRecord to iwRecord & {|description|:description of iwItem}
            end try
            try
                if iwClass is table then
                    tell iwItem
                        set iwRecord to iwRecord & {|values|:formatted value of cell range, |formulas|:formula of cell range}
                    end tell
                end if
            end try
            try
                -- How its header and footer rows look, and its first body row to compare them with.
                if iwClass is table then
                    tell iwItem
                        set iwRows to row count
                        set iwHead to header row count
                        set iwFoot to footer row count
                        if iwHead + iwFoot > 0 and iwRows > iwHead + iwFoot then
                            set iwWanted to {}
                            repeat with iwRow from 1 to iwHead + 1
                                set end of iwWanted to iwRow
                            end repeat
                            repeat with iwRow from iwRows - iwFoot + 1 to iwRows
                                set end of iwWanted to iwRow
                            end repeat
                            set iwLooks to {}
                            repeat with iwRow in iwWanted
                                set iwRow to contents of iwRow
                                set end of iwLooks to {iwRow} & (get {bold, italic, font name, font size, text color, background color} of row iwRow)
                            end repeat
                            set iwRecord to iwRecord & {|row looks|:iwLooks}
                        end if
                    end tell
                end if
            end try
            try
                -- The comments of its cells (row by row), and who each is by, when it has any.
                if iwClass is table then
                    tell iwItem
                        set iwComments to comment of every cell
                        if (count (every text of iwComments)) > 0 then set iwRecord to iwRecord & {|cell comments|:iwComments, |cell comment authors|:comment author of every cell}
                    end tell
                end if
            end try
            try
                if iwClass is group then
                    -- (resolved first, so its items are addressed through "group n")
                    set iwGroup to contents of iwItem
                    set iwInside to {}
                    repeat with iwNumber from 1 to (count iWork items of iwGroup)
                        set end of iwInside to my iwDescribe(a reference to iWork item iwNumber of iwGroup, missing value)
                    end repeat
                    set iwRecord to iwRecord & {|items|:iwInside}
                end if
            end try
            return iwRecord
        end using terms from
    end tell
end iwDescribe
'''


def item_handler(app):
    return _ITEM_HANDLER.replace('IW_LIBRARY', quote(library(app))).replace('IW_APP', quote(app))


def color_text(color):
    """{65535, 0, 0} as #FF0000."""
    if not color:
        return None
    return '#%02X%02X%02X' % tuple(int(round(component / 257.0)) for component in color[:3])


def stop_text(stop):
    """One color stop of an advanced gradient: '#FF0000 0', with its opacity and midpoint if not the usual."""
    text = '%s %g' % (color_text(stop.get('color')), stop.get('location') or 0)
    extra = []
    if stop.get('opacity') not in (None, 100):
        extra.append('opacity %s%%' % stop['opacity'])
    if stop.get('midpoint') not in (None, 50, 50.0):
        extra.append('midpoint %g' % stop['midpoint'])
    return text + (' (%s)' % ', '.join(extra) if extra else '')


# The fill terms that cells, chart parts, shapes, text items and slides share.
FILL_KEYS = ('background fill type', 'fill color', 'start color', 'end color', 'color angle', 'gradient stops',
             'gradient type', 'fill image', 'image fill type', 'image scale', 'image tint color', 'image tint opacity')


def fill_text(properties, color_key='fill color'):
    """A fill in words, from the fill terms of a cell, series, chart, shape, text item or slide:
    '#CA651F', 'gradient #FFFFFF to #9CC3FF, 90°', 'advanced gradient fill, radial, stops #FF0000 0 → #0000FF 100',
    'advanced image fill "Paper.jpg", tile 50%, tint #188BAF 80%'; None for no fill."""
    if not isinstance(properties, dict):
        return None
    kind = properties.get('background fill type')
    if kind == 'gradient fill':
        text = 'gradient %s to %s' % (color_text(properties.get('start color')), color_text(properties.get('end color')))
        if properties.get('color angle') is not None:
            text += ', %g°' % properties['color angle']
        return text
    if kind == 'advanced gradient fill':
        stops = properties.get('gradient stops') or []
        text = 'advanced gradient fill'
        if properties.get('gradient type') == 'radial':
            text += ', radial'
        elif properties.get('color angle') is not None:
            text += ', %g°' % properties['color angle']
        if stops:
            text += ', stops ' + ' → '.join(stop_text(stop) for stop in stops)
        return text
    if kind in ('image fill', 'advanced image fill'):
        text = kind
        if properties.get('fill image'):
            text += ' "%s"' % os.path.basename('%s' % properties['fill image'])
        if properties.get('image fill type'):
            text += ', %s' % properties['image fill type']
        if properties.get('image scale') is not None:
            text += ' %s%%' % properties['image scale']
        if properties.get('image tint color'):
            text += ', tint %s' % color_text(properties['image tint color'])
            if properties.get('image tint opacity') is not None:
                text += ' %s%%' % properties['image tint opacity']
        return text
    if kind == 'color fill':
        color = properties.get(color_key) or properties.get('background color')
        return (color_text(color) if isinstance(color, list) else None) or 'color fill'
    if kind is None and properties.get('texture'):
        return 'texture %s %s' % (quote('%s' % properties['texture']), properties.get('texture index') or '')
    return None


# What a return (a new paragraph, or a new line in a cell or a comment) is shown as:
# the mark the apps show for it with invisibles on, which a slash could not be told from.
RETURN_MARK = '\u00b6'


def clean(text):
    """Text on one line, with marks for the characters that don't show: \u00b6 for a return."""
    text = text or ''
    for character, mark in MARKS.items():
        text = text.replace(character, mark)
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text.replace('\ufffc', '<field>').replace('\n', RETURN_MARK)


def cell_comments(comments, authors, columns):
    """[(cell name, comment, author)] from the row-by-row lists of a table's cell comments and authors."""
    found = []
    for index, comment in enumerate(comments or []):
        if comment and columns:
            row, column = divmod(index, columns)
            author = authors[index] if authors and index < len(authors) else None
            found.append(('%s%d' % (column_name(column + 1), row + 1), comment, author))
    return found


def date_text(value):
    return value.strftime('%Y-%m-%d %H:%M') if hasattr(value, 'strftime') else '%s' % value


def column_name(index):
    """1 -> A, 27 -> AA."""
    name = ''
    while index > 0:
        index, remainder = divmod(index - 1, 26)
        name = chr(ord('A') + remainder) + name
    return name


def table_lines(values, formulas, indent='    ', coordinates=False):
    """The cells of a table as rows of text; a cell with a formula as `value {=formula}`."""
    lines = []
    formulas = formulas or []
    if coordinates and values:
        width = max(len(row) for row in values)
        lines.append(indent + '     ' + ' | '.join(column_name(index + 1) for index in range(width)))
    for row_index, row in enumerate(values or []):
        cells = []
        for column_index, value in enumerate(row):
            # (A tab is what an accounting format puts between the currency symbol and the number.)
            text = clean(('' if value is None else '%s' % value).replace('\t', ' '))
            formula = None
            if row_index < len(formulas) and column_index < len(formulas[row_index]):
                formula = formulas[row_index][column_index]
            cells.append(('%s {%s}' % (text, formula)) if formula else text)
        prefix = ('%3d  ' % (row_index + 1)) if coordinates else ''
        lines.append(indent + prefix + '| ' + ' | '.join(cells) + ' |')
    return lines


GEOMETRY_KEYS = ('class', 'position', 'width', 'height', 'rotation', 'locked', 'parent', 'placement', 'wrap', 'extra space',
                 'character offset', 'opacity', 'reflection showing', 'reflection value', 'constrain proportions',
                 'fill color', 'start color', 'end color', 'color angle', 'stroke type', 'stroke color', 'stroke width',
                 'shadow', 'shadow angle', 'shadow blur', 'shadow color', 'shadow offset', 'shadow opacity',
                 'background fill type', 'object text', 'properties', 'name', 'row count', 'column count',
                 'header row count', 'header column count', 'footer row count', 'cell range', 'selection range',
                 'shape type', 'vertical alignment', 'text inset', 'column count', 'shrink text to fit',
                 'flipped horizontally', 'corner radius', 'point count', 'name visible', 'alternating rows',
                 'merged ranges', 'file', 'file name', 'description', 'natural size', 'start point', 'end point',
                 'head endpoint type', 'tail endpoint type', 'filtered', 'header rows frozen', 'header columns frozen')


# Properties that describe_item words itself, or leaves out as detail (the
# numbered style of an item, how text wrapping around it follows its outline).
ITEM_KEYS = ('item style', 'shadow kind', 'shadow curve', 'shadow perspective', 'text fit', 'wrap alpha', 'text overflows',
             'mask frame', 'mask shape', 'mask corner radius', 'instant alpha', 'placeholder', 'enhanced', 'connected from', 'connected to',
             'connection kind', 'start offset', 'end offset', 'repeating header rows', 'text scale', 'shrinking text to fit')

# A table's look (the Table inspector's settings): detail for --json.
TABLE_KEYS = ('table style', 'font name', 'font size', 'outline', 'name outlined', 'alternating row color',
              'horizontal gridlines', 'vertical gridlines', 'header row gridlines', 'header column gridlines',
              'footer row gridlines', 'header rows repeated', 'header columns repeated', 'auto fit rows', 'right to left')

# The adjustments of an image, in percent, with their values for a picture as it came.
IMAGE_ADJUSTMENTS = (('exposure', 0), ('saturation', 0), ('contrast', 0), ('highlights', 0), ('shadows', 0),
                     ('sharpness', 0), ('noise reduction', 0), ('temperature', 0), ('tint', 0), ('black level', 0),
                     ('white level', 100))

# What of a chart's properties says what it shows; the rest is its look.
CHART_KEYS = ('row names', 'column names', 'data', 'group by', 'legend showing')


def describe_item(item, number=None, indent=''):
    """Lines describing one object, as gathered by the iwDescribe handler."""
    properties = item['properties']
    kind = properties.get('class', 'item')
    where = []
    if item.get('where'):
        where.append('%s' % item['where'])
    position = properties.get('position')
    placement = properties.get('placement')
    if position and placement != 'inline':
        where.append('at (%g, %g)' % (position[0], position[1]))
    where.append('%g x %g pt' % (properties.get('width') or 0, properties.get('height') or 0))
    if placement and placement != 'fixed':
        where.append('%s @%s' % (placement, properties.get('character offset')))
    if properties.get('wrap') and placement not in (None, 'inline'):
        where.append(properties['wrap'])
    if properties.get('rotation'):
        where.append('rotated %g' % properties['rotation'])
    if properties.get('locked'):
        where.append('locked')
    title = kind
    if kind == 'shape' and properties.get('shape type'):
        title = 'shape (%s)' % properties['shape type']
    elif kind == 'image':
        title = 'image "%s"' % (item.get('file name') or '')
        if item.get('description'):
            title += ' (description: %s)' % clean(item['description'])
    elif kind == 'table':
        title = 'table "%s", %s columns x %s rows' % (properties.get('name'), properties.get('column count'), properties.get('row count'))
        headers = []
        if properties.get('header row count'):
            headers.append('%s header row%s' % (properties['header row count'], '' if properties['header row count'] == 1 else 's'))
            if properties.get('repeating header rows') is False:
                headers[-1] += ' not repeated on each page'
        if properties.get('header column count'):
            headers.append('%s header column%s' % (properties['header column count'], '' if properties['header column count'] == 1 else 's'))
        if properties.get('footer row count'):
            headers.append('%s footer row%s' % (properties['footer row count'], '' if properties['footer row count'] == 1 else 's'))
        if headers:
            title += ' (%s)' % ', '.join(headers)
    elif kind == 'chart':
        title = 'chart (%s)' % (properties.get('chart type') or 'chart')
        if properties.get('title showing') and properties.get('title'):
            title += ' "%s"' % clean(properties['title'])
    elif kind == 'line':
        ends = [properties.get('head endpoint type'), properties.get('tail endpoint type')]
        if any(end and end != 'no endpoint' for end in ends):
            title = 'line (%s / %s)' % tuple(ends)
        if properties.get('connection kind'):
            connected = [re.sub(r' of document .*$', '', '%s' % end) if end else 'nothing'
                         for end in (properties.get('connected from'), properties.get('connected to'))]
            title += ' (%s from %s to %s)' % (properties['connection kind'], connected[0], connected[1])
    look = []
    # A color fill is said with the look; a gradient or an image fill (the texture
    # of a theme's shapes is one) on a line of its own.
    fill = None
    if properties.get('fill color') and properties.get('background fill type') in (None, 'color fill'):
        look.append('fill %s' % color_text(properties['fill color']))
    elif kind != 'chart':
        fill = fill_text(properties)
    if properties.get('stroke type') not in (None, 'no stroke'):
        look.append(' '.join(part for part in ('stroke', color_text(properties.get('stroke color')),
                                               '%g pt' % (properties.get('stroke width') or 0), properties['stroke type']) if part))
    if properties.get('shadow'):
        look.append(properties['shadow kind'] if properties.get('shadow kind') in ('contact shadow', 'curved shadow') else 'shadow')
    if properties.get('opacity') not in (None, 100):
        look.append('opacity %s%%' % properties['opacity'])
    if properties.get('mask frame'):
        look.append('mask frame {%s}' % ', '.join('%d' % round(value) for value in properties['mask frame']))
        if properties.get('mask shape') not in (None, 'plain rectangle'):
            look.append('mask shape %s' % properties['mask shape'])
            if properties.get('mask corner radius') is not None:
                look[-1] += ' (corner radius %g)' % properties['mask corner radius']
    adjusted = ['%s %g' % (key, properties[key]) for key, plain in IMAGE_ADJUSTMENTS
                if isinstance(properties.get(key), (int, float)) and abs(properties[key] - plain) >= 0.5]
    if properties.get('enhanced'):
        adjusted.append('enhanced')
    if adjusted:
        look.append('adjusted: %s' % ', '.join(adjusted))
    if properties.get('instant alpha'):
        look.append('instant alpha')
    if properties.get('placeholder'):
        look.append('media placeholder')
    label = ('object %d: ' % number) if number is not None else ''
    lines = ['%s- %s%s, %s%s' % (indent, label, title, ', '.join(where), ('; ' + ', '.join(look)) if look else '')]
    # Whatever else the object has to say (a chart's type, title and data, for one).
    extra = []
    if fill:
        extra.append('fill: %s' % fill)
    for key in sorted(properties):
        if key in GEOMETRY_KEYS or key in ITEM_KEYS or key in FILL_KEYS or key in TABLE_KEYS or key in dict(IMAGE_ADJUSTMENTS):
            continue
        if kind == 'chart' and key not in CHART_KEYS:
            continue
        value = properties[key]
        if value is None or value == '' or value == [] or isinstance(value, Reference):
            continue
        if kind == 'chart' and key == 'group by' and value == 'chart row':
            continue
        if kind == 'chart' and key == 'legend showing' and value:
            continue
        extra.append('%s: %s' % (key, value_text(value)))
    for line in extra:
        lines.append('%s    %s' % (indent, line))
    if item.get('text'):
        lines.append('%s    text: %s%s' % (indent, clean(item['text']),
                                         '  <- text cut off: the box is too small for it' if properties.get('text overflows') else ''))
    if kind == 'table' and item.get('row looks'):
        text = row_looks_text(item['row looks'], properties.get('header row count') or 0)
        if text:
            lines.append('%s    %s' % (indent, text))
    if kind == 'table' and item.get('values'):
        lines.extend(table_lines(item['values'], item.get('formulas'), indent + '    ', coordinates=True))
    for child in item.get('items') or []:
        lines.extend(describe_item(child, None, indent + '    '))
    return lines


def warnings_text(warnings):
    """The app's warnings from opening the document (a Word, Excel or PowerPoint file, say)."""
    return 'Warnings from opening it (%d): %s' % (len(warnings), '; '.join(clean('%s' % one) for one in warnings[:10]) + ('; ...' if len(warnings) > 10 else ''))


def same_family(face, other):
    """Do two font names differ only by bold or italic ("HelveticaNeue-Bold", "HelveticaNeue")?"""
    def split(name):
        family, _, style = ('%s' % name).partition('-')
        return family, re.sub('(?i)bold|italic|oblique|regular|roman|medium|-', '', style)
    return split(face)[0] == split(other)[0] and not split(face)[1] and not split(other)[1]


def row_looks_text(looks, header_rows):
    """How a table's header and footer rows differ from its body rows (from {row, bold, italic,
    font name, font size, text color, background color} of each): 'rows: header row 1 bold,
    text #FFFFFF, fill #1A3C66; footer row 8 bold (body rows: Helvetica 10 pt, text #000000)'."""
    looks = [look for look in looks if isinstance(look, list) and len(look) == 7]
    body = next((look for look in looks if look[0] == header_rows + 1), None)
    if body is None:
        return None
    def look_parts(look, base):
        parts = []
        if bool(look[1]) != bool(base[1]):
            parts.append('bold' if look[1] else 'not bold')
        if bool(look[2]) != bool(base[2]):
            parts.append('italic' if look[2] else 'not italic')
        if look[3] != base[3] and not same_family(look[3], base[3]):
            parts.append('font %s' % quote('%s' % look[3]))
        if look[4] != base[4] and look[4] is not None:
            parts.append('%g pt' % look[4])
        if color_text(look[5]) != color_text(base[5]):
            parts.append('text %s' % (color_text(look[5]) or 'no color'))
        if color_text(look[6]) != color_text(base[6]):
            parts.append('fill %s' % (color_text(look[6]) or 'none'))
        return parts
    rows = []
    for look in looks:
        if look is body:
            continue
        parts = look_parts(look, body)
        if parts:
            rows.append('%s row %d %s' % ('header' if look[0] <= header_rows else 'footer', look[0], ', '.join(parts)))
    if not rows:
        return None
    base = ['%s %g pt' % (body[3], body[4] or 0)] + (['bold'] if body[1] else []) + (['italic'] if body[2] else [])
    base += ['text %s' % color_text(body[5])] if color_text(body[5]) else []
    base += ['fill %s' % color_text(body[6])] if color_text(body[6]) else []
    return 'rows: %s (body rows: %s)' % ('; '.join(rows), ', '.join(base))


def value_text(value):
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if isinstance(value, float):
        return '%g' % value
    if isinstance(value, list):
        if len(value) == 3 and all(isinstance(component, int) and 0 <= component <= 65535 for component in value) and any(component > 255 for component in value):
            return color_text(value)
        return '{' + ', '.join(value_text(element) for element in value) + '}'
    if isinstance(value, dict):
        return '{' + ', '.join('%s: %s' % (key, value_text(value[key])) for key in sorted(value)) + '}'
    if value is None:
        return 'none'
    if isinstance(value, Reference):
        return value
    if isinstance(value, text_type):
        return quote(clean(value))
    return '%s' % value
