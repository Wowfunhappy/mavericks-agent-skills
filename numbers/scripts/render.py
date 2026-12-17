#!/usr/bin/python
# -*- coding: utf-8 -*-
"""Render a Pages, Keynote or Numbers document to PNG images, one per page.

usage: render.py FILE [--out DIR] [--prefix NAME] [--pages 2-4,7] [--dpi 110] [--grid] [--sheet NAME] [--print]

The document is exported to PDF by its own app, as File > Export > PDF
makes it, and each page of the PDF becomes DIR/NAME-<n>.png. If the document is open
in the app, what is rendered is the open document as it is now, unsaved
changes included; otherwise the file is opened, rendered and closed again.
Prints the paths of the images, one per line. Look at them with the Read tool.
With --grid the pages go into one overview image instead, small and
numbered: good for finding your way around a long document, not for
checking details.

In Keynote a page is a slide (skipped slides included). In Numbers a page is
a whole sheet, as big as what is on it: not the print layout (no paper size
or orientation, scale, headers, footers or page breaks). With --print the
sheets are on the pages File > Print gives them instead, each by its own
Print Setup; --sheet renders one sheet (by name or number). FILE can also be
a PDF (an exported one, say): its pages become images as they are.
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

APP = 'Numbers'


def parse_pages(text, count):
    wanted = []
    for part in text.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            first, last = part.split('-', 1)
            first = int(first) if first else 1
            last = int(last) if last else count
        else:
            first = last = int(part)
        for number in range(first, last + 1):
            if 1 <= number <= count and number not in wanted:
                wanted.append(number)
    return wanted


def export_pdf(app, path, pdf, sheet=None, printed=False):
    preamble, _ = iwork.document_preamble(path)
    if sheet or printed:
        folder = os.path.dirname(pdf)
        body = iwork.sheet_pdfs_body(folder, sheet, printed) + '\nif iwOpened then close theDoc saving no\nreturn iwCount'
        count = int(iwork.run(app, body, preamble, timeout=1800))
        iwork.join_pdfs(folder, count, pdf)
        return
    # Keynote leaves skipped slides out of a PDF unless told; with them, page N is slide N.
    options = ' with properties {skipped slides:true}' if app == 'Keynote' else ''
    body = '\n'.join([
        'export theDoc to (POSIX file %s) as PDF%s' % (iwork.quote(pdf), options),
        'if iwOpened then close theDoc saving no',
    ])
    iwork.run(app, body, preamble, timeout=600)


def rasterize(pdf, directory, prefix, pages, dpi):
    """PDF pages to PNG files with Quartz (PyObjC comes with the system Python)."""
    try:
        import Quartz
        from Foundation import NSURL
    except ImportError:
        iwork.die('This needs the system Python (/usr/bin/python), which has PyObjC and Quartz.')
    document = Quartz.CGPDFDocumentCreateWithURL(NSURL.fileURLWithPath_(pdf))
    if document is None:
        iwork.die('The exported PDF could not be read.')
    count = Quartz.CGPDFDocumentGetNumberOfPages(document)
    numbers = parse_pages(pages, count) if pages else list(range(1, count + 1))
    width_of_number = max(2, len(str(count)))
    scale = dpi / 72.0
    space = Quartz.CGColorSpaceCreateDeviceRGB()
    written = []
    for number in numbers:
        page = Quartz.CGPDFDocumentGetPage(document, number)
        box = Quartz.CGPDFPageGetBoxRect(page, Quartz.kCGPDFCropBox)
        rotation = Quartz.CGPDFPageGetRotationAngle(page) % 360
        width, height = box.size.width, box.size.height
        if rotation in (90, 270):
            width, height = height, width
        pixels_wide, pixels_high = int(round(width * scale)), int(round(height * scale))
        context = Quartz.CGBitmapContextCreate(None, pixels_wide, pixels_high, 8, 0, space, Quartz.kCGImageAlphaPremultipliedLast)
        Quartz.CGContextSetRGBFillColor(context, 1, 1, 1, 1)
        Quartz.CGContextFillRect(context, Quartz.CGRectMake(0, 0, pixels_wide, pixels_high))
        Quartz.CGContextScaleCTM(context, scale, scale)
        transform = Quartz.CGPDFPageGetDrawingTransform(page, Quartz.kCGPDFCropBox, Quartz.CGRectMake(0, 0, width, height), 0, True)
        Quartz.CGContextConcatCTM(context, transform)
        Quartz.CGContextDrawPDFPage(context, page)
        image = Quartz.CGBitmapContextCreateImage(context)
        target = os.path.join(directory, '%s-%0*d.png' % (prefix, width_of_number, number))
        destination = Quartz.CGImageDestinationCreateWithURL(NSURL.fileURLWithPath_(target), 'public.png', 1, None)
        Quartz.CGImageDestinationAddImage(destination, image, None)
        if not Quartz.CGImageDestinationFinalize(destination):
            iwork.die('Could not write %s' % target)
        written.append(target)
    return written, count


def contact_sheet(images, target, columns=4, cell=320):
    """A grid of small labeled copies of the page images, for an overview: as many
    columns as there are pages, up to `columns`; each page fitted into its cell."""
    import Quartz
    from Foundation import NSURL
    loaded = []
    for path in images:
        source = Quartz.CGImageSourceCreateWithURL(NSURL.fileURLWithPath_(path), None)
        image = Quartz.CGImageSourceCreateImageAtIndex(source, 0, None)
        loaded.append((path, image))
    if not loaded:
        return None
    columns = min(columns, len(loaded))
    # The cell is as tall as the tallest page needs (pages can differ: a landscape sheet among portrait ones).
    ratio = max(float(Quartz.CGImageGetHeight(image)) / Quartz.CGImageGetWidth(image) for _, image in loaded)
    width, height, label, gap = cell, int(cell * ratio), 22, 12
    rows = (len(loaded) + columns - 1) // columns
    sheet_width = gap + columns * (width + gap)
    sheet_height = gap + rows * (height + label + gap)
    space = Quartz.CGColorSpaceCreateDeviceRGB()
    context = Quartz.CGBitmapContextCreate(None, sheet_width, sheet_height, 8, 0, space, Quartz.kCGImageAlphaPremultipliedLast)
    Quartz.CGContextSetRGBFillColor(context, 0.93, 0.93, 0.93, 1)
    Quartz.CGContextFillRect(context, Quartz.CGRectMake(0, 0, sheet_width, sheet_height))
    Quartz.CGContextSelectFont(context, b'Helvetica-Bold', 14, Quartz.kCGEncodingMacRoman)
    for index, (path, image) in enumerate(loaded):
        row, column = divmod(index, columns)
        x = gap + column * (width + gap)
        y = sheet_height - gap - (row + 1) * (height + label) - row * gap
        scale = min(float(width) / Quartz.CGImageGetWidth(image), float(height) / Quartz.CGImageGetHeight(image))
        shown_width, shown_height = Quartz.CGImageGetWidth(image) * scale, Quartz.CGImageGetHeight(image) * scale
        box = Quartz.CGRectMake(x + (width - shown_width) / 2.0, y + height - shown_height, shown_width, shown_height)
        Quartz.CGContextDrawImage(context, box, image)
        Quartz.CGContextSetRGBStrokeColor(context, 0.6, 0.6, 0.6, 1)
        Quartz.CGContextStrokeRect(context, box)
        Quartz.CGContextSetRGBFillColor(context, 0.1, 0.1, 0.1, 1)
        name = os.path.splitext(os.path.basename(path))[0].rsplit('-', 1)[-1].lstrip('0') or '0'
        text = name.encode('ascii', 'replace')
        Quartz.CGContextShowTextAtPoint(context, x + 2, y + height + 5, text, len(text))
    image = Quartz.CGBitmapContextCreateImage(context)
    destination = Quartz.CGImageDestinationCreateWithURL(NSURL.fileURLWithPath_(target), 'public.png', 1, None)
    Quartz.CGImageDestinationAddImage(destination, image, None)
    Quartz.CGImageDestinationFinalize(destination)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('file')
    parser.add_argument('--grid', action='store_true', help='instead of one image per page, make one overview image of small numbered pages (NAME-grid.png)')
    parser.add_argument('--app', choices=sorted(iwork.APPS.values()), default=None)
    parser.add_argument('--out', metavar='DIR', default='.', help='folder for the images (default: the current folder)')
    parser.add_argument('--prefix', metavar='NAME', help='start of the image names (default: the document\'s name)')
    parser.add_argument('--pages', help='which pages, e.g. 1-3,7 (default: all)')
    parser.add_argument('--dpi', type=float, default=110, help='resolution (default 110; 72 is actual size in points)')
    parser.add_argument('--keep-pdf', metavar='PDF', help='also keep the exported PDF here')
    parser.add_argument('--sheet', metavar='NAME', help='Numbers: only this sheet (its name or number)')
    parser.add_argument('--print', dest='printed', action='store_true', help='Numbers: the pages as File > Print lays them out, with headers and footers')
    arguments = parser.parse_args()

    path = os.path.expanduser(arguments.file)
    if not os.path.exists(path):
        iwork.die('No such file: %s' % arguments.file)
    app = arguments.app or iwork.app_for_path(path, APP)
    if not app:
        iwork.die('Which app? Use --app Pages, --app Keynote or --app Numbers.')
    directory = os.path.abspath(os.path.expanduser(arguments.out))
    if not os.path.isdir(directory):
        os.makedirs(directory)
    prefix = arguments.prefix or os.path.splitext(os.path.basename(path.rstrip('/')))[0]
    extension = os.path.splitext(path.rstrip('/'))[1].lower()
    if extension != '.pdf' and extension not in iwork.EXTENSIONS[app]:
        # Opening it would leave an alert in the app that blocks every later script.
        iwork.die('%s does not open "%s" files.' % (app, extension))

    if (arguments.sheet or arguments.printed) and (app != 'Numbers' or extension == '.pdf'):
        iwork.die('--sheet and --print are for Numbers documents.')
    if extension != '.pdf':
        iwork.check_library(app)
        iwork.launch(app)
    work = tempfile.mkdtemp(prefix='iwork-render-')
    try:
        pdf = os.path.join(work, 'document.pdf')
        if extension == '.pdf':
            shutil.copyfile(path, pdf)      # an exported PDF: just make the images
        else:
            try:
                export_pdf(app, path, pdf, arguments.sheet, arguments.printed)
            except iwork.ScriptError as error:
                iwork.die(iwork.describe(error))
        # (A grid's page images are made aside, so as not to replace page images already in DIR.)
        written, count = rasterize(pdf, work if arguments.grid else directory, prefix, arguments.pages, arguments.dpi)
        if arguments.keep_pdf:
            shutil.copyfile(pdf, os.path.expanduser(arguments.keep_pdf))
        if arguments.grid and written:
            written = [contact_sheet(written, os.path.join(directory, prefix + '-grid.png'))]
    finally:
        shutil.rmtree(work, ignore_errors=True)
    for target in written:
        iwork.out(target)
    if not written:
        iwork.die('The document has %d pages; none matched --pages %s.' % (count, arguments.pages))


if __name__ == '__main__':
    main()
