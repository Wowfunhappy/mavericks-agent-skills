---
name: numbers
description: "Use this skill whenever the user wants to create, read, edit, analyze, chart or convert an Apple Numbers spreadsheet (.numbers) with the Numbers app on this Mac (Numbers 3, iWork '13). Triggers include: any mention of Numbers or a .numbers file; a spreadsheet the user has open in Numbers ('the budget I have open', 'total the cells I selected', 'add a column to this table'); making a spreadsheet 'in Numbers'; reading tables, formulas or charts from a .numbers file; adding or fixing formulas, formatting cells, conditional highlighting, filters, sorting, adding rows, tables, sheets or charts in one; and converting between .numbers and Excel (.xlsx), CSV or PDF with Numbers. Do NOT use it for Pages (.pages) or Keynote (.key) files, which have their own skills, or for Excel or CSV files that never pass through Numbers (use xlsx)."
---

# Numbers spreadsheets

A Numbers document is not edited as a file: it is edited by **scripting the running Numbers app** with AppleScript. The user may have the same spreadsheet open and sees every change as it happens.

A sheet is a canvas, not a grid: it holds any number of **tables**, each with its own name, size, header rows and cell coordinates (`A1` is the top left cell of *that table*), plus charts, text boxes and images placed freely.

| Task | Approach |
|---|---|
| **Read** | `python scripts/read.py book.numbers` — tables with cell coordinates, values, formulas, formats, highlighting, filters, comments; charts with the cells they plot; print setup |
| **Check formulas** | `python scripts/read.py book.numbers --errors` — mandatory after writing formulas |
| **See** it | `python scripts/render.py book.numbers --out shots` — a PNG of each whole sheet (`--print`: as it prints); then Read the images |
| **Edit** or **create** | write an AppleScript body, run it with `python scripts/run.py --doc book.numbers script.applescript` |
| **Find/replace** text | `python scripts/replace.py book.numbers "old" "new"` (without `"new"`: list the places) |
| **Convert** | `python scripts/convert.py data.xlsx book.numbers`, `… book.numbers out.xlsx` (also .csv .pdf) |
| What Excel and CSV files keep; CSV dates | `references/converting.md` |
| Look up a term | `references/dictionary.md`: every class, property, command and the values each takes (conditions, fills, trendlines, …) |

> Script paths are relative to this skill's directory. Use the system Python (`python`, 2.7). Lengths are in points, colors are `{red, green, blue}` from 0 to 65535, indexes start at 1.

## Requirements for every task

- **Work on the open document.** The scripts use the spreadsheet as it is open in Numbers, and open the file only if it is not. Never close a document you did not open; never open a copy. Numbers saves an open document that has a file by itself, seconds after each change: an edit reaches the file without `save` (`save theDoc` just makes it immediate), and so does a mistake.
- **Read before you edit**: sheet and table names, header and footer rows, where the formulas are, what formats the cells have, whether a filter hides rows. The user may have changed it since you last looked.
- **Zero formula errors.** Never finish while `read.py --errors` lists a cell. Numbers raises **no error when you write a bad formula**; the cell is just empty.
- **Use formulas, never computed results.** Write `"=SUM(B2:B9)"`, not the total you worked out. Numbers calculates as you write; there is no recalculation step.
- **Follow the user's spec literally**: exact sheet and table names, headers, and the formula they spelled out.
- **Document every assumption and hardcoded number**: its own labeled cell that formulas refer to, and a `comment` on it saying where it came from.
- **Editing an existing spreadsheet: match its conventions.** They override the guidelines here. Change the table the user means, in place; never rebuild it. Put new rows where its data goes (above the footer), give them the formats and formulas of their neighbours, and leave existing formulas alone unless asked.
- **Verify.** Read the changed table again (`read.py --table NAME`), check two or three results against their inputs by hand — an off-by-one range gives a clean, wrong number — and look at a render when layout or a chart changed.

## Running scripts

`run.py` takes only the *body* of a script, from a file or standard input, addresses it to Numbers with the full dictionary, and with `--doc` gives you `theDoc`:

```bash
python scripts/run.py --doc budget.numbers <<'EOF'
tell table "Expenses" of sheet "Budget" of theDoc
    set value of range "A6:C6" to {{"Insurance", "140", "140"}}
    set value of cell "D6" to "=SUM(B6:C6)"
    return {formatted value of cell "D6", formula of cell "D6"}
end tell
EOF
```

