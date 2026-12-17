---
name: keynote
description: "Use this skill whenever the user wants to create, read, edit, review, present or convert Apple Keynote presentations (.key) with the Keynote app on this Mac (Keynote 6, iWork '13). Triggers include: any mention of Keynote or a .key file; a presentation the user has open in Keynote ('the deck I have open', 'fix slide 4', 'make what I selected bigger'); making slides, a deck or a talk 'in Keynote'; reading or summarizing the slides, notes, tables, charts or comments of a .key file; adding, reordering or restyling slides, masters, text, images, shapes, tables, charts, builds, motion paths, transitions, presenter notes or comments in one; setting how a slideshow plays (self-playing, soundtrack); and converting between .key and PowerPoint, PDF (also handouts and outlines), images, HTML or a movie with Keynote. Do NOT use it for Pages (.pages) or Numbers (.numbers) files, which have their own skills, or for PowerPoint files that are to stay PowerPoint files (use pptx)."
---

# Keynote presentations

A Keynote deck is not edited as a file: you **script the running Keynote app** with AppleScript (slides, masters, text, shapes, images, tables, charts, builds, transitions, notes, comments). The user may have the same deck open and work in it between your edits.

| Task | Approach |
|---|---|
| **Read** a deck | `python scripts/read.py deck.key` — per slide: master, title, outline, objects with script names and frames, builds, comments, notes, transition; text that is cut off; the masters |
| **See** it | `python scripts/render.py deck.key --out shots` — one PNG per slide; then Read the images |
| **Edit** or **create** | write an AppleScript body and run it with `python scripts/run.py --doc deck.key script.applescript` |
| **Find / replace** text | `python scripts/replace.py deck.key "old" "new"` — without `"new"` it only lists where `old` is (slides, notes, tables) |
| **Convert** | `python scripts/convert.py talk.pptx talk.key`, `… deck.key out.pdf` (also .pptx .html .m4v, a folder of images) |
| Handouts, outlines, movie sizes, slide ranges; self-playing, soundtrack; password, file size, theme | `references/export.md` |
| Build options and steps, motion paths, transition options | `references/builds.md` |
| Pie charts and their labels, chart text size | `references/charts.md` |
| Fills, crop, a photo filling the slide, adjust, connect, combine; styles; text shadows, borders, lists, spelling; masters | `references/objects.md` |
| Look up a term | `references/dictionary.md` (every class, property, command and the values each takes) |

> Script paths are relative to this skill's directory. Use the system Python (`python`, 2.7 on this Mac). Positions and sizes are points from the top left corner of the slide: **1920 × 1080** for a wide (16:9) deck, as in the examples here, 1024 × 768 for a standard (4:3) one. Colors are `{red, green, blue}` from 0 to 65535. Indexes start at 1.

## Rules for every task

- **Work on the open document.** The scripts use the deck as it is open in Keynote, with the user's unsaved changes, and open the file only if it is not (`run.py --doc` then leaves it open; the others close what they opened). Never close a deck you did not open; never open a second copy.
- **A change goes in the same deck.** "Fix slide 4" means edit that slide in place; do not rebuild the deck or save a copy unless asked.
- **Read before you edit.** Slide and object numbers shift when anything is added, deleted or reordered, by you or by the user: read again before using numbers from an earlier read. Do structural work (add, delete, reorder slides) before filling slides in.
- **Build on the theme.** Give each slide the master that fits it and put text in its placeholders, so the theme's fonts, colors and positions apply; add your own objects for what placeholders cannot hold (text items for captions, labels and columns).
- **Save when the task is about the file**: `save theDoc` at the end. If the user is working in the deck with you and has not asked for a save, leave saving to them and say the change is in the open deck.
- **Verify.** Render every slide you made or changed and look at it (see Visual check). The first render usually has something to fix.

## Running scripts

`run.py` takes only the *body* of a script, addresses it to Keynote with the full dictionary, and with `--doc` gives you `theDoc`:

```bash
python scripts/run.py --doc ~/Documents/review.key <<'EOF'
tell slide 2 of theDoc
    set object text of default title item to "Next steps"
    set presenter notes to "Two hires, then the launch."
end tell
return count slides of theDoc
EOF
```

