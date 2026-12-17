# Printing: the details

Each sheet has its own Print Setup, which `read.py` shows under the sheet's name (`print: …`, `header: …`, `footer: …`, with the fields `[page]`, `[pages]`, `[date …]`) and `render.py` renders. Every term is in `dictionary.md` (`sheet`, `document`).

```applescript
tell sheet "Budget" of theDoc
    set page orientation to landscape orientation
    set left header to "Budget 2015"
    set center footer to "Page "                  -- replaces the page number a new sheet has there
    make new page number at end of center footer  -- also page count, date field
    make new word at end of center footer with data " of "
    make new page count at end of center footer
end tell
set paper name of theDoc to "A4"
```

- A sheet's Print Setup: `top margin`, … in points, `auto fit` or `content scale`, `page order`, `page number start`, `headers repeated`, six headers and footers.
- `prints all sheets of theDoc` prints them all.

## Seeing and exporting the printed pages

`render.py` and a PDF from `convert.py` show each sheet whole on one page, as File > Export makes it. The pages as they print:

```bash
python scripts/render.py budget.numbers --out shots --print                # every sheet, each by its Print Setup
python scripts/render.py budget.numbers --out shots --print --sheet Budget
python scripts/convert.py budget.numbers budget.pdf --print --sheet 2       # a sheet by name or number
```

In a script: `export theDoc to POSIX file "/full/path/budget.pdf" as PDF with properties {sheet:"Budget", paginated:true}` (also `image quality`, `password`, `password hint`). It leaves the active sheet as it was. Without `sheet`, `paginated` prints the active sheet, or all of them if `prints all sheets` is on; without `paginated`, `sheet` exports that sheet whole.
