---
name: pages
description: "Use this skill whenever the user wants to create, read, edit, review or convert Apple Pages documents (.pages) with the Pages app on this Mac (Pages 5, iWork '13). Triggers include: any mention of Pages or a .pages file; a document the user has open in Pages ('the letter I have open', 'fix this paragraph', 'rewrite what I selected'); making a report, letter, flyer or other document 'in Pages', or filling in a Pages template; reading or extracting text, tables or comments from a .pages file; find-and-replace, proofreading, restyling, adding lists, images, tables, charts, headers, footers, page numbers, footnotes, tables of contents, comments or tracked changes in one; and converting between .pages and Word, PDF, ePub or plain text with Pages. Do NOT use it for Keynote (.key) or Numbers (.numbers) files, which have their own skills, or for Word files that are to stay Word files (use docx)."
---

# Pages documents

A Pages document is not edited as a file: it is edited by **scripting the running Pages app** with AppleScript. The user can have the same document open and work in it between your edits.

| Task | Approach |
|---|---|
| **Read** a document | `python scripts/read.py doc.pages` — text with structure, styles, objects, comments, changes, template placeholders |
| **See** it | `python scripts/render.py doc.pages --out shots` — one PNG per page; then Read the images |
| **Edit** or **create** | write an AppleScript body and run it with `python scripts/run.py --doc doc.pages script.applescript` |
| **Find / replace** text | `python scripts/replace.py doc.pages "old" "new"` — without `"new"` it only lists where `old` is |
| **Proofread** | `python scripts/read.py doc.pages --spelling` — the misspelled words of the body text, with suggestions (notes, headers, boxes, cells: see Verify) |
| **Fill in a template** | `read.py` marks its placeholders; see [Templates](#templates-and-placeholders) |
| **Convert** | `python scripts/convert.py in.docx out.pages`, `… doc.pages out.pdf` (also .docx .epub .txt) |
| Tables of contents, list labels, notes, tab stops, making a template | `references/text.md` |
| Word imports and exports, PDF options | `references/converting.md` |
| Look up a term | `references/dictionary.md` (every class, property, command and the values each takes) |

> Script paths are relative to this skill's directory. Use the system Python (`python`, 2.7 on this Mac). Lengths are in points (72 per inch), colors are `{red, green, blue}` from 0 to 65535, indexes start at 1.

## Rules for every task

- **Work on the open document.** Every script uses the document as it is open in Pages, and opens the file if it is not (`run.py --doc` then leaves it open; the others close what they opened). Never close a document you did not open, and never open a second copy.
- **A change goes in the same document.** "Fix", "update", "add" mean edit this document in place. Do not rebuild it or save a copy under another name unless asked.
- **Read before you edit.** Paragraph numbers and character offsets shift with every edit, yours or the user's: read again (`read.py --paragraphs M-N --no-objects` is quick) before using old numbers, and within one script edit from the end of the document toward the beginning.
- **Keep the user's formatting.** `set` the smallest range that needs changing; new text takes the formatting of what it replaces. Never `set body text` of a document that has content.
- **Save when the task is about the file**: `save theDoc` at the end of the script. If the user is working in the document with you and has not asked for a save, leave saving to them and say that the change is in the open document. (Pages autosaves within moments, after which `modified` reads false though the title bar says “Edited”: not saving undoes nothing.)
- **Verify.** Read the changed part again; after anything that affects layout, render the pages you touched and look.

## Running scripts

`run.py` takes only the *body* of a script, addresses it to Pages with the full dictionary, and with `--doc` gives you `theDoc`:

```bash
python scripts/run.py --doc ~/Documents/report.pages <<'EOF'
tell body text of theDoc
    set paragraph style of paragraph 1 to "Title"
    set bold of word 3 of paragraph 4 to true
    make new paragraph at after paragraph 4 with data "A new paragraph." with properties {paragraph style:"Body"}
end tell
return count paragraphs of body text of theDoc
EOF
```

The result prints in AppleScript's own form (`{1, "two", {3}}`); return what you need to check. An error prints with the line of your body it came from; what ran before that line stays done. The frame, for a complete script of your own:

```applescript
tell application "Pages"
    using terms from script "Pages Scripting"
        set scripting author to "Claude"
        …
    end using terms from
end tell
```

Without `using terms from` the new terms are syntax errors; inside it, keep `tell application` outermost. Handlers (`on …`) go after the frame, with their own frame inside.

New document (run without `--doc`): `set theDoc to make new document with properties {document template:template "Blank"}` (`name of every template` lists them), fill it, then `save theDoc in (POSIX file "/full/path/name.pages")`. After that first save the variable no longer finds the document: use `document "name.pages"`, or `--doc` in later scripts.

## Reading

```bash
python scripts/read.py report.pages            # everything
python scripts/read.py report.pages --paragraphs 40-60 --no-objects
python scripts/read.py report.pages --styles   # also the paragraph, character and list styles
python scripts/read.py report.pages --spelling # also the misspelled words (slower)
python scripts/read.py report.pages --changes  # only what changed since your last read
```

```
Text cut off (the box is too small for its text): object 4.
--- page 2 ---
P12 @340 [Heading 2]  Results for **2013**
P13 @357 [Body; center; rule below 1 pt #000000]  Sales rose [sharply]{color=#FF0000 single underline}.[^1] <date: May 2, 2014>
P14 @398 [Body; Numbered, level 1, numbered from 1]  <object 3><page break>
```

Under the title: the user's selection (`Selected by the user: …`), text boxes whose text is cut off, template placeholders left. `P12` is `paragraph 12 of body text of theDoc`; `@340` its character offset (`character 340 of body text`). In brackets: the paragraph style, then what is set on the paragraph itself. In the text, `**bold**`, `*italic*`, `[text](url)` for a link, `[text]{…}` for formatting that differs from the style (`style "Link"` is a character style), `[text]{placeholder 3}` for template text to type over, `[text]{deleted}` / `[text]{inserted}` for pending tracked changes. Marks stand for single characters: `<line break>`, `<tab>`, `¶` (a return, in quotes and comments), `[^1]` (a footnote or endnote), `<page number>`, `<page count>`, `<table of contents [styles; page numbers]: Intro · …>`, `<object 3>` (inline), `<anchor 3>` (where an object that moves with the text is tied), and at a paragraph's end the `<page break>`, `<column break>` or `<section break>` that ends it. `<date: …>` is a date field, as long as the date shown.

Then: headers and footers, notes, comments (`comment on object 5` is `comment 1 of iWork item 5 of theDoc`), tracked changes, the lists' labels, the objects (`object 3` is `iWork item 3 of theDoc`; a table's cells as `value {formula}`), the section masters' items (`iWork item 2 of section master 1 of section 1 of theDoc`). Not shown: formatting and fields of text in boxes; render, or ask: `properties of paragraph 12 of body text of theDoc`. `--json` gives all that was gathered (`read.py --help` lists it).

