# Pictures, shapes, diagrams, text and masters: the details

Address objects through their slide, as `read.py` names them (`image 1 of slide 3 of theDoc`, `iWork item 4 of slide 3 of theDoc`); read again before using old numbers. Every term is in `dictionary.md`.

## Cropping (masks)

```applescript
set mask frame of image 1 of slide 3 of theDoc to {40, 0, 600, 400}   -- {left, top, width, height} of the part to show
set mask shape of image 1 of slide 3 of theDoc to oval                 -- any shape type, within the mask frame
set mask shape of image 1 of slide 3 of theDoc to rounded rectangle
set mask corner radius of image 1 of slide 3 of theDoc to 40           -- that shape only, up to half its shorter side (15 to start)
set mask frame of image 1 of slide 3 of theDoc to missing value        -- uncrop
```

- The frame is in points from the top left corner of the whole picture at the size it has on the slide. Once masked, the image's `position`, `width` and `height` are those of the part that shows; `read.py` prints `mask frame {…}` and, if not a rectangle, `mask shape …`.
- Theme photo placeholders are masked already: `set file name of image 1 of slide 3 of theDoc to POSIX file "…"` replaces the picture and keeps the frame and mask.
- **A picture that fills the slide**: `set mask frame of image 1 of slide 3 of theDoc to missing value` first, so that its `width` and `height` are the whole picture's. To cover a wide slide, set its `height` to 1080 if it is wider than 16:9, else its `width` to 1920 (the other follows); centre it with `position` ({(1920 − width) / 2, (1080 − height) / 2}) and send it to the back (`move image 1 of slide 3 of theDoc to beginning of slide 3 of theDoc`). Over a photo the master's dark title is hard to read: make its text white, with a shadow (`color` and `shadow` of its `object text`, see Text below).

## Adjusting pictures

```applescript
tell image 1 of slide 3 of theDoc
    set exposure to 10
    set saturation to -100          -- black and white
    set enhanced to true            -- the automatic correction, on top of the others
end tell
```

- In percent: `exposure`, `saturation`, `contrast`, `highlights`, `shadows`, `sharpness`, `temperature`, `tint` from −100 to 100 (0 leaves the picture as it is); `noise reduction` 0 to 100; `black level` and `white level` 0 to 100, black below white (0 and 100 leave it). `read.py` prints `adjusted: …` with what differs.
- `instant alpha` (parts made transparent with Format ▸ Image ▸ Instant Alpha) can only be removed: `set instant alpha of image 1 of slide 3 of theDoc to false`.

## Fills

Shapes, text items and slide backgrounds take the fill terms of table cells and chart series:

```applescript
tell slide 9 of theDoc
    set fill color of shape 1 to {0, 30000, 50000}                          -- a color
    set start color to {65535, 65535, 65535}                                -- the slide: a gradient of two colors,
    set end color to {40000, 50000, 65535}                                  -- at its color angle (90: top to bottom)
    set gradient stops of shape 2 to {{color:{65535, 0, 0}, location:0}, {color:{65535, 65535, 0}, location:50}, {color:{0, 0, 65535}, location:100}}
    set color angle of shape 2 to 45
    set gradient type of shape 2 to radial                                  -- or linear
    set fill image of text item 3 to POSIX file "/full/path/paper.jpg"      -- a picture
    set image fill type of text item 3 to scale fill                        -- original, stretch, tile, scale fill, scale fit
    set image tint color of text item 3 to {0, 0, 40000}                    -- also image scale, image tint opacity (percent)
    set background fill type of shape 3 to no fill
end tell
```

- `background fill type` says which fill is used. A new shape's is often the theme's texture, an `advanced image fill` (`fill color` reads `missing value`). `read.py` prints an item's gradient or picture on a `fill:` line, and a slide's background when it differs from its master's.
- A `color stop` has `color`, `location` (0 to 100: on every stop or on none, which spreads them evenly), `opacity` and `midpoint`.
- Set `fill image` before `image fill type`, `image scale` or the tint ("There is no image fill to change: set the fill image first."). A slide's `fill color` set to `missing value` gives it its master's background again.
- A list copies from another object: `set gradient stops of shape 1 of slide 4 of theDoc to gradient stops of shape 2 of slide 9 of theDoc`.

## Shadows and styles

