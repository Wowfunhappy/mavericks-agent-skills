# Charts: the details

Address a chart through its slide, as `read.py` names it (`chart 1 of slide 7 of theDoc`). Every term is in `dictionary.md` (`chart`, `chart axis`, `series`).

## Order of work

Make the chart, set its data, type, titles, axes and series, and **set its frame (`position`, `width`, `height`) last**: showing a title, an axis title, axis ranges (`minimum value`, `maximum value`, `major steps`) and changing `chart type` all move or resize the chart's frame.

## Text size

The chart's `font size` is the size of its legend's text; setting it makes all the chart's text (titles, labels, legend) larger or smaller in proportion, as the Chart inspector's font size buttons do. Its fonts come from the theme. `read.py` prints `font size 38`.

## Pie charts

A pie shows the first value of each series, one wedge per series. Give it one row of data, with a column per wedge, grouped by column:

```applescript
tell slide 7 of theDoc
    set c to make new chart with properties {chart type:pie chart, group by:chart column, row names:{"kg"}, ¬
        column names:{"Spring", "Summer", "Autumn"}, data:{{120, 210, 180}}, legend showing:false}
end tell
set wedgeColors to {{24000, 32000, 16000}, {34000, 22000, 12000}, {44000, 33000, 10000}}
repeat with i from 1 to count series of c
    tell series i of c
        set fill color to item i of wedgeColors
        set value labels showing to true
        set format to number                    -- a pie's labels are percentages until then
        set suffix to " kg"                     -- also prefix, decimal places
        set name showing to true                -- the wedge's name with its value
        set label distance to 120               -- from the center, % of the radius (30 to 200): past 100, outside the pie
    end tell
end repeat
set font size of c to 28
set position of c to {648, 300}                  -- the frame last
set width of c to 624                            -- a pie keeps its proportions: its height follows
```

- **Changing a chart to a pie** (`set chart type of c to pie chart`) keeps its `group by`. A chart grouped by row with one row of data then draws one wedge of 100%: `set group by of c to chart column`, then set the wedges' colors again. The Format menu does the same.
- **A pie keeps its proportions**, as in the Arrange inspector: set its `width` or its `height`, and the other follows (given both, the width wins).
- `wedge explosion` of a series pulls its wedge out (% of the radius); `pie rotation` of the chart turns the pie.
- `read.py` prints the wedges with their labels: `wedges (the columns): "Spring" #5D7D3E (value labels suffix " kg", 120% from the center; name shown), …` (`value labels percent` until `format` is set).
