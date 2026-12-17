# Tables of contents, lists, borders, notes, tab stops and templates: the details

Every term is in `dictionary.md`.

## Tables of contents

```applescript
make new table of contents at before paragraph 2 of body text of theDoc with properties {included styles:{"Heading", "Heading 2"}}
```

- It lists the paragraphs of those styles (by default the template's Title and Heading styles). Pages keeps it up to date: check its `entries`; there is no update to run.
- Its paragraph takes the next one's style ("Heading"): make it "Body".
- A page break follows it, as the Insert menu does. To stay on the page: `set character ((character offset of table of contents 1 of theDoc) + 1) of body text of theDoc to linefeed`.
- Later: `included styles` (a list of styles: `name of` each), `showing page numbers`, `scope`, and per level `set left indent of entry style "Heading 2" of table of contents 1 of theDoc to 18`.
- Set `included styles` again just before a Word export, or Word's copy may also list the style last taken out.

## How lists look

The labels of a list are set per level of its list style, for every list in that style:

```applescript
set number label style of list level 2 of list style "Numbered" of theDoc to letter lower paren two    -- a)
set text label string of list level 1 of list style "Bullet" of theDoc to "–"
```

- Also `label type`, `number label tiered` (1.1), `label indent`. Set on the list style itself, they set all nine levels.
- `read.py` lists the labels of the levels in use under `## Lists`.

## Borders, rules and shadows of paragraphs

- `paragraph border position` (`rule below`, `rule above`, `rules above and below`, `box around`), `paragraph border color`, `paragraph border width`, `paragraph border offset`, `paragraph border type` (solid, … dash), on paragraphs and on paragraph styles. Given only a color or width, the border goes below; width 0 or type `no stroke` removes it.
- Rules do not go into a Word copy; paragraph fills (`paragraph background color`) do.
- `set shadow of paragraph 1 of body text of theDoc to true`; also `shadow color`, `shadow offset`, `shadow blur`, `shadow opacity`, `shadow angle`.

## Footnotes and endnotes

- `set footnote type of theDoc to document endnotes` (or `section endnotes`, `page footnotes`) changes all of them; also `footnote format` and `footnote numbering`.
- Endnotes end the body text with a section break, after which they print: add text before it, not `at end of body text`.

## Tab stops

`set tab stops of paragraph style "Body" of theDoc to {{position:432, alignment:right, leader:"."}}` (also on paragraphs), then `tab` in the text, for dot-leader lines.

## Making a template

`set placeholder of paragraph 3 of body text of theDoc to true` makes text a placeholder, to be typed over; then `save as template theDoc in (POSIX file "/full/path/Report.template")` (`name "Report"` instead adds it to the Template Chooser: only when asked).
