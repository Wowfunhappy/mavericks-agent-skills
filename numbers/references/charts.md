# Chart details: kinds, series, trendlines, error bars, colors, fills, fonts

For making a chart, its data, axes and legend, see SKILL.md (Charts). Here `c` is a chart, as in `set c to chart 1 of sheet "Budget" of theDoc`; `read.py` shows what is set on each chart and series. Every term is in `dictionary.md` (`chart`, `series`, `chart axis`, `chart fill`, `chart font`).

## The cells a chart reads

- `values reference` and `name reference` of each `series`, and `category labels reference` of the chart, are the cells it reads (`read.py` shows them).
- **To chart the total (footer) row**, give it alone: `make new chart with data (range "A8:G8" of t) with properties {chart type:column chart}`; the header row gives the categories. With the header row too it is refused; with body rows the footer is left out.

## Pie, scatter and two-axis charts

- Pie: the header column plus one column of values; each row becomes a wedge (a series of its own). It keeps its proportions: set its `width` or its `height` (given both, the width wins).
- Scatter: the first column is x, the next y.
- Two axis: set each series' `series type` (`column chart`, `line chart`, `area chart`) and `on second value axis`; the defaults draw the first series as a line.

## Trendlines and error bars

```applescript
set trendline of series 1 of c to linear trendline       -- also polynomial trendline, moving average, no trendline, …
set trendline equation showing of series 1 of c to true
set trendline r squared showing of series 1 of c to true
set trendline of series 2 of c to polynomial trendline
set trendline order of series 2 of c to 3                 -- 2 to 6; a moving average takes trendline period
set trendline color of series 1 of c to {50000, 0, 0}     -- its line: also trendline width, trendline stroke type (short dash, …)
set trendline stroke type of series 1 of c to short dash

set error bars of series 2 of c to positive and negative  -- or positive only, negative only, no error bars
set error bar kind of series 2 of c to percentage         -- or fixed value, standard deviation, standard error, custom values
set error bar percentage of series 2 of c to 10           -- error bar fixed value, error bar deviations for the others
```

- Pie, 3D and interactive charts have no trendlines ("This type of chart has no trendlines."); their `trendline` reads `missing value`.
- A new trendline is drawn in its series' color, on a line chart right over the line, where it is hard to see: give it a color of its own or a dash, as above.
- Scatter and bubble series also have `x error bars`, `x error bar kind`, … for the x values.
- `custom values` takes the lengths from cells: `positive errors reference` and `negative errors reference`.

## Colors, fills and textures

```applescript
set chart colors of c to "Classic"                        -- the Chart Colors sets, by name or index from 1
set chart textures of c to "Wood"                         -- also chart images
set gradient stops of series 1 of c to {{color:{65535, 0, 0}}, {color:{0, 0, 65535}}}
set fill color of series 2 of c to {0, 30000, 0}
set opacity of series 2 of c to 70
set background fill type of plot area fill of c to gradient fill
set background fill type of legend fill of c to color fill
set background color of c to {60000, 60000, 60000}         -- behind the whole chart
set stroke color of c to {0, 0, 0}                         -- a border; set stroke type of c to no stroke removes it
```

- A series takes the fill terms of cells: `fill color`, `start color` and `end color`, `gradient stops` (`color stop` records; without locations the stops are spread evenly), `fill image` with `image fill type`, and `texture` (a set's name). The plot area and the legend take them through `plot area fill of c` and `legend fill of c`.
- `chart colors` (and `chart images`, `chart textures`) reads back the set only while every series still has that set's fill; after you change one series it reads `missing value`.
- A line chart takes no Chart Colors ("These chart colors can't be given to this chart."): set `stroke color` of each series.
- `legend opacity`, `plot area opacity` and a series' `opacity` are percentages.

## Labels, formats and fonts

```applescript
set custom format name of value axis of c to "Thousands"  -- or set format of value axis of c to currency, …
set value labels showing of series 1 of c to true
set value label position of series 1 of c to outside      -- each kind of chart has some positions only
set title font of c to {font name:"Georgia", font size:16, bold:true}
set labels font of value axis of c to {font size:9, text color:{30000, 30000, 30000}}
set f to labels font of value axis of c
return font size of f
```

- A `chart font` record changes only the fields it gives. Fonts: `title font`, `legend font`, `labels font` and `title font` of an axis, `value labels font` of a series, `trendline equation font`.
- Read a record's fields from a variable, as above: `font size of labels font of value axis of c` fails.
- Label formats take the same terms as cells (`format`, `decimal places`, `currency code`, `custom format name`); setting one of them switches the labels to that format.

## Series

```applescript
make new series at end of series of c with properties {values reference:range "D2:D7" of table "Expenses" of sheet "Budget" of theDoc}
delete series 3 of c
```

A new series is named after its header cell. A chart keeps at least one series ("A chart must keep at least one series."). For other cells for the whole chart, `set data of c to …` (SKILL.md).