The result prints in AppleScript's form: return what you need to check. An error prints with its line in your body; what ran before it stays done. The frame for a complete script of your own (without it the new terms are errors):

```applescript
tell application "Keynote"
    using terms from script "Keynote Scripting"
        set scripting author to "Claude"
        …
    end using terms from
end tell
```

**A new deck**: make and save it in one script, then do everything else with `--doc`. After the save the variable `theDoc` of that script no longer finds the deck (`Can't get document "Untitled"`).

```bash
python scripts/run.py <<'EOF'
set theDoc to make new document with properties {document theme:theme "Slate", width:1920, height:1080}
save theDoc in (POSIX file "/full/path/talk.key")
EOF
```

`name of every theme` lists the themes. Each has a wide and a standard variant; the size picks it. Make decks wide unless the user or an existing deck says otherwise. `set properties of theDoc to {width:…, height:…}` resizes a deck later, scaling slides to fit (4:3 to 16:9 leaves bands at the sides).

AppleScript points that cost time here:
- **Get a property into a variable before taking parts of it** (`set p to position of shape 1 of slide 2 of theDoc`, then `item 2 of p`). Otherwise: `Can't make … into type specifier` (or `into type real`).
- **Inside `tell <some text>`, write `set list style of it to "Bullet"`** (also `paragraph style of it`, `character style of it`). Without `of it` it fails: `Can’t set «class cLSt» … Access not allowed`.
- `before`, `after`, `front`, `end`, `st` are AppleScript words: not variable names.

## Reading

```bash
python scripts/read.py deck.key                    # every slide
python scripts/read.py deck.key --slides 3-5       # also 4, or 6- for 6 to the end
python scripts/read.py deck.key --no-notes         # --json: everything gathered, as JSON (layout: read.py --help)
python scripts/read.py deck.key --changes          # only what changed since your last read of it
```

```
# talk.key
Keynote presentation, 11 slides, 1920 x 1080 pt, theme "Slate".
Open in Keynote; the window shows slide 4.
Selected by the user: shape 1, image 1 of slide 4
Text cut off (the box is too small for its text): slide 4 object 3 (shape 1). Make the box bigger or the text shorter.
Masters:
- Title & Bullets: title, body; on every slide: image "logo.png"; guides horizontal at 168, 624; slides 2-5, 8
- Quote: placeholders "Text-1" (text item 1), "Text" (text item 2); slide 6
- …

## Slide 4  [master: Title & Bullets]  (skipped)
Title: Big releases hid our risk
Body:
  - Releases every six weeks
    - [400+]{#C30000} changes in **each** release
Objects:
- object 1 (text item 1): title placeholder, at (112, 27), 1695 x 282 pt; text shrunk to 70% to fit
- object 2 (text item 2): body placeholder, at (112, 307), 1695 x 634 pt
- object 3 (shape 1): shape (rounded rectangle), at (112, 800), 820 x 120 pt; fill #CA651F, shadow
    text: Before: one release every six weeks  <- text cut off: the box is too small for it
- object 4 (image 1): image "8189.jpeg", media placeholder "Media", at (988, 300), 820 x 640 pt; mask frame {0, 70, 820, 640}  <- the master's sample photo: …
Builds:
  1. object 2 (the body): Move In, 1 s, Left to Right, By Bullet from 1 to 2, each on click
  2. object 3 (shape 1): Dissolve, 0.5 s, after previous build, delay 0.5 s
Comments:
  - comment 1 of image 1 (object 4) by Dana: Our own team photo instead?
  - comment 1 of object text of text item 2, on "400" by Lee: Median or max?
Guides: horizontal at 540; vertical at 960
Notes: The core problem: every release bundled hundreds of changes.
Transition: push, 1.2 s, Right to Left
```

