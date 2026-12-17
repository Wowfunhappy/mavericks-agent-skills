# Converting: what changes on the way

`python scripts/convert.py book.numbers out.xlsx` (or `.csv`, `.pdf`) exports; `convert.py data.xlsx book.numbers` (or a `.csv`) imports. An open document is exported as it is now and stays open.

## To Excel (.xlsx)

- **One worksheet per table**, named `Sheet - Table` (cut to 31 characters). A sheet with several tables also gets a `Sheet - Drawings` worksheet for its charts and text boxes, and the workbook an `Export Summary` worksheet first: a sheet with two tables and a chart becomes three worksheets.
- Formulas stay formulas. The table's name takes row 1, **so every cell is a row lower** (B2 is B3; some tables also a column right).
- **Whole-column references become fixed ranges**: `SUMIFS(Transactions::$C, …)` becomes `$C2:$C197`, so rows added below them in Excel are not counted. Where the workbook will grow in Excel, say so.
- A highlight rule comparing with a cell to its left gets that row fixed (`I$3`): in Excel every row is then compared with the first. Compare with a cell to the right instead.
- A filter becomes plain hidden rows.
- **Print Setup**: a center header or footer is written to the left section, after a tab, so Excel prints it at the left; the margins are dropped (Excel's 0.75 and 1 inch).
- **Checking an export**: there is no Excel reader here. `convert.py` it back to .numbers and `read.py` that: a highlight rule's cell that came back fixed lacks `(relative)`. This check does not show the header and footer problem: Numbers reads its own placement back.

## To CSV

- The displayed text (`"$1,200"`, `15%`) of every row, filtered out or not, not the underlying values.
- One table gives a file; several give a **folder** `budget.csv/` of `Sheet-Table.csv` files.
- UTF-8 without a BOM: Excel garbles "−" and the like.

## From Excel (.xlsx)

Each worksheet becomes a sheet with one table "Table 1", formulas intact, **no header rows**: `set header row count of table 1 of sheet 1 of theDoc to 1`.

## From CSV

One table, no header row, with **two empty columns** added at the right. Numbers and `TRUE`/`FALSE` are typed, `007` loses its zeros, and **dates stay text** (`07/01/2013`). To make them dates, write them again in the form Numbers reads as a date on any Mac, in one statement:

```applescript
tell table 1 of sheet 1 of theDoc
    set header row count to 1
    set theDates to value of range "A2:A196"           -- {{"07/01/2013"}, …}: text
    repeat with aRow in theDates
        set s to item 1 of aRow
        set item 1 of aRow to (text 7 thru 10 of s) & "-" & (text 1 thru 2 of s) & "-" & (text 4 thru 5 of s)
    end repeat
    set value of range "A2:A196" to theDates            -- "2013-07-01": a date
    set date format of range "A2:A196" to "MMM d, y"
    set time format of range "A2:A196" to missing value
end tell
```

A month to group by (for `SUMIFS`, or a chart by month): a column with `=DATE(YEAR(A2),MONTH(A2),1)` in each row, filled down, with the date format `"MMM y"`.