The result prints in AppleScript's form (`{"$280.00", "=SUM(B6:C6)"}`). On an error, nothing after the failing statement has run. The line reported is right for a `get`; for `set`, `delete` and other commands it is often the `tell` line that names the object. `--timeout SECONDS` (default 600) stops a script that hangs.

- Don't name variables after dictionary terms or AppleScript words (`before`, `after`, `end`, `st`, `data`, `title`, `value`, `format`, `position`): `Expected expression but found "to"`.
- A script of your own needs this frame; without it only Numbers' small built-in dictionary compiles:

```applescript
tell application "Numbers"
    using terms from script "Numbers Scripting"
        set scripting author to "Claude"
        get name of every sheet of document 1
    end using terms from
end tell
```

A new document has one sheet with one table ("Table 1", 22 rows, 1 header row, 1 header column): rename and resize it. **After the first `save … in`, the variable from `make new document` is dead** — use `document "name.numbers"`:

```bash
python scripts/run.py <<EOF
set theDoc to make new document
tell table 1 of sheet 1 of theDoc
    set name to "Sales"
    set column count to 3
    set row count to 4
    set value of cell range to {{"Region", "Units", "Price"}, {"North", "120", "9.5"}, {"South", "95", "11"}, {"Total", "=SUM(B2:B3)", "=AVERAGE(C2:C3)"}}
end tell
save theDoc in (POSIX file "$PWD/sales.numbers")
close document "sales.numbers"
EOF
```

`make new document with properties {document template:template "Personal Budget"}` starts from a template (`name of every template`).

## Reading

```bash
python scripts/read.py budget.numbers                      # every sheet
python scripts/read.py budget.numbers --sheet Budget --table Expenses
python scripts/read.py budget.numbers --values             # underlying values instead of displayed text
python scripts/read.py budget.numbers --json               # everything, for a program (layout: read.py --help)
python scripts/read.py budget.numbers --changes            # only what changed since your last read
```

```
## Sheet 1 "Budget"
print: portrait, auto fit; margins top 54, right 36, bottom 54, left 36, header 20, footer 20 pt
header: left "Budget 2015"; footer: center "Page [page] of [pages]"
### Table "Expenses", 4 columns x 8 rows (1 header row, 1 header column, 1 footer row), at (0, 28), 392 x 164 pt, filtered
       A | B | C | (D)
    1  | Item | Jan | Feb | Total |
    2  | Rent | $1,200 | $1,200 | $2,400 {=SUM(B2:C2)} |
    3h | Food | $310 | #ERROR {=B3÷0} | #ERROR {=SUM(B3:C3)} |
    4f | Phone | $55 | $60 | $115 {=SUM(B4:C4)} |
    look: table style 1, Helvetica 10 pt, outline 0.35 pt #000000, alternating rows #F5F5F5
    hidden rows: 3 · filtered out: 4 · hidden columns: D
    formats: B1:C1 date and time (as typed); B2:D8 currency
    highlighting: D2:D7 number greater than 500 → red fill
    filter: D number greater than 100 (on, rows that pass all rules)
    rich text: A9 **Note**: rent is [fixed]{color=#FF0000} until 2016
    comments: B2 by Dana: "Rent per the 2015 lease"
    formula errors: C3, D3

### Other objects
- chart 1 "Expenses by month" (column chart), at (40, 260), 420 x 260 pt
    categories: Expenses::A2:A7
    series 1 "Jan": Expenses::B2:B7 (linear trendline with equation, the series' color, 2 pt solid)
    legend at (60, 526)
```

A cell shows as displayed, with `{…}` its formula in coordinates (its `coordinate formula`); `#ERROR` is a formula error. Row numbers and column letters are the cell's coordinates in its table, headers included. `3h` and `(D)` are a hidden row and column, `4f` a row the filter hides; a merged range (`merged:`) shows its value in its first cell. Lines under a table appear when there is something to say: `formats:` what cells show when not `automatic` (with pop-up menu items), **`(as typed)`** where it comes from what was typed (`"$5"`, `"Jan"`) and the next value replaces it; `rich text:` cells formatted in parts (`**bold**`, `*italic*`, `[text]{…}`). Objects are numbered as scripts address them (`chart 1 of sheet "Budget" of theDoc`). `Selected by the user: range "G1:G10" of table "Monthly" of sheet "Budget"` under the title is the user's selection, which `read.py` leaves alone.