- `object 3 (shape 1)` is `iWork item 3 of slide 4 of theDoc`, also `shape 1 of slide 4 of theDoc`: each class counts its own. **Placeholders are `text item`s** in these counts; the title placeholder is also `default title item`, the body `default body item`. Objects in a group are listed under it (`shape 1 of group 1`).
- In text: `**bold**`, `*italic*`, `[text](url)` for a link, `[text]{…}` for a color, size, font or underline that differs from the rest; `¶` a return. After a placeholder: how it differs from its master's (`fill …`, `text … #FFFFFF, shadow`).
- Flags to act on: `(empty placeholder: …)`, `<- the master's sample text`, `<- the master's sample photo` (they print: replace or delete them), `text shrunk to 70% to fit` (a title too long: cut words), and **`<- text cut off`** (also listed under the title): the box shows only part of its text, in the slideshow too. Cut words, split the slide or make the box bigger, and read again.
- Builds are in build order, with their steps. `placeholder "Text-1"`: the slide's copy of its master's tagged placeholder. A `Slideshow:` line says when the deck does not play on clicks (self-playing, soundtrack, recording).
- Not shown: the theme's backgrounds and decoration (look at a render). For more, ask for `properties of shape 1 of slide 4 of theDoc`.
- **`--changes`** prints only what changed since your last read, the user's edits or yours: `+` a new line, `-` one gone, `~` one changed (`[-old-]{+new+}`), `>` moved (a slide), under their slide. Read again after your own edits, so that the next `--changes` shows only the user's.

## Building a deck

1. **Preview the theme's masters** before choosing (a scratch deck, a slide per master):
   ```bash
   python scripts/run.py <<'EOF'
   set theDoc to make new document with properties {document theme:theme "Kyoto", width:1920, height:1080}
   repeat with m in master slides of theDoc
       set n to name of m
       set s to make new slide at end of slides of theDoc with properties {base slide:m}
       if title showing of s then
           set object text of default title item of s to n
       else
           tell s to make new text item with properties {object text:n, position:{60, 30}}
       end if
       if body showing of s then set object text of default body item of s to "Body text" & linefeed & "Second point"
   end repeat
   delete slide 1 of theDoc
   save theDoc in (POSIX file "/full/path/preview.key")
   EOF
   python scripts/render.py /full/path/preview.key --out shots --grid
   python scripts/run.py --doc /full/path/preview.key <<<'close theDoc saving no'
   ```
2. **Create and save** the deck (above), then **make every slide with its master** before filling any.
3. **Fill the placeholders**, then add the objects (charts, tables, pictures, shapes), then presenter notes on every slide, then builds and transitions.
4. **Render, look, fix**, render again.

## Slides

```applescript
tell theDoc
    set s to make new slide at after slide 1 with properties {base slide:master slide "Title & Bullets"}
    set object text of default title item of s to "Where we started"
    set object text of default body item of s to "Releases every six weeks" & linefeed & "400+ changes in each one"
    duplicate slide 2 to after slide 2
    move slide 3 to before slide 2
    set skipped of slide 3 to true
    set presenter notes of slide 1 to "Welcome everyone."
    set slide numbers showing to true                   -- every slide; per slide: slide number showing
    set slide number showing of slide 1 to false
    set indent level of slide 4 to 2                    -- in the navigator, under slide 3
    set collapsed of slide 3 to true                    -- slide 3 now moves with slide 4
end tell
reapply master slide 2 of theDoc                        -- placeholders back to the master's places and sizes
```

- **Always give `base slide`** when you make a slide; a new slide does not reliably take the master of the one before it. `set base slide of slide 4 of theDoc to master slide "Quote" of theDoc` changes it, and **moves and resizes the slide's first table or chart** to fit: place them after the master is final.
- A slide has the placeholders its master has, shown when `title showing` / `body showing` is true. A hidden placeholder refuses text ("The slide doesn't show its body…"): `set body showing of slide 4 of theDoc to true` first. To drop an unused placeholder, set its `… showing` to false: deleting one is refused, and so is `delete every iWork item of …` (delete `every shape`, `every image`, … instead).
- `reapply master` takes a slide, a list of slides, or objects of one slide (`{default title item of slide 2 of theDoc}`): their place, size and look go back to the master's; their text stays.
- **Masters bring sample content** that prints (a stock photo, "Type a quote here.", a "Date" line): `read.py` flags it. Replace a photo keeping its frame and crop: `set file name of image 1 of slide 9 of theDoc to POSIX file "/Library/Desktop Pictures/Lake.jpg"`.
- `indent level` groups slides in the navigator. Moving a `collapsed` slide takes the slides under it along; moving one that is not leaves them. Only a slide with slides under it can be collapsed.
- `slide number` is the slide's index, skipped slides counted, the same number `read.py` prints.
- Presenter notes are plain text, never a text box on the slide.

