# Converting: what changes on the way

`python scripts/convert.py IN OUT`: the app opens IN and saves or exports OUT by its extension. An open document is exported as it is now and stays open. Every term is in `dictionary.md` (`export`, `export options`, `document`).

## From Word

- Styles, tables, images, comments and tracked changes come in. RTF does not (Pages 5 refuses it): `textutil -convert docx file.rtf` first.
- **What Pages warned of** when opening it (fonts it replaced, things it left out) is `warnings of theDoc`, `{}` when none; `convert.py` and `read.py` print it. Opening such a file in Pages also shows the Warnings window, as from the Finder.
- **The text keeps Word's own formatting** (read.py: `[…]{font="Times-Bold" size=18}`), and giving a paragraph a style does not clear it. To start from the styles:

```applescript
set character style of every paragraph of body text of theDoc to "None"    -- every override goes: fonts, sizes, bold and italic words
set paragraph style of paragraph 1 of body text of theDoc to "Title"       -- then style the headings, which were only bold text
set alignment of center footer of section 1 of theDoc to center           -- an imported center footer prints at the left otherwise
```

  Read the document first, and make bold or italic again the words that were (read.py: `**word**`, `*word*`).

## To Word

Comments (cells' too) and pending tracked changes go into the copy: when it is for other people, offer a copy without them (accept or reject the changes, delete the comments, in a copy). Pages itself, as from File > Export:

- writes every font by name: Word replaces those it lacks (Helvetica Neue, Avenir on Windows), and lines and pages break elsewhere;
- keeps paragraph fills (`paragraph background color`), not paragraph rules (`rule above`, `rule below`, borders);
- adds a line break at the end of the paragraph before a comment that starts a paragraph;
- exports an item moving with the text at the left margin, with automatic wrap, as wrapping on its left only, so that Word puts no text beside it;
- writes formula results with their values, but custom number formats (a "+" before positive numbers) may be lost.

Check the copy by importing it again (`convert.py copy.docx check.pages`) and reading and rendering that.

## PDF

- **Tracked changes show as the window shows them**: `markup view of theDoc` is `markup` (marked), `markup without deletions` or `final` (as if accepted). `set markup view of theDoc to final` before exporting a clean copy, and put it back after; read.py says when it is not `markup`. It is saved with the document.
- `export theDoc to POSIX file "/full/path/report.pdf" as PDF with properties {image quality:Good, password:"secret", password hint:"the usual"}`: `image quality` Good, Better or Best (without it, Best, as the pictures are); `convert.py --password` gives the password only.
- The layout is the print layout: Pages' Print panel has nothing more.

## ePub

For ePub metadata, `export theDoc to (POSIX file "/full/path/book.epub") as epub with properties {title:"…", author:"…", genre:"…", language:"French", cover:true}` (defaults: the document's name, the user's full name, the user's language; `cover` makes page 1 the cover image). Text before the first heading becomes a "Title Page" chapter.
