#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Render a scripting definition (.sdef) as a compact Markdown reference.

usage: gen_dictionary.py <App Scripting.sdef> > dictionary.md
"""
from __future__ import print_function, unicode_literals
import sys, re, io
import xml.etree.ElementTree as ET

def types(el):
    t = el.get('type')
    if t:
        return t
    ts = []
    for c in el.findall('type'):
        ts.append(c.get('type') + (' list' if c.get('list') == 'yes' else ''))
    return ' | '.join(ts) if ts else ''

def desc(el):
    d = (el.get('description') or '').strip()
    return re.sub(r'\s+', ' ', d)

def main(path):
    root = ET.parse(path).getroot()
    out = []
    w = out.append
    classes = {}   # name -> dict(inherits, desc, props[], elems[], responds[])
    order = []
    enums, commands, records = [], [], []
    for suite in root.iter('suite'):
        sname = suite.get('name')
        for el in suite:
            if el.tag in ('class', 'class-extension'):
                name = el.get('name') or el.get('extends')
                c = classes.get(name)
                if c is None:
                    c = classes[name] = dict(inherits=None, desc='', props=[], elems=[], responds=[], suites=[])
                    order.append(name)
                if el.tag == 'class':
                    c['inherits'] = el.get('inherits')
                    c['desc'] = desc(el)
                    c['plural'] = el.get('plural')
                elif desc(el):
                    c['desc'] = (c['desc'] + ' ' + desc(el)).strip()
                if sname not in c['suites']:
                    c['suites'].append(sname)
                for p in el:
                    if p.tag == 'property':
                        if p.get('hidden') == 'yes':
                            continue
                        entry = (p.get('name'), types(p), p.get('access') or 'rw', desc(p))
                        # A later declaration of a property (an extension of the class) replaces the earlier one.
                        names = [prop[0] for prop in c['props']]
                        if entry[0] in names:
                            c['props'][names.index(entry[0])] = entry
                        else:
                            c['props'].append(entry)
                    elif p.tag == 'element':
                        c['elems'].append(p.get('type'))
                    elif p.tag == 'responds-to':
                        c['responds'].append(p.get('command') or p.get('name'))
            elif el.tag in ('enumeration', 'record-type'):
                # A later declaration of an enumeration or record type (the plugin's fuller one) replaces the earlier.
                if el.tag == 'enumeration':
                    table, entry = enums, (el.get('name'), [(e.get('name'), desc(e)) for e in el.findall('enumerator')])
                else:
                    table, entry = records, (el.get('name'), [(p.get('name'), types(p), desc(p)) for p in el.findall('property')])
                names = [known[0] for known in table]
                if entry[0] in names:
                    table[names.index(entry[0])] = entry
                else:
                    table.append(entry)
            elif el.tag == 'command':
                dp = el.find('direct-parameter')
                params = []
                for p in el.findall('parameter'):
                    params.append((p.get('name'), types(p), p.get('optional') == 'yes', desc(p)))
                res = el.find('result')
                commands.append((el.get('name'), desc(el), (types(dp), dp.get('optional') == 'yes', desc(dp)) if dp is not None else None, params, types(res) if res is not None else None, sname))
    title = root.get('title') or 'Dictionary'
    w('# %s' % title)
    w('')
    w('Generated from the scripting definition. `r` = read-only. Types after the colon; `|` separates alternatives.')
    w('')
    w('## Commands')
    w('')
    seen = set()
    for name, d, dp, params, res, sname in commands:
        if name in seen:
            continue
        seen.add(name)
        sig = '`%s`' % name
        if dp:
            sig += ' %s%s%s' % ('[' if dp[1] else '', dp[0] or 'object', ']' if dp[1] else '')
        for pn, pt, opt, pd in params:
            sig += ' %s%s %s%s' % ('[' if opt else '', pn, pt, ']' if opt else '')
        if res:
            sig += ' -> %s' % res
        w('- %s — %s' % (sig, d))
    w('')
    w('## Classes')
    w('')
    for name in order:
        c = classes[name]
        head = '### %s' % name
        if c['inherits']:
            head += ' (inherits %s)' % c['inherits']
        w(head)
        if c['desc']:
            w(c['desc'])
        if c['elems']:
            seen_e = []
            for e in c['elems']:
                if e not in seen_e:
                    seen_e.append(e)
            w('- elements: ' + ', '.join(seen_e))
        if c['responds']:
            w('- responds to: ' + ', '.join(sorted(set(c['responds']))))
        seen_p = set()
        for pn, pt, acc, pd in c['props']:
            if pn in seen_p:
                continue
            seen_p.add(pn)
            w('- `%s`%s: %s%s' % (pn, ' (r)' if acc == 'r' else '', pt, (' — ' + pd) if pd else ''))
        w('')
    if records:
        w('## Record types')
        w('')
        for name, props in records:
            w('### %s' % name)
            for pn, pt, pd in props:
                w('- `%s`: %s%s' % (pn, pt, (' — ' + pd) if pd else ''))
            w('')
    w('## Enumerations')
    w('')
    for name, items in enums:
        w('- **%s**: %s' % (name, ', '.join('`%s`' % n for n, d in items)))
    w('')
    text = u'\n'.join(out)
    (getattr(sys.stdout, 'buffer', None) or sys.stdout).write(text.encode('utf-8') + b'\n')

if __name__ == '__main__':
    main(sys.argv[1])