## Text

```applescript
tell object text of default body item of slide 2 of theDoc
    set paragraph 2 to "More than 400 changes in each one"     -- new words, same level and formatting
    set word 1 of paragraph 1 to "Deploys"
    set indent level of paragraph 2 to 2
    set bold of word 1 of paragraph 1 to true
    set color of words 3 thru 4 of paragraph 2 to {50000, 0, 0}
    set size of it to 44
end tell
```

- Body text is an outline: one paragraph per bullet (`linefeed` between them when you set several), `indent level` for sub-points. Never type bullet characters; the master supplies them. A title does not end with a period.
- Change text with `set` on the smallest range (a paragraph, a word, `characters 5 thru 9`): the rest keeps its formatting, and comments on it stay. `font`, `size`, `color`, `bold`, `italic`, `underline type`, `alignment`, `space after`, `link` and more are under `rich text` in the dictionary; shadows, borders, tabs, list labels in `references/objects.md`.
- Text in a new shape takes the theme's "Label" style (often white: give it a dark color on a light fill); a new text item the "Caption" style. A text item is sized to its text and **grows or shrinks about its middle** when its text or size changes (`vertical alignment` `top` makes it grow downward): give it a `width` to make it wrap, and set its `position` after the text and formatting.
- **Text that does not fit** is shrunk, down to a limit, where `shrinking text to fit` is on (placeholders; settable on shapes and text items); `text scale` says how far. Past the limit, or with it off, it is cut off: `text overflows` is true. `read.py` flags both.
- **Proofread** with the `misspelled words` of any text or presenter notes (`references/objects.md`).

## Shapes, images, tables

```applescript
tell slide 3 of theDoc                  -- a wide "Title - Top" slide: free below its title placeholder (y = 308 here; it depends on the theme: 255 in White)
    set t to make new table with properties {position:{112, 330}, width:1000, height:420, row count:4, column count:3}
    set value of cell range of t to {{"Region", "2012", "2013"}, {"Europe", 120, 150}, {"Asia", 90, 140}, {"Americas", 200, 210}}
    make new image with properties {file:POSIX file "/Library/Desktop Pictures/Lake.jpg", position:{1160, 330}, width:648}
    make new shape with properties {shape type:rounded rectangle, position:{112, 790}, width:1000, height:130, object text:"Asia grew fastest", fill color:{0, 30000, 50000}}
    make new text item with properties {object text:"Source: annual report", position:{1160, 730}, width:648}
    make new line with properties {start point:{1160, 715}, end point:{1808, 715}, stroke width:2}
end tell
tell row 1 of table 1 of slide 3 of theDoc
    set background color to {10000, 20000, 35000}
    set text color to {65535, 65535, 65535}
end tell
set mask frame of image 1 of slide 3 of theDoc to {0, 60, 648, 300}    -- crop: the part to show, {left, top, width, height}
```

- `position` is an object's top left corner. **Give every new object a `position`** and a size (without a position it lands in the middle of the slide). Give an image a `width` or a `height`; the other follows. Make an image, a movie or an audio clip with `file:`.
- `fill color`, `stroke color`, `stroke width`, `shadow`, `opacity`, `rotation`, `shape type`, `corner radius` style shapes; text items and placeholders take the same fill and stroke, and `text inset` (the space around their text). `item style` gives one of the theme's looks; `set properties of shape 2 of slide 4 of theDoc to properties of shape 1 of slide 3 of theDoc` makes one item look like another; its text, size and position come too, so set those back after if they should stay. Later objects are in front: `move shape 1 of slide 3 of theDoc to end of slide 3 of theDoc` brings one to the front (`beginning` sends it back). `duplicate shape 1 of slide 3 of theDoc to slide 4 of theDoc` copies.
- **Pictures** are cropped with `mask frame` (above) or `mask shape`, adjusted with `exposure`, `saturation`, …, or made to fill the slide. **Diagrams**: connection lines join shapes and follow them; `unite shapes {…}` merges several. See `references/objects.md`.
- Group: `make new group at slide 3 of theDoc with data {shape 1 of slide 3 of theDoc, image 1 of slide 3 of theDoc}`; ungroup: `move every iWork item of group 1 of slide 3 of theDoc to slide 3 of theDoc`.
- **Align** by setting `position`s (same x for a column, same y for a row, equal gaps), or to the guides `read.py` lists.
- Tables: fill with one `set value of <range> to {{row}, {row}}`; text beginning with `=` is a formula. `row 1`, `column 2`, `range "B2:C4"`, `cell 2 of row 3` address cells; `bold`, `font size`, `text color`, `background color`, `alignment`, borders and formats are under `range` in the dictionary. A new table has a header row and column in the theme's style.
- A locked object refuses changes (the error says so). Unlock only if the user agrees.

