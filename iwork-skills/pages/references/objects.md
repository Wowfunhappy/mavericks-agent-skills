# Images, shapes, charts and diagrams: the details

Address items through the document (`image 2 of theDoc`, `iWork item 5 of theDoc`, as `read.py` numbers them). The numbers change as items come and go, and items on the pages (fixed or moving) come before inline ones: read again before using old numbers. Every term is in `dictionary.md`.

## Cropping (masks)

```applescript
set mask frame of image 1 of theDoc to {40, 0, 300, 200}   -- {left, top, width, height} of the part to show
set mask shape of image 1 of theDoc to oval                 -- any shape type, within the mask frame
set mask shape of image 1 of theDoc to rounded rectangle
set mask corner radius of image 1 of theDoc to 24           -- that shape only, up to half its shorter side (15 to start)
set mask frame of image 1 of theDoc to missing value        -- uncrop
```

- The frame is in points from the top left corner of the whole picture at the size it has on the page. Once masked, the image's `position`, `width` and `height` are those of the part that shows; `read.py` prints `mask frame {…}` and, if not a rectangle, `mask shape …`.
- `mask shape` given to an image without a mask crops the whole picture to that shape.
- `set file name of image 1 of theDoc to POSIX file "…"` replaces the picture and keeps its size and mask.

## Adjusting pictures

```applescript
tell image 1 of theDoc
    set exposure to 10
    set saturation to -100          -- black and white
    set enhanced to true            -- the automatic correction, on top of the others
end tell
```

- In percent: `exposure`, `saturation`, `contrast`, `highlights`, `shadows`, `sharpness`, `temperature`, `tint` from −100 to 100 (0 leaves the picture as it is); `noise reduction` from 0 to 100; `black level` and `white level` from 0 to 100, black below white (0 and 100 leave it). `read.py` prints `adjusted: …` with what differs.
- `instant alpha` (parts made transparent with Format ▸ Image ▸ Instant Alpha) can only be removed: `set instant alpha of image 1 of theDoc to false`.

## Fills

Shapes and text boxes take the fill terms of table cells and chart series:

```applescript
set fill color of shape 1 of theDoc to {60000, 60000, 52000}               -- a color
set start color of text item 1 of theDoc to {65535, 65535, 0}              -- a gradient of two colors,
set end color of text item 1 of theDoc to {0, 65535, 65535}                -- at its color angle
set gradient stops of shape 1 of theDoc to {{color:{65535, 0, 0}, location:0}, {color:{0, 0, 65535}, location:100}}   -- an advanced gradient
set gradient type of shape 1 of theDoc to radial                           -- or linear
set fill image of shape 2 of theDoc to POSIX file "/full/path/paper.jpg"   -- a picture
set image fill type of shape 2 of theDoc to tile                           -- original, stretch, tile, scale fill, scale fit
set image tint color of shape 2 of theDoc to {0, 40000, 0}                 -- also image scale, image tint opacity (percent)
set background fill type of shape 3 of theDoc to no fill
```

- `background fill type` says which fill an item has. A new shape's is the template's texture, an `advanced image fill`, and its `fill color` reads `missing value`; `read.py` prints such fills on a `fill:` line under the item.
- A `color stop` has `color`, `location` (0 to 100: on every stop or on none, which spreads them evenly), `opacity` and `midpoint`.
- Set `fill image` before `image fill type`, `image scale` or the tint ("There is no image fill to change: set the fill image first.").
- A list can be copied from another item: `set gradient stops of shape 2 of theDoc to gradient stops of shape 1 of theDoc`.

## Shadows and styles

- `shadow` turns an item's shadow on and off. `shadow kind` is `drop shadow`, `contact shadow` or `curved shadow`; setting it turns the shadow on, with the theme's first shadow of that kind. Then `shadow curve` (−100 to 100, curved shadows) and `shadow perspective` (5 to 35, contact shadows); `shadow blur`, `shadow offset`, `shadow angle`, `shadow opacity`, `shadow color` as for any shadow (their ranges per kind are in the dictionary).
- `item style` is the number of an item's look among those at the top of the Style tab: 1 to 6 are the template's, made ones follow; a text item has `missing value`. `set item style of shape 2 of theDoc to 3`.
- `create item style shape 1 of theDoc` makes a style of the item's look and returns its number; `redefine item style shape 1 of theDoc` gives the item's style its look (other items with it follow, unless `updating other items false`); `delete item style shape 1 of theDoc` deletes its style (the items keep their look and have style 1). `define default text box text item 1 of theDoc` makes new text boxes look like that one.

## Combining shapes

```applescript
set s to unite shapes {shape 1 of theDoc, shape 2 of theDoc}   -- also intersect shapes, subtract shapes, exclude shapes
```

- Shapes or text items of one page or group. The rearmost takes the new outline and keeps its style and text; the others are deleted; the command returns it. `subtract shapes` cuts the ones in front out of the rearmost.
- `set shape type of shape 1 of theDoc to custom` is Make Editable. A combined or editable shape's `width` and `height` are those of its outline, not of a box.

## Connection lines

```applescript
make new line at page 1 of theDoc with properties {connected from:shape 1 of theDoc, connected to:shape 2 of theDoc, connection kind:corner connection}
```

- `connection kind`: `straight connection`, `curved connection`, `corner connection`. The line follows the items when they move. `start offset` and `end offset` leave a gap, in points, between an end and its item.
- Set `connected from` or `connected to` to another item to reconnect an end, or to `missing value` to let go of it where it is.
- Both ends are on the line's page (or group), not on lines and not on items in the text. A line made from points cannot be connected.

## Charts

- In the text a chart's title is above its legend. Its `legend position` (the legend's top left on the page) can be inside the chart, or right of it or below, where the chart grows to hold it: keep it within the column. Above the chart or left of it is refused.
- More under `chart axis` and `series` in the dictionary: `minimum value`, `maximum value`, `major steps`, `gridlines showing`, `prefix`, `suffix`; `stroke color`, `symbol type`, `connection`.

## Text around items

- `wrap`: `automatic wrap`, `wrap around`, `wrap above and below`, `no wrap`, …; `extra space` is the gap in points. Text doesn't wrap around inline items, and their `text fit` is refused: set `placement` to `moving` or `fixed` first.
- `text fit`: `box fit`, or `outline fit` for text that follows a picture's outline; `wrap alpha` (percent) is then how opaque the picture's edge must be, and `missing value` for other items.

## On every page: section masters

Something on every page of a section (a logo, a band, a watermark) goes on its section master, drawn behind the text of the pages that show it (`shown on` of the master):

```applescript
tell section master 1 of section 1 of theDoc to make new shape with properties {position:{0, 0}, width:612, height:24}
move shape 1 of page 1 of theDoc to section master 1 of section 1 of theDoc
```

`read.py` lists their items under `## Section masters` (`iWork item 2 of section master 1 of section 1 of theDoc`).