- `shadow` turns an object's shadow on and off. `shadow kind` is `drop shadow`, `contact shadow` or `curved shadow`; setting it turns the shadow on with the theme's first shadow of that kind. Then `shadow curve` (−100 to 100, curved) and `shadow perspective` (5 to 35, contact); `shadow blur`, `shadow offset`, `shadow angle`, `shadow opacity`, `shadow color` as for any shadow.
- `item style` is the number of an object's look among those at the top of the Format inspector's Style tab: 1 to 6 are the theme's, made ones follow; a text item has `missing value`. `set item style of shape 2 of slide 3 of theDoc to 3` gives a shape the theme's third shape style.
- `create item style shape 1 of slide 3 of theDoc` makes a style of an object's look and returns its number; `redefine item style shape 1 of slide 3 of theDoc` gives the object's style its look (other objects with it follow, unless `updating other items false`); `delete item style …` deletes it (objects keep their look). `define default text box text item 1 of slide 3 of theDoc` makes new text boxes look like that one.

## Combining shapes

```applescript
set s to unite shapes {shape 1 of slide 3 of theDoc, shape 2 of slide 3 of theDoc}   -- also intersect shapes, subtract shapes, exclude shapes
```

- Shapes or text items of one slide or group. The rearmost takes the new outline and keeps its style and text; the others are deleted; the command returns it. `subtract shapes` cuts the ones in front out of the rearmost.
- `set shape type of shape 1 of slide 3 of theDoc to custom` is Make Editable. A combined or editable shape's `width` and `height` are those of its outline.

## Connection lines

```applescript
tell slide 3 of theDoc
    make new line with properties {connected from:shape 1, connected to:shape 2, connection kind:corner connection}
end tell
```

- `connection kind`: `straight connection`, `curved connection`, `corner connection`. The line follows the shapes when they move; `start offset` and `end offset` leave a gap, in points, between an end and its shape. `read.py` prints `line (corner connection from shape 1 of slide 3 to shape 2 of slide 3)`.
- Set `connected from` or `connected to` to another object of the slide to reconnect an end, or to `missing value` to let go of it where it is. A line made from points cannot be connected.
- For a flow diagram: shapes in a row with equal gaps, then a connection line between each pair, all with the same stroke.

## Text

On any text (`object text of default body item of slide 2 of theDoc`, a paragraph, a word, a range), as Pages has them:

```applescript
tell object text of default body item of slide 2 of theDoc
    set shadow of paragraph 1 to true                              -- also shadow color, offset, blur, opacity, angle
    set paragraph border position of paragraph 3 to rule below     -- rule above, rules above and below, box around
    set paragraph border color of paragraph 3 to {30000, 30000, 30000}  -- also width, offset, type
    set default tab spacing of paragraph 4 to 120                  -- and tab stops: {{position:600, alignment:right, leader:"."}}
end tell
set text label string of list level 1 of list style "Bullet" of theDoc to "–"   -- every "Bullet" list of the deck
```

- `below`, `around` alone do not compile: write `rule below`, `box around`. Width 0 or type `no stroke` removes a border.
- A list style (`name of every list style of theDoc`: "Bullet", "Numbered", "Lettered", "Image", "None") has nine `list level`s: `label type`, `text label string`, `number label style`, `label indent`, `text indent`, `label size`. Set on the list style itself, a property sets all levels; `label color` is set there. In the outline of a body, prefer the theme's bullets.
- **Spelling**: `misspelled words of object text of default body item of slide 2 of theDoc` are the words the spell checker would underline (checked when asked, in each paragraph's language), each with `suggestions`; `set misspelled word 1 of object text of … to "the"` replaces one. Presenter notes are text too: `misspelled words of presenter notes of slide 2 of theDoc`.

## Masters, tagged placeholders and guides

```applescript
make new text item at master slide "Title & Bullets" of theDoc with properties {object text:"ACME confidential", position:{60, 1020}}
set card to make new shape at master slide "Blank" of theDoc with properties {position:{160, 200}, width:1600, height:700}
set placeholder tag of card to "Card"                   -- each slide of the master gets a "Card" of its own to fill
set s to make new slide at end of slides of theDoc with properties {base slide:master slide "Blank" of theDoc}
set object text of (first iWork item of s whose placeholder tag is "Card") to "Our offer"
set horizontal guides of slide 3 of theDoc to {200, 880}     -- distances from the top; vertical guides: from the left; {} clears
```

- A master's objects show on all its slides, behind theirs: change masters only for what every slide of a kind should have (a logo, a footer), or for a template.
- A **tagged placeholder** (a master's text item, shape, image or movie with a `placeholder tag`) gives each slide of the master its own copy to fill, which `read.py` labels `placeholder "Card"` and `reapply master` puts back in place. Tags are unique per master; `missing value` makes it ordinary again. On a slide, only an image or movie can be made a (media) `placeholder`.
- **Guides** of slides and masters are lines to align to; `read.py` lists them.