## Charts

Charts are native objects with their own data; never paste a picture of a chart.

```applescript
tell slide 6 of theDoc                  -- a "Title - Top" slide
    set c to make new chart with properties {chart type:column chart, row names:{"2012", "2013"}, column names:{"Europe", "Asia", "Americas"}, ¬
        data:{{120, 90, 200}, {150, 140, 210}}, legend showing:true}
    set title of value axis of c to "USD m"
    set title showing of value axis of c to true
    set fill color of series 1 of c to {0, 30000, 50000}
    set value labels showing of series 1 of c to true
    set position of c to {112, 330}          -- the frame last: titles, axis ranges and a new type move it
    set width of c to 1696
    set height of c to 640
end tell
```

- `data` is a list of rows; each row is a series (named by `row names`) and each column a category (`column names`), unless `group by` is `chart column`. Setting `data`, `row names` or `column names` resizes the grid; changing `chart type` keeps the data.
- **A pie chart groups by column**: give it one row, with a column per wedge: `{chart type:pie chart, row names:{"2013"}, column names:{"Europe", "Asia", "Americas"}, data:{{150, 140, 210}}}`. A pie keeps its proportions: set its `width` or `height`. **Changing a chart to a pie keeps its `group by`**: by row, it is one wedge of 100%; `set group by of c to chart column`, then color the wedges again. Wedge labels (names, suffix, distance): `references/charts.md`.
- Types: `column chart`, `bar chart`, `line chart`, `pie chart`, … (`chart kind`). `chart axis` and `series` in the dictionary have the rest.
- Let the slide's title say what the chart shows (`title` and `title showing` give the chart its own), label an axis when the unit is not obvious, drop the legend for one series, and use the deck's accent colors for the series. Value labels are white inside the bars: give a series with labels a color dark enough for them. The chart's `font size` scales all its text.

## Builds and transitions

```applescript
tell slide 4 of theDoc
    make new build with properties {target:default body item, effect:"Move In", delivery:"By Bullet", direction:"Left to Right"}
    make new build with properties {target:shape 1, effect:"Dissolve", build duration:0.8}
    set trigger of build 2 to after previous build          -- on click, with previous build, after previous build
    set trigger of build step 3 of build 1 to after previous build    -- the third bullet follows the second by itself
    make new build with properties {target:image 1, kind:action, motion path:line 1}   -- the image moves along line 1
    delete line 1                                           -- the path stays; the line would show
    move build 2 of it to before build 1 of it
    set transition properties to {transition effect:push, transition duration:1.2}
    set transition direction to "Right to Left"
end tell
```

- `effect`, `delivery` and the effect's options (`direction`, `bounce`, …) take the Animate inspector's names; a wrong name's error lists the right ones. An object has one build in, one build out, any number of actions.
- A build delivered in parts has a `build step` per bullet (series, row, …), each with its own `trigger` and `build delay`.
- Transition effects are constants (`dissolve`, `push`, `magic move`, …), not strings; their options are slide properties (`transition direction`, `text matching`, …).
- Use them sparingly: one or two kinds in a deck, builds where revealing step by step helps the talk. Effects, options, the Build Order: `references/builds.md`.

## Backgrounds, links, comments, media