**`--changes`**: only what changed since your last read (the user's edits or yours): `+` new, `-` gone, `~` changed (`[-old-]{+new+}`), `>` moved (sorted rows: counted), under their table. Read again after your own edits.

In a script, `value of cell` is the underlying value (number, text, date, `true`/`false`, a duration in seconds, or `missing value` for an empty or error cell), `formatted value` the displayed text, `formula` the formula or `missing value`.

## Cells

```applescript
tell table "Expenses" of sheet "Budget" of theDoc
    -- one cell, a row, a block
    set value of cell "B2" to "1250"
    set value of row 5 to {"Phone", "55", "60", "=SUM(B5:C5)"}
    set value of range "A2:C4" to {{"Rent", "1250", "1250"}, {"Food", "310.5", "289"}, {"Travel", "80", "45"}}
    get value of range "B2:C4"            -- {{1250.0, 1250.0}, {310.5, 289.0}, {80.0, 45.0}}
    get formula of column "D"             -- {missing value, "=SUM(B2:C2)", …}

    -- format
    set format of range "B2:D7" to currency
    set decimal places of range "B2:D7" to 0
    set thousands separator of range "B2:D7" to true
    set bold of row 1 to true
    set background color of row 1 to {52000, 58000, 65535}
    set alignment of range "B1:D1" to right
    set bottom border of row 1 to {stroke color:{0, 0, 0}, stroke width:1, stroke type:solid}
    set width of column "A" to 140
    set comment of cell "B2" to "Rent per the 2015 lease"

    -- part of a cell's text
    set bold of word 1 of object text of cell "E2" to true
    set color of words 4 thru 5 of object text of cell "E2" to {65535, 0, 0}
end tell
```

- **Write a block in one statement.** `set value of range … to {{row}, {row}}` writes 300 × 8 cells in 2 seconds; a cell at a time takes minutes. A range (also `cell range`, the whole table) is a list of rows; a row or a column is a flat list. `missing value` empties a cell; cells beyond the end of a list are left alone.
- Write numbers as numbers (`1250`) or as text (`"1250"`, `"15%"`); either way a cell keeps its format (a currency cell stays currency). Text is read as if typed.
- **Text that looks like something else becomes it**: `"007"` → 7; `"Jan"`, `"March 5"`, `"1/2"`, `"4-5"`, `"12:30"` → dates; `"1e5"` → 100000; `"(5)"` → −5; `"TRUE"` → a boolean; `"1h 30m"` → a duration. Month names as labels are the usual victim (`read.py` then shows `date and time (as typed)`). To keep text as text, `set format of range … to text` **before** writing, or put an apostrophe first (`"'007"`).
- **Dates**: write `"2015-03-01"` (`date "3/1/2015"` depends on the Mac's language). Then `set date format of … to "MMM d, y"`, and `set time format of … to missing value` or `12:00 AM` shows.
- Formats (`format`): `automatic`, `number`, `currency`, `percent`, `date and time`, `duration`, `text`, `checkbox`, `slider`, `pop up menu`, … **`format` is what a cell shows**: `"$5"` typed in an automatic cell reads `currency`, with **`automatic format`** true until you set a format. `currency` alone shows `$1250.00`: set `decimal places` and `thousands separator` too. Percentages are stored as fractions (0.15 shows as 15%).
- `decimal places`, `thousands separator`, `negative style`, `currency code`, `date format` change only the cells they suit: `set decimal places of column "D" to 0` leaves a text header alone.
- **Custom formats**: `make new custom format at theDoc with properties {name:"Thousands", format code:"#,##0.0,\"K\""}` (spreadsheet format codes, see `format code`), then `set custom format name of range "D2:D8" to "Thousands"`; such cells read `format` `missing value`.
- `paste style range "B2:B9" from range "D2"` gives cells another's whole look, not its value. A pop-up menu: `set format of range "E2:E9" to pop up menu`, then `set pop up menu items of range "E2:E9" to {"Low", "Medium", "High"}`; its cells take only those items. Sliders and steppers take `minimum value`, `maximum value`, `increment`.
- One property per statement (`set {bold, alignment} of … to …` fails). Also `text color`, `font name`, `font size`, `italic`, `text wrap`, `vertical alignment`, `top`/`left`/`right border`, `height` of a row.
- **Fills**: `set background color of range "A1:D1" to missing value` takes one away (header cells too). `start color` and `end color` (and `color angle`) make a gradient; `gradient stops` an advanced one (`color stop` records, with a `location` on every stop or on none); `fill image` a picture file, then `image fill type` (`scale fill`, `tile`, …) and `image tint color`.
- **Your comments are by "Claude"** (`run.py` sets the app's `scripting author`); the user's own stay theirs, and `comment author of cell "B2"` says whose one is. Never set `author name`. For comments under the user's name (when asked), begin with `set scripting author to missing value`.
- **Answering a comment** (no replies, one per cell): add a line, `set comment of cell "B2" to (comment of cell "B2") & return & "Claude: …"` in the `tell` above. The comment stays the user's, so "Claude:" says who wrote the line; never change their words. On a shape or text box (one comment each), put yours on its text (`make new comment at word 1 of object text of shape 1 of sheet "Budget" of theDoc`), starting "Re: ".
- **Part of a cell's text** (`object text`, as above) also takes `italic`, `font`, `size`, `underline type`; formatting all of it formats the cell. A link goes on the whole text: `set link of object text of cell "E2" to "https://…"`.
- `merge range "B9:C9"` / `unmerge range "B9:C9"` (not across header and body cells); `name of every merged range` lists them. `clear range "A8:D8"` empties cells and keeps their formats.
- **Rows that are hidden or filtered out (`3h`, `4f`) are skipped** by range formatting, `clear`, `missing value` and making or changing highlight rules, and `add row` and `set row count` do nothing while a filter is on: `set filtered of t to false` (or unhide the rows) first, then back on. Values are written into them as usual.

## Formulas

```applescript
tell table "Expenses" of sheet "Budget" of theDoc
    set value of cell "D7" to "=SUM(D2:D6)"
    return name of (every cell whose formula error is not missing value)    -- {} when all is well
end tell
```

```bash
python scripts/read.py budget.numbers --errors     # every table; exit status 1 if any cell has an error
```

- **Write references as coordinates**: `B2`, `$B$2`, `B2:B9`, a whole column `B`, a whole row `2:2`; in another table `Expenses::B2`, `Expenses::B`, on whatever sheet it is (`Budget::Expenses::B2` only when two sheets have a table of that name). Commas between arguments.
- **`formula` reads back as Numbers shows it**, not as written: `=B2*Inputs::B$4` may come back as `=Jan Rent×Rate $Tax` — header names for coordinates, `×` `÷` `−` `≤` `≥` `≠`. **`coordinate formula of cell "D7"`** gives it with coordinates (`=B2×Inputs::B$4`), the form to audit, copy or change; both forms can be written.
- **Copy a formula down or across with `fill down range "D2:D9"`** (also `fill right`, `fill up`, `fill left`): the first cell of the range goes to the others with its references adjusted and its format, as Autofill does.
- **A bad formula fails silently.** An unknown function, a reference to a missing table or cell (kept as `#REF!`) or a division by zero leaves the cell empty, with no error; `formula error of cell "D7"` then says what is wrong ("Numbers can’t be divided by zero."). Check with one of the two commands above after every write. Setting `formula` (rather than `value`) of a cell refuses a syntax error with an error.
- The classic Excel functions work: `SUM`, `AVERAGE`, `IF`, `IFERROR`, `SUMIF(S)`, `COUNTIF(S)`, `AVERAGEIF(S)`, `VLOOKUP`, `INDEX`, `MATCH`, `OFFSET`, `INDIRECT`, `ROUND`, `SUMPRODUCT`, `EDATE`, `EOMONTH`, `DATEDIF`, `PMT`, `NPV`, `IRR`, `RANK`, `CONCATENATE`. **Missing: `TEXT`, `IFS`, `SWITCH`, `XLOOKUP`, `TEXTJOIN`, `CONCAT`, `MAXIFS`, `SUBTOTAL`, `XNPV`.**
- **No array formulas.** `=SUMPRODUCT((B2:B9="x")*C2:C9)` in a row of the data uses that row's cells only (a wrong number, no error), elsewhere it is an error; use `SUMIFS`/`COUNTIFS` or a helper column.

## Conditional highlighting and filters

```applescript
tell table "Expenses" of sheet "Budget" of theDoc
    make new highlight rule at end of highlight rules of range "D2:D7" with properties {condition:number greater than, value:500, highlight style:red fill}
    make new highlight rule at end of highlight rules of range "C2:C7" with properties {condition:number greater than, value:cell "B2", bold:true}
    set properties of highlight rule 1 of range "D2:D7" to {condition:number between, value:100, second value:400}
    delete highlight rule 1 of range "C2:C7"
    make new filter rule at end of filter rules with properties {column:column "D", condition:number greater than, value:100}
    set filtered to true
end tell
```

- **The value must suit the condition**: a number for `number …` (`500`, not `"500"`), text for `text …`, a date for `date …` (`(current date) - 30 * days`) or a count with a `unit` (`{condition:date in last, value:7, unit:calendar days}`; `ago:true` counts back); `number in top` takes `unit:ranked values` or `percent`. All: `condition kind`.
- A highlight rule's `value` can be a cell, relative to each cell of the range (`cell "B2"` for `C2:C7` is the cell to its left), with `$` for a column or row that stays (`cell "$H2"` for `B2:G7`: column H of each row, so one rule compares every month with its budget); a filter rule's can't.
- Style: `highlight style` (`red fill`, `bold text`, …), or your own `bold`, `italic`, `text color`, `background color`; with neither, the inspector's default.
- **The rules of a range are those of its cells**: making or changing a rule on cells with different rules gives every cell all of them. Work on ranges whose cells share their rules (as `read.py` lists them). The first rule a cell meets styles it.
- **A filter rule needs `column` when it is made** (else error -1715). A row passes a column's rules if it passes any of them; `filter mode` (`all rules`, `any rule`) combines the columns, `filtered` turns the filter on and off.

## Rows, columns, tables and sheets

```applescript
tell table "Expenses" of sheet "Budget" of theDoc
    add row below row 6                       -- a body row with the formats of row 6
    set value of row 7 to {"Gifts", "25", "40", "=SUM(B7:C7)"}
    set row count to 10                       -- more body rows, above the footer
    delete row 9
    add column after column "D"
    set value of cell "E1" to "Share"
    sort by column "D" direction descending   -- body rows only; also by {column "B", column "D"} direction {ascending, descending}
    set hidden of column "E" to true
    fit width column "A"                      -- to its content (wrapped text stays wrapped); also fit height, or the table
end tell
```

- `make new row at end of rows` and `set row count` add body rows above the footer rows; `add row below row N` / `add row above` copy row N's formats. Also `add column before`, `make new row at after row 3`; `header row count`, `header column count`, `footer row count`.
- A new row takes the formats of the row above; its formulas are filled in only when the whole column has the same one, so write them. A new column takes its neighbour's formats and the footer's formula (`=SUM(E2:E8)`): clear it where a sum means nothing. A total `=SUM(B2:B6)` grows with rows added inside the range or just below it. A chart made from a range misses a row added at the end and takes in a column inserted inside or at the start of its cells as a new series; so does a row inserted inside them when the series are rows, and the colors change. Check `read.py` after either.
- **`sort` moves rows as the column menu's Sort does**: their formulas and comments go along, but charts and other tables' formulas keep their cells, which now hold another row: a chart of row 3 "Groceries" shows "Utilities". Sort before making those, or fix them after.
- `set row count` shrinks a table only over empty rows at the end of its body (a filled-in formula is not empty): `delete row N` first.
- Renaming a sheet or a table (`set name of table "Inputs" of s to "Assumptions"`) keeps the formulas that refer to it working.
- The Table inspector's settings are table properties: `table style` (1–6), `alternating rows`, `outline`, `horizontal gridlines`, `header rows repeated`, `auto fit rows`, `font size`, ….

```applescript
tell theDoc
    set s to make new sheet with properties {name:"Summary"}
    tell s
        tell table 1                          -- a new sheet comes with "Table 1", 5 columns x 10 rows
            set name to "Totals"
            set row count to 3
            set column count to 2
            set value of cell range to {{"Measure", "USD"}, {"Spent", "=SUM(Expenses::D2:D7)"}, {"Largest", "=MAX(Expenses::D2:D7)"}}
        end tell
        make new table with properties {name:"Notes", row count:4, column count:2, header row count:1, header column count:0, position:{40, 160}}
    end tell
    duplicate sheet "Budget" with properties {name:"Budget 2016"}
    move sheet "Summary" to before sheet 1
    set active sheet to s                     -- show it: a new sheet is not shown
end tell
```

- Sheet changes leave the sheet shown alone (deleting it shows the one before). `position` is from the top left of the sheet. `set row count` and `column count` grow a table over whatever is below or beside it; `add row` pushes the objects under it down. Leave room, and check the render.
- Also `make new text item with properties {object text:"…", position:{…}}`, `shape` (`shape type:rounded rectangle`), `image` (`file:POSIX file "/path/pic.png"`), `line`; `delete` removes any of them, a table or a sheet. A new shape's fill is the template's texture (`fill color` reads `missing value`). `set properties of shape 2 of sheet 1 of theDoc to properties of shape 1 of sheet 1 of theDoc` makes one item look like another; its text, size and position come too, so set those back after if they should stay.

## Charts

A chart shows cells of a table and follows them when they change.

```applescript
tell sheet "Budget" of theDoc
    set t to table "Expenses"
    set c to make new chart with data (range "A1:C7" of t) with properties {chart type:column chart, title:"Expenses by month", title showing:true}
    set title of value axis of c to "USD"
    set title showing of value axis of c to true
    -- size and place it last: titles, labels and the legend change the chart's box
    set width of c to 420
    set height of c to 260
    set position of c to {40, 260}
    set legend position of c to {60, 526}     -- under the chart: {x + 20, y + height + 6}
end tell
```

- The range includes the header row and header column, which name the series and the categories; leave the footer out. Columns are the series unless `group by:chart row`. Cells that are apart: `with data {range "A1:B7" of t, range "D1:D7" of t}`.
- **Check what a new chart took** (`read.py`). The footer row is left out; to chart a total row: `references/charts.md`.
- Types: `column chart`, `bar chart`, `line chart`, `area chart` (each also `stacked …`), `pie chart`, `scatter chart`, `bubble chart`, `mixed chart`, `two axis chart`; more under `chart kind` in the dictionary. Setting `chart type` keeps the data.
- **The legend starts on the chart's top edge, over the title.** `legend position` is in sheet coordinates: move it under the chart as above and keep 20 pt free there, or `set legend showing of c to false` when there is one series. The chart's `position`, `width` and `height` then take it in, as the Arrange inspector's do; resizing the chart later moves the legend with it.
- **Chart colors repeat after 6 series**: the 7th has the 1st one's color. With more series, give each its `fill color`.
- To chart other cells: `set data of c to range "A1:D9" of t`, or whole columns, which follow the table as it grows: `{column "A" of t, column "B" of t}`.
- `value axis` and `category axis` have `title`, `title showing`, `minimum value`, `maximum value`, `format` or `custom format name` of their labels. A column chart's value axis may start far above 0 ($2,900 under totals of $2,990 to $3,200): `set minimum value of value axis of c to 0`. A `series` has `fill color`, `stroke color`, `value labels showing`, `symbol type` (`circle symbol`, …).
- **Pie, scatter and two-axis data; series; trendlines, error bars, Chart Colors, gradient, image and texture fills, opacity, fonts**: `references/charts.md`. In short:

```applescript
set trendline of series 1 of c to linear trendline        -- not on pie, 3D or interactive charts; drawn in the series' color: give it its own
set chart colors of c to "Classic"                         -- not on line charts
```

## Printing

Each sheet has its own Print Setup (`page orientation`, margins, `auto fit`, headers and footers with page numbers), the document a `paper name`: `references/printing.md`.

## What the user selected

`selection of theDoc` is a range when cells are selected (a cell being typed in keeps its old value until the user leaves it), an insertion point in an item's text, the comment the user is typing in, else a list of items (`read.py` shows it). Work on it directly:

```applescript
if class of (selection of theDoc) is range then
    set decimal places of selection of theDoc to 0
    return {name of table of (selection of theDoc), name of selection of theDoc, value of selection of theDoc}   -- {"Expenses", "B2:C6", {{…}, …}}
end if
```

`table of` any range, row, column or cell is its table; a whole selected column (`D1:D9`) includes the header and footer cells. It takes the properties of any range; `name of first cell of (selection of theDoc)`, `name of last cell of …`, `address of row of last cell of …` give its corners, for a formula or the cell below it.

- Leave the selection alone unless asked; `set selection of theDoc to range "B2:C6" of table "Expenses" of sheet "Budget" of theDoc` shows the user a place.
- Changing a table doesn't end the user's typing in one of its cells.

## Verify the output

```bash
python scripts/read.py budget.numbers --errors
python scripts/render.py budget.numbers --out shots      # prints shots/budget-01.png …
```

The render shows each sheet whole on one page, as a PDF from `convert.py` does: not as it prints. **`--print`** (both scripts) gives the pages File > Print makes, by each sheet's Print Setup; `--sheet "Budget"` takes one sheet. Look for clipped numbers or cut-off text (widen the column), tables or charts overlapping, a legend over a title, labels that turned into dates (`January` for `Jan`), wrong number formats (`$1250.00`, 1500% for 15%, `12:00 AM` after a date), and totals that do not match their rows. Comments do not print.

## Converting

```bash
python scripts/convert.py budget.numbers budget.xlsx     # or budget.pdf, budget.csv
python scripts/convert.py budget.xlsx imported.numbers   # or from a .csv
```

An open document is exported as it is now and stays open. `convert.py` and `read.py` print what Numbers warned of on opening an Excel file (`warnings of theDoc`). What each format keeps: `references/converting.md`. In short:

- **To .xlsx**: a worksheet per table, every cell a row lower; whole-column references become fixed ranges (`$C2:$C197`), a center header moves to the left (converting back hides this), margins are dropped.
- **To .csv**: the displayed text of every row; several tables give a folder of files.
- **From .xlsx**: no header rows: `set header row count of table 1 of sheet 1 of theDoc to 1`.
- **From .csv**: one table, no header row, two empty columns added. **Dates stay text**: the reference turns them into dates.

**File menu**, only when asked: `change password theDoc to "secret" hint "the usual"` and `remove password theDoc old password "secret"` (both at the next `save theDoc`; `read.py` shows a password), `reduce file size theDoc`, `save as template theDoc in (POSIX file "/full/path/Budget.nmbtemplate")` (or `name "Budget"`: the Template Chooser).

## Financial models

Unless the user says otherwise, or the existing file already does something else.

- Formulas refer to the assumptions' cells (`=B5*(1+Inputs::$B$3)`, never `=B5*1.05`) and are consistent across every period; guard denominators that can be zero.
- Blue text for hardcoded inputs (`set text color of range "B2:C6" to {0, 0, 65535}`), black for formulas, green (`{0, 32768, 0}`) for links to another table; yellow `background color` for cells the user should fill in.
- Currency with thousands separator and no decimals, the unit named in the header; negatives in parentheses (`negative style` → `parentheses`); percentages with one decimal; years as text (`"'2024"`).

## If something fails

| Symptom | Cause and fix |
|---|---|
| Syntax error at a term from the dictionary (`A "error" can't go after this property`) | The script is not inside `using terms from script "Numbers Scripting"`: use `run.py`, or add the frame |
| `Can't make … into type specifier`, `Can't set sheet "Budgte" … to 5` | A misspelt property, sheet or table name |
| A formula cell is empty | The formula has an error: `read.py --errors`; see Formulas |
| A label turned into a date or lost its zeros; a number lost its currency format | See the bold bullets under Cells |
| `Can't get cell "F9"`, `Can't set cell "F9" … to …`, `The range value cannot be retrieved` | The table is smaller than that: set `row count` / `column count` first |
| Formatting or a rule change missed some rows; `add row` or `set row count` did nothing; a cell won't empty | The rows are hidden or filtered out: turn the filter off (`set filtered of t to false`) or unhide them first |
| `Can't get document "…"` | After `save … in` the document has a new name: `document "name.numbers"`. |
| `Invalid table name.` | Another table of the sheet has that name |
| "The table is locked." | The user locked it; ask before `set locked of table … to false` |
| "The pop-up menu of the cell has no such item." | A pop-up menu cell takes only its items (`formats:` in `read.py` lists them) |
| "The value of this condition must be a number, or a cell." | The `value` doesn't suit the `condition`: `500`, not `"500"` |
| "A filter rule is made with properties that give its column …" (-1715) | Give `column:column "D"` when making a filter rule |
| A script never returns | Numbers is showing a dialog; tell the user what you were doing and ask them to answer it |
| "The script library … is not installed" | The iWorkScripting plugin is not installed on this Mac; tell the user |

## Dependencies

Numbers 3 (iWork '13) with the iWorkScripting plugin and its `Numbers Scripting` script library · the system Python 2.7 with PyObjC (for `read.py`, `render.py` and `replace.py`).