**`--changes`**: what changed since your last read (the user's edits or yours): `+` new, `-` gone, `~` changed (`[-old-]{+new+}`). Read again after your own edits.

## Text

`body text of theDoc` is the flowing text, with `paragraph`, `word`, `character` and `attribute run` elements (a run is a stretch with one formatting). A paragraph does not include the break that ends it.

```applescript
tell body text of theDoc
    -- replace, insert, delete
    set word 3 of paragraph 5 to "better"
    set characters 120 thru 134 to "new wording"            -- a range is replaced as one stretch
    make new paragraph at after paragraph 5 with data "Text" with properties {paragraph style:"Body"}
    make new paragraph at end with data "Last one"           -- also: at beginning, at before paragraph 2
    make new word at end of paragraph 6 with data " and more" -- adds to a paragraph without starting a new one
    delete paragraph 7                                        -- with its break

    -- character formatting (of any paragraph, word, character, range or attribute run), one property per line
    set bold of word 2 of paragraph 1 to true
    set font of paragraph 2 to "Georgia"
    set size of paragraph 2 to 14
    set color of words 1 thru 2 of paragraph 3 to {0, 0, 65535}
    set underline type of characters 10 thru 20 to single underline
    set link of words 2 thru 3 of paragraph 4 to "http://example.com/"       -- missing value removes it

    -- paragraph formatting
    set alignment of paragraph 2 to center                   -- left, right, center, justify, auto align
    set space after of paragraph 3 to 6
    set paragraph border position of paragraph 3 to rule below  -- rule above, rules above and below, box around
    set paragraph border color of paragraph 3 to {30000, 30000, 30000}  -- also width, offset, type (solid, … dash)
    set list style of paragraphs 8 thru 10 to "Bullet"       -- "Numbered", "Dash", … ; "None" ends the list
    set indent level of paragraph 9 to 2
    set list number start of paragraph 8 to 1                -- number this list from 1 again; missing value continues
end tell
```

- **Use named styles for structure** (`set paragraph style of paragraph 1 to "Heading"`), not font sizes; `read.py --styles` lists them. Changing a style restyles every paragraph in it: `set size of paragraph style "Heading" of theDoc to 20`. Make one with `tell theDoc to make new paragraph style with properties {name:"Quote", italic:true, first line indent:36, left indent:36}` (`left indent` is the other lines). In the Blank template paragraphs touch and headings can end a page: `set space after of paragraph style "Body" of theDoc to 8`, `set keep with next paragraph of paragraph style "Heading" of theDoc to true`.
- **Find text with `replace.py doc.pages "needle"`**: it lists every occurrence with its reference and character offset, in the body, headers, footers, footnotes, text boxes and table cells. Address what you change by offsets (`characters 340 thru 351`); word counts go wrong at punctuation.
- A new paragraph takes the list style of the one before it: after a list item, add `list style:"None"` to its properties. Never type bullets or numbers.
- **How a list looks** (`1.`, `a)`, `–`) is set per level of its list style: `references/text.md`.
- **Borders and rules** (`paragraph border …`), shadows: `references/text.md`.
- A link has no look of its own: give it the character style "Link" if the document has one, or a color and an underline.
- A line break inside a paragraph is `(character id 8232)`, a tab is `tab`; `linefeed` separates paragraphs when you set several at once (`set body text of theDoc to "Title" & linefeed & "First paragraph"`, new documents only).

## Pages, breaks, headers and footers

```applescript
set start new page of paragraph 12 of body text of theDoc to true        -- the cleanest page break: no extra character
make new page break at before paragraph 20 of body text of theDoc        -- likewise: column break, section
make new footnote at end of paragraph 9 of body text of theDoc with data "The note."
make new date field at end of paragraph 2 of body text of theDoc with properties {format:long date}  -- today's date
set header showing of theDoc to true
set footer showing of theDoc to true
tell section 1 of theDoc
    set center header to "Annual Report"
    set center footer to "Page "
    make new page number at end of center footer
    make new word at end of center footer with data " of "
    make new page count at end of center footer
    set page number format to lower roman page numbers                    -- after the page numbers are there
end tell
set left margin of theDoc to 90
```

- A break is a character that ends a paragraph. Make it `at before paragraph N`: the empty paragraph it leaves is then at the foot of the page before, not at the top of the new page (as with `at after` or `at end`).
- Most templates have headers and footers on. Turning one off deletes its text.
- A `section` begins where it is made and has its own `left|center|right header|footer` texts and page numbering (`different first page`, `page number start`, `page number format`, `reuse headers and footers`). `delete section 2 of theDoc` deletes its text too.
- A date field keeps the date it was made with (`date:` gives another; `format`: `short date`, …).
- **Notes**: `set footnote type of theDoc to document endnotes` changes all of them (`references/text.md`). Endnotes end the body text with a section break: add text before it, not `at end of body text`.
- `character offset of body text of page 2 of theDoc` says where in the body text a page begins. **Where text is**: `containing page`, `position` ({left, top} of its first line on that page) and `line height` of any text (`paragraph 12 of body text of theDoc`, a shape's text).
- **Table of contents**: `make new table of contents at before paragraph 2 of body text of theDoc with properties {included styles:{"Heading", "Heading 2"}}`; Pages keeps it up to date. Its paragraph, the page break after it, its look: `references/text.md`.
- **Something on every page** of a section (logo, band, watermark) goes on its section master, behind the text: `references/objects.md`.
- Page setup is on the document: `page width`, `page height` (612 × 792 is US Letter, 595 × 842 A4) and the four margins; text columns on the body text (`set column count of body text of theDoc to 2`, `column gutter`). Margins move the text, not the objects fixed on the pages. `hyphenation` and `use ligatures` are document settings too.

## Tables, images and shapes

Objects (`shape`, `text item`, `image`, `table`, `chart`, `line`, `group`) are made **in the text**, where they move with it, or **on a page**, where they stay put while the text goes around them:

```applescript
-- in the text: a table, image or chart goes in an empty paragraph of its own (after a paragraph's text it touches it)
tell body text of theDoc to make new paragraph at after paragraph 12 with data "" with properties {paragraph style:"Body", list style:"None", space before:12}
set t to make new table at after paragraph 13 of body text of theDoc with properties {name:"Costs", row count:4, column count:3, header column count:0}
tell body text of theDoc to make new paragraph at after paragraph 3 with data "" with properties {paragraph style:"Body", list style:"None", alignment:center}
make new image at after paragraph 4 of body text of theDoc with properties {file:POSIX file "/full/path/photo.png", width:300}
set mask frame of image 1 of theDoc to {0, 20, 300, 150}           -- crop: show this part {left, top, width, height}
-- beside paragraph 6, on the right, text going round it (on the left: x = (get left margin of theDoc))
set {x, y} to position of paragraph 6 of body text of theDoc      -- its first line's top left
make new image at before paragraph 6 of body text of theDoc with properties {file:POSIX file "/full/path/logo.png", width:120, placement:moving, position:{(page width of theDoc) - (right margin of theDoc) - 120, y}}
-- on a page, from its top left corner (placement fixed)
tell page 1 of theDoc
    set s to make new shape with properties {position:{72, 500}, width:200, height:60, shape type:rounded rectangle, object text:"Note", fill color:{60000, 60000, 52000}, shadow:false}
    set color of object text of s to {0, 0, 0}                           -- shape text is white until you say otherwise
end tell
tell table "Costs" of theDoc
    set value of cell range to {{"Item", "Qty", "Cost"}, {"Paper", 10, 4500.5}, {"Ink", 2, 60}, {"Total", "=SUM(B2:B3)", "=SUM(C2:C3)"}}
    set font name to "Helvetica Neue"                                  -- a family: headers stay bold ("HelveticaNeue", a face, makes them regular)
    set format of range "C2:C4" to currency
    set thousands separator of range "C2:C4" to true
    set alignment of range "B1:C4" to right
    set bold of row 4 to true
    set width of column "A" to 200
end tell
```

- **In a report, put tables, charts and images in the text**, where they stay with their paragraph as text is added above. `at after paragraph N` is the end of that paragraph's text (also `at end of body text`, `at before paragraph N`). One made `placement:moving` goes at its `position` (above), tied to the paragraph there as a drag ties it; with no position, where Insert puts it, centred in the column with text on both sides. `set position` later moves it the same way. `move table "Costs" of theDoc to after paragraph 20 of body text of theDoc` moves one; `character offset of` it says where it is. A table can be `inline` or `fixed`, not `moving`.
- **Address an existing object through the document** (`table "Costs" of theDoc`, `image 2 of theDoc`, `iWork item 3 of theDoc` from `read.py`), which keeps working when its placement or page changes.
- Fill a table with one `set value of <range> to {{row}, {row}}`; text starting with `=` is a formula. `range "B2:C4"`, `row 1`, `column "B"`, `cell "C3"` address cells. Give number formats to exactly the cells that hold the numbers, not to whole columns. A new table has a header row (repeated on each page it runs on to) and a header column; `row count` and `column count` resize it. `background color` (`missing value`: none), `text color`, borders and `merge` are in the dictionary under `range`.
- `fill color`, `stroke color`, `stroke width`, `shadow` (on for new shapes), `rotation`, `opacity` style shapes; `object text` is their text, formatted like any text (`set size of object text of shape 1 of theDoc to 18`). Gradient and picture fills: `references/objects.md`; a new shape's fill is the template's texture (`fill color` reads `missing value`). `set properties of shape 2 of theDoc to properties of shape 1 of theDoc` makes one item look like another; its text, size and position come too, so set those back after if they should stay.
- **Text that does not fit** a shape or text box is cut off: its `text overflows` is true, and read.py names it. Make the box bigger or the text shorter, and check again.
- **Crop** an image with `mask frame`, as above, or `mask shape` (`oval`, …); **adjust** it with `exposure`, `saturation` … Their ranges, shadow kinds, the Style tab's styles, combining and connecting shapes: `references/objects.md`.
- `wrap`, `extra space` and `text fit` say how text passes an object that is not inline. `set width of image 2 of theDoc to 120` keeps its proportions; `delete image 2 of theDoc` removes one; `set file name of image 2 of theDoc to POSIX file "/full/path/new.png"` replaces its picture, keeping its size and crop.

## Charts

Charts are native objects with their own data; never paste a picture of a chart.

```applescript
tell body text of theDoc to make new paragraph at after paragraph 4 with data "" with properties {paragraph style:"Body", list style:"None", space before:12}
set c to make new chart at after paragraph 5 of body text of theDoc with properties {chart type:column chart, width:440, height:280, ¬
    row names:{"2012", "2013"}, column names:{"Europe", "Asia", "Americas"}, data:{{120, 90, 200}, {150, 140, 210}}, ¬
    title:"Revenue by region", title showing:true, legend showing:true}
set title of value axis of c to "USD m"
set title showing of value axis of c to true
set fill color of series 1 of c to {0, 30000, 50000}
set value labels showing of series 2 of c to true
```

- `data` is a list of rows; each row is a series (named by `row names`), each column a category (`column names`), unless `group by` is `chart column`. Setting them on an existing chart resizes its grid; changing `chart type` keeps the data.
- Types: `column chart`, `bar chart`, `line chart`, `pie chart` (one row of data, a column per wedge; it keeps its proportions: set `width` or `height`), … (`chart kind`). Its `position`, `width` and `height` take in its axis labels and titles, so they shift when those change. Legend, axes, series: `references/objects.md`.
- Title a chart with what it shows, label the axes when the unit is not obvious, drop the legend (`legend showing:false`) when there is one series.

## Page layout documents (flyers, posters, cards)

```applescript
set theDoc to make new document with properties {document template:template "Blank"}
set document body of theDoc to false                     -- no body text: only objects on pages
tell page 1 of theDoc
    make new shape with properties {position:{0, 0}, width:612, height:200, fill color:{8000, 20000, 40000}, shadow:false}
    make new text item with properties {position:{36, 60}, width:540, height:60, object text:"SUMMER POOL PARTY"}
    make new line with properties {start point:{36, 460}, end point:{576, 460}, stroke width:2}
end tell
set size of object text of text item 1 of theDoc to 42
set color of object text of text item 1 of theDoc to {65535, 65535, 65535}
set alignment of object text of text item 1 of theDoc to center
make new page at end of pages of theDoc
save theDoc in (POSIX file "/full/path/flyer.pages")
```

Later objects are in front of earlier ones. Work out positions and sizes before you write, and render: text boxes do not grow with their text.

For diagrams, connection lines join items and follow them, and `unite shapes` merges shapes: `references/objects.md`.

## Comments and tracked changes

```applescript
make new comment at words 2 thru 6 of paragraph 14 of body text of theDoc with properties {text:"Is this figure right?"}
make new comment at image 1 of theDoc with properties {text:"Is this the right photo?"}   -- one per item
set comment of cell "B3" of table "Costs" of theDoc to "Was $5,400."   -- a table's comments are on its cells, one each
set change tracking of theDoc to true      -- from now on edits are recorded as insertions and deletions
```

- `read.py` lists them: `comment 2`, `change 3` of `body text of theDoc`, `comment of cell "B8" of table "Costs"` (also `comment author`).
- `accept change 3 of body text of theDoc`, `reject every change of body text of theDoc`. Go from the last change to the first when you pick several by number: numbers shift as changes go. A replacement is two changes, a deletion and an insertion.
- While changes are pending, deleted text is still in `body text` and counts in offsets and paragraph numbers, and `change tracking` cannot be turned off.
- When the user asks for edits "with track changes", turn `change tracking` on first, make the edits with the smallest ranges that say what changed, and leave the changes for the user. Do not accept your own changes. **Edits to table cells are not tracked**: comment each cell you change with its old value, as above.
- **Answering a comment** (no replies in Pages 5): add your own on the next words (one per stretch of text or item), starting "Re: " and quoting it: `make new comment at word 7 of paragraph 14 of body text of theDoc with properties {text:"Re: \"Is this figure right?\" Yes: …"}`. A cell has one comment: add a line, `tell table "Costs" of theDoc to set comment of cell "B8" to (comment of cell "B8") & linefeed & "Claude: …"`; it stays the user's, hence "Claude:". Never edit a user's comment otherwise: a changed comment keeps its author, so your words would read as theirs. Make any change asked for (the comment stays on the new text) and say what you did; `delete comment 1 of body text of theDoc` (the text stays) only when asked.
- **Your comments and changes are by "Claude"** (`run.py` and `replace.py` set the app's `scripting author`); the user's own stay theirs. Never set `author name`. For comments or changes under the user's name (when asked), begin with `set scripting author to missing value`.
- **PDFs and renders show pending changes as the window does**, by `markup view of theDoc`: `markup` (with their marks), `markup without deletions` or `final` (as if accepted); read.py says when it is not `markup`. Set it before exporting and put it back after. Plain text has them all accepted; .docx keeps them as tracked changes, with every comment (cells' too): say so when it is for other people.

## Templates and placeholders

A template's sample text is **placeholder text**: read.py shows `[Urna Semper]{placeholder 3}`, which is `placeholder text 3 of body text of theDoc`, and counts what is left under the title. Its pictures are **media placeholders**.

- `set placeholder text 3 of body text of theDoc to "Jane Doe"` fills one as typing over it does: the text keeps its look and is no longer a placeholder. The ones after it are then numbered one less: fill from the last to the first, or count within the paragraph (`placeholder text 1 of paragraph 2 of body text of theDoc`). `delete placeholder text 1 of body text of theDoc` removes one.
- Fill a media placeholder with `set file name of image 2 of theDoc to POSIX file "/full/path/photo.jpg"` (it keeps its frame and crop), then `set placeholder of image 2 of theDoc to false`; delete those there is no picture for.
- Sample text in text boxes, date fields and decoration are not marked: check the Objects and headers too.
- To make a template of a document: `references/text.md`.

## Working in the document the user has open

`selection of theDoc` is what the user has selected: text (`characters 419 thru 457 of body text of document "report.pages"`), an insertion point (`after character 453 of …`, which `make new word at (selection)` accepts and you can set), table cells (`range "A1:B2" of table 1 of …`; a cell being typed in keeps its old value until the user leaves it), the comment the user is typing in (read its `text`), a list of objects (an image in the text too: `{image 1 of document "report.pages"}`), or `{}`. read.py shows it.

- For "this paragraph" or "what I selected", work on `selection of theDoc` itself like any text: `set contents of selection of theDoc to "New wording"` (the new text is then selected), `set bold of selection of theDoc to true`, `character offset of selection of theDoc`, `selection of theDoc as text`. Selected objects or cells take their properties: `set opacity of selection of theDoc to 50`. The selection follows its text through your edits; a variable holding it keeps the old offsets.
- **A selection ending with its paragraph break** (after a triple-click; read.py's quote ends in `¶`) joins two paragraphs when you set its contents: set the characters before the break (`characters 1184 thru 1275` of a selection `1184 thru 1276`).
- `set selection of theDoc to paragraph 8 of body text of theDoc` (or `to image 1 of theDoc`, inline ones too) selects where you worked, without scrolling to it. Otherwise leave their selection and window alone.
- Changing a table doesn't end the user's typing in one of its cells.

## Verify the output

```bash
python scripts/render.py report.pages --out shots --pages 1-3     # prints shots/report-01.png …
python scripts/render.py report.pages --out shots --grid          # one overview image of all pages
```

Look at every page you created or changed: text running off a page or cut off in a box (read.py's `Text cut off`), objects missing, broken across pages, covering text or past the margins, text unreadable on its fill, a heading stranded at a page's foot (`keep with next paragraph`), empty pages or lines from stray breaks, leftover placeholders. Fix and render again. When a document must fit a page limit, cut words before shrinking type or margins. The spell checker of `read.py --spelling` accepts words of any language the Mac is set up for. It checks the body text only; ask for the rest: `misspelled words of footnote 1 of body text of theDoc` (also `of center footer of section 1 of theDoc`, `of object text of shape 1 of theDoc`, `of object text of cell "B2" of table "Costs" of theDoc`), each with its `suggestions`.

## Converting, passwords, file size

`python scripts/convert.py letter.docx letter.pages` imports with Pages (also .doc and .txt; not RTF: `textutil -convert docx file.rtf` first); `convert.py report.pages report.pdf` (or `.docx`, `.epub`, `.txt`; `--password`) exports. ePub title, author, language and cover: `references/converting.md`. An open document is exported as it is now and stays open. Word files come in with styles, tables, images, comments and tracked changes; `convert.py` and `read.py` print what Pages warned of (`warnings of theDoc`). Render the result.

- **After a Word import** the text keeps Word's formatting (`[…]{font="Times-Bold"}`) under any style, and a center footer prints at the left: `set character style of every paragraph of body text of theDoc to "None"` clears it all (bold words too); `set alignment of center footer of section 1 of theDoc to center` (`references/converting.md`).
- **A Word copy** keeps comments and pending changes (offer a copy without them); fonts, rules and some wraps change: `references/converting.md`.
- For a large file (photos are kept whole), offer `reduce file size theDoc`. Only when asked: `change password theDoc to "secret" hint "…"`, `remove password theDoc old password "secret"` (at the next `save theDoc`).

## If something fails

| Symptom | Cause and fix |
|---|---|
| Syntax error at a term from the dictionary (`A identifier can’t go after this identifier`, `Expected “from”, etc. but found class name`), or `Can’t get style` | The script is not inside `using terms from script "Pages Scripting"`, or `tell application "Pages"` is inside it: use `run.py`, or the frame above |
| `Expected expression but found “to”` (or another syntax error at a short word) | A reserved word as a name: not `before`, `front`, `its`, `st` for variables; `rule below`, `box around`, not `below`, `around` |
| `Can’t get document "Untitled"` or `Can’t set document "Untitled" to …` after a save | The document has a new name: `document "name.pages"` |
| `Can’t get paragraph 31 … Invalid index` (from `delete`: `Can’t get document "…"`), or the wrong text changed | The document changed since you read it: read again |
| -1700 from `set position of x to {left margin of theDoc, y}`, -10006 from `characters (character offset of x) thru …` | A property in a list or range is sent unread: `(get left margin of theDoc)` |
| `Access not allowed` (-10003) compiling `set color to …` in a `tell` block | A class name too: `set its color to …` (also `its paragraph style`) |
| `Can’t get character offset of "…"` | `set p to paragraph 2 of …` (or `repeat with w in …`) holds the text, not a reference: write the full reference, or use `tell` |
| `The document has no style named “…”` | `read.py --styles` lists the styles this document has |
| `Don't know how to create …` or `Can’t make or move that element into that container` on `make new shape` (image, …) | Say where: `at after paragraph N of body text of theDoc`, or `tell page 1 of theDoc to make …` |
| `The file “…” doesn’t exist.` on `make new image` | Give the full path: `file:POSIX file "/full/path/photo.png"` |
| `That item can’t have a comment.` | Section master items have none: comment nearby text |
| `AppleEvent timed out (-1712)` after two minutes, or a script that never returns | Pages is showing a dialog (a file it cannot open, a password): tell the user what you were doing and ask them to answer it |
| "The script library … is not installed" | The iWorkScripting plugin is not installed on this Mac; tell the user |

## Dependencies

Pages 5 (iWork '13) with the iWorkScripting plugin and its `Pages Scripting` script library · the system Python 2.7 with PyObjC (for `read.py`, `replace.py` and `render.py`).