```applescript
tell slide 5 of theDoc
    set fill color to {4000, 8000, 20000}         -- its own background; missing value: the master's again
    set link of shape 1 to "http://example.com/"
    set link of word 1 of object text of text item 2 to "?slide=next"    -- also ?slide=previous, ?slide=7
    make new comment with properties {text:"Check this number"}
    make new comment at image 1 with properties {text:"Is this the right photo?"}
    make new movie with properties {file:POSIX file "/full/path/clip.mov", position:{100, 100}, width:800}
end tell
make new comment at word 1 of object text of default title item of slide 2 of theDoc with properties {text:"Shorter title?"}
set gradient stops of slide 6 of theDoc to {{color:{0, 0, 20000}, location:0}, {color:{0, 30000, 50000}, location:100}}
```

- **Fills**: backgrounds, shapes and text items also take gradients and pictures (`references/objects.md`). A new shape's is often the theme's texture (`fill color` reads `missing value`).
- A comment is a note for reviewers, not in the slideshow, PDFs or images; a PowerPoint export keeps them all: tell the user, or delete them first if they want. An object has at most one comment (movies none); a comment on text belongs to the text. A table's are on its cells, one each (`comment of cell "B2" of table 1 of slide 4 of theDoc`): answer one with a line `"Claude: …"` added to it.
- **Answering a comment** (no replies, no "resolved" state): add your own on the slide, starting "Re: " and quoting it, and place it beside theirs: `set r to make new comment at slide 5 of theDoc with properties {text:"Re: \"Is this the right photo?\" Replaced: …"}`, then `set position of r to {1360, 330}`. Never edit the user's: a changed comment keeps its author, so your words would read as theirs. `delete comment 1 of image 1 of slide 5 of theDoc` only when asked.
- **Your comments are by "Claude"** (`run.py` sets the app's `scripting author`); the user's own stay theirs. Never set `author name`. For comments under the user's name (when asked), begin with `set scripting author to missing value`.
- A new movie or audio clip gets a "Start Movie" ("Start Audio") build: it plays on a click.

## Masters, placeholders and guides

A master's objects show on all its slides, behind theirs: change masters only for what every slide of a kind should have (a logo, a footer), or for a template. Objects on masters, **tagged placeholders** (each slide of the master gets its own copy to fill, `placeholder "Card"` in `read.py`) and **guides** (lines to align to, which `read.py` lists): `references/objects.md`.

## Working in the deck the user has open

`selection of theDoc` is what the user selected: a list of slides or of objects (`{shape 1 of slide 5 of document "talk.key", …}`), text (`characters 88 thru 114 of object text of text item 2 of slide 4 of …`; in the notes, `… of presenter notes of slide 4`), an insertion point (`after character 5 of presenter notes of slide 2`, usable with `make … at`), the comment the user is typing in, or cells; `read.py` prints it. `current slide of theDoc` is the slide the window shows.

- Act on `selection of theDoc` itself: `set size of selection of theDoc to 40`, `set contents of selection of theDoc to "…"` (the new text is then selected), `set opacity of selection of theDoc to 50`. A variable holding it keeps the old character positions.
- Your changes leave the slide shown and the selection alone; deleting the slide shown (`delete current slide of theDoc` works too) shows the next. Do not save unless asked.
- Changing a table doesn't end the user's typing in one of its cells.
- Slide numbers the user gives are those of the deck before your changes: edit those slides before you add or delete slides.
- `start theDoc from slide 2 of theDoc` plays the slideshow full screen: only when asked (`references/export.md`).

## Design

- **Pick the theme for the topic and stay in it**: its fonts, its colors (read them with `properties of object text of default title item of slide 1 of theDoc`), its placeholder positions. Take one accent color that works on its background and use it for every highlight, chart series and card; a second only for contrast.
- **Vary the masters**: title, section (Title - Center), bullets, photo masters, quote, and Title - Top or Blank for slides you compose. Do not put every slide on Title & Bullets.
- **Give most slides something to look at**: a chart, a table, a photo, or a diagram of shapes (a process of circles joined by connection lines, two columns of cards for a comparison, a big number of 150 pt or more (standard: 80) with a small label). Avoid decks of text-only slides.
- **One message per slide**, a title that says it. Body text 36 pt or more on a wide deck, 24 on a standard one (themes use 46–56 and 36–46 pt), captions 28 (18) or more; when text does not fit, cut words or split the slide before shrinking type.
- **Space**: at least 60 pt (standard: 40) from the slide's edges, the same gap (40 pt; standard: 20–30) between objects, edges aligned, titles at the same place on every slide of a kind. Left-align body text; center only titles and single statements.
- **Avoid**: leftover sample photos and text, empty placeholders, cut-off text, light text on light fills, the master's dark text over a photo (make it white, with a shadow), lines under titles, decorative bars along an edge, a different look on one slide only, and overloaded slides.

## Visual check (required)

```bash
python scripts/render.py deck.key --out shots --pages 2-5      # prints shots/deck-02.png …; also --pages 2,6-8
python scripts/render.py deck.key --out shots --grid           # one overview image of all slides
```

Image N is slide N (skipped slides included); `--dpi 50` makes smaller images. Look at each slide you touched: text overflowing or cut off at a box or the slide's edge; objects overlapping or nearly touching; uneven gaps and margins; pictures stretched; low contrast; leftover sample text or photos; a title broken with one word on its last line; titles that jump between slides. Then run `read.py` on those slides for what a render does not show: `Text cut off`, empty placeholders, notes, builds, comments. Fix, render again, and stop when they are clean.

## Converting

`python scripts/convert.py talk.pptx talk.key` imports with Keynote (also .ppt); `convert.py deck.key out.pptx` (or `.pdf`, `.html`, `.m4v`, `.key09`, or a folder name ending in `/` for one image per slide) exports. An open deck is exported as it is now and stays open. `convert.py` and `read.py` print what Keynote warned of on opening a PowerPoint file (`warnings of theDoc`: fonts replaced, …).

- PowerPoint both ways keeps masters (as layouts), placeholders, notes, builds, skipped slides, tables, charts and comments; some things change on the way back (`references/export.md`): render the result and look.
- PDF and images leave out skipped slides unless you add `--skipped`; images are named after the folder (`imgs/imgs.001.png`). `--notes` makes a PDF of each slide with its presenter notes below it (speaker notes). A movie (`.m4v`, 1280 × 720 for a wide deck, slow: a minute or more) plays the builds and transitions by itself. `.key09` writes the Keynote '09 format as `name.key`.
- Handouts, a grid, an outline, some slides only, image quality, another movie size or a ProRes `.mov`: `export` with options (`references/export.md`).

**File menu**, only when asked: `change password theDoc to "secret" hint "the usual"` (then `save theDoc`), `remove password`, `reduce file size`, `save theme`: `references/export.md`.

## If something fails

| Symptom | Cause and fix |
|---|---|
| Syntax error at a term from the dictionary (`A class name can’t go after this identifier`), or `The variable build is not defined` | The script is not inside `using terms from script "Keynote Scripting"`: use `run.py`, or add the frame |
| `Expected expression but found “to”` (or another syntax error at a short word) | A reserved word as a variable name (`before`, `front`, …): rename it |
| `Can’t set «class cLSt» to …. Access not allowed` (-10003), also with `color` | Inside a `tell` block: `set its list style to …`, `set its color to …` (they are class names too) |
| `Can’t make … of … into type specifier` (or `into type real`) | Get the property into a variable first (see Running scripts) |
| `Can’t get slide 9 … Invalid index` (also when setting the selection), or the wrong slide changed | The deck changed since you read it: read again |
| `Can’t make "Fade" into type constant` | Transition effects are constants: `dissolve`, not `"Dissolve"` |
| `The file “…” doesn’t exist.` | Give the full path: `file:POSIX file "/full/path/photo.png"` |
| `AppleEvent timed out (-1712)`, or a script never returns | A command that takes minutes (exporting a movie) needs `with timeout of 1800 seconds` … `end timeout` around it. Otherwise Keynote shows a dialog (a file it cannot open, …) or hangs: tell the user what you were doing and ask them to dismiss it, or to quit and reopen Keynote |
| `Connection is invalid (-609)` | Keynote quit. Run the script again (Keynote reopens the decks as autosaved), then read the deck |
| "The script library … is not installed" | The iWorkScripting plugin is not installed on this Mac; tell the user |

## Dependencies

Keynote 6 (iWork '13) with the iWorkScripting plugin and its `Keynote Scripting` script library · the system Python 2.7 with PyObjC (for `read.py`, `replace.py` and `render.py`).
