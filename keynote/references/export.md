# Exporting and playing: the details

`convert.py` covers the plain cases (SKILL.md, Converting). For anything more, export in a script with `run.py --doc deck.key`:

```applescript
export theDoc to POSIX file "/full/path/handout.pdf" as PDF with properties {export style:Handouts, slides per page:3, presenter notes:true}
```

- Formats: `PDF`, `slide images`, `QuickTime movie`, `HTML`, `Microsoft PowerPoint`, `Keynote 09`. An open deck is exported as it is now, unsaved changes included.
- Give the options as values. With no options, leave out `with properties`: `{}` is refused (`Can’t make {} into type export options`).
- Render a PDF to look at it: `python scripts/render.py /full/path/handout.pdf --out shots`.

## PDF

| What | Properties |
|---|---|
| One page per slide (the default) | none; `PDF image quality:Good` (or `Better`) for a smaller file (without it, `Best`), `draft quality:true` for a small file |
| Each slide with its presenter notes below it (speaker notes) | `export style:SlideWithNotes` |
| Handouts: 1 to 4 slides a page, with lines or the notes beside them | `export style:Handouts, slides per page:3`, and `presenter notes:true` for the notes |
| A grid of slides | `export style:grid, slides per page:6` (2, 4, 6, 9 or 16) |
| An outline: titles and bullets only | `export style:Outline` |
| Some slides only | `slide range:{2, 5}` (slides 2 to 5) |
| A page for each step of the builds | `all stages:true` |
| Skipped slides too | `skipped slides:true` |
| Numbers, the date, borders, no backgrounds | `slide numbers:true`, `date:true`, `borders:true`, `backgrounds:false` |
| A password to open it | `password:"…", password hint:"…"` |

- Slides come out at the slides' size, slides with notes on pages of about 1000 × 750 pt. Handouts, grids, outlines, and slides with numbers, the date, borders or without backgrounds are printed pages (paper size, as File ▸ Print makes them).
- Skipped slides are left out unless `skipped slides:true`; with them, page N is slide N.

## Slide images

```applescript
export theDoc to POSIX file "/full/path/shots" as slide images with properties {image format:PNG, slide range:{2, 4}}
```

- The folder is made; the files are named after it, numbered from 1 within the range (`shots/shots.001.png`). `image format`: `JPEG` (the default; `compression factor` 0.0 to 1.0), `PNG`, `TIFF`. Also `all stages`, `skipped slides`.

## Movies

```applescript
with timeout of 1800 seconds                  -- an export longer than 2 minutes fails without it
    export theDoc to POSIX file "/full/path/talk.m4v" as QuickTime movie with properties {movie format:extra large}
    export theDoc to POSIX file "/full/path/talk.mov" as QuickTime movie with properties {width:1920, compression type:ProRes}
end timeout
```

| `movie format` | A wide deck | A standard (4:3) deck |
|---|---|---|
| `small` | 640 × 360 | 480 × 360 |
| `medium` | 960 × 540 | 720 × 540 |
| `large` (convert.py's choice) | 1280 × 720 | 960 × 720 |
| `extra large` | 1920 × 1080 | 1440 × 1080 |
| `native size` | the slides' size | the slides' size |

- Or a size of its own: `width` and/or `height` in pixels, up to 3840 × 2160, keeping the slides' proportions; not together with `movie format`. `compression type`: `H264` (the default) or `ProRes` (name the file `.mov`).
- The movie plays the slideshow by itself: each slide stays `transition delay` seconds (5 by default) and builds that start on a click wait `build delay` seconds (2); give them in the options or set the document's own (below). `playback:recording` exports a recorded slideshow as it was recorded (the default when there is a recording).
- Exporting takes longer than the movie plays: minutes. Without `with timeout` the script fails after 2 minutes (`AppleEvent timed out`) while Keynote goes on exporting. `run.py` waits up to 10 minutes; give it `--timeout 1800` for a long deck.

## PowerPoint, HTML, Keynote '09

- A deck that goes to PowerPoint and comes back keeps masters (as layouts), placeholders, notes, builds, skipped slides, tables, charts and comments, but a comment on an object is then on its slide, a shape with text becomes a group of a shape and a text item, a framed photo two images, "with previous build" becomes "after previous build", and transition times change.
- `Microsoft PowerPoint` takes `password` and `password hint`. `slide range` is only for PDF and images: other formats have every slide.
- `HTML` makes a folder with the slideshow playable in a browser; `Keynote 09` the older format (named `.key`).

## Password, file size, theme (File menu)

Only when the user asks:

```applescript
change password theDoc to "secret" hint "the usual"     -- with old password "…" to change one
save theDoc                                             -- the password takes effect when the deck is saved
remove password theDoc old password "secret"            -- also at the next save
reduce file size theDoc                                 -- returns about how many bytes it saves
save theme theDoc in (POSIX file "/full/path/Talk.kth") -- the theme as a file
```

- `password protected of theDoc` and `password hint of theDoc` say what the deck will ask for once saved; `read.py` prints `Password protected (hint: "…").` The password is not kept in the keychain: the user needs it to open the deck.
- `reduce file size` lowers the resolution of the pictures to the size they are shown at and leaves out the trimmed parts of movies and sounds; one Undo step.
- `save theme theDoc name "Talk"`, without `in`, adds the theme to the Theme Chooser, with the user's themes.

## How the slideshow plays

```applescript
tell theDoc
    set presentation type to self playing     -- normal (on clicks), links only (only links move it on), self playing
    set transition delay to 4                 -- self playing: seconds on each slide
    set build delay to 1                      -- self playing: seconds before each build that would wait for a click
    set auto loop to true                     -- also auto play (plays when opened), auto restart with maximum idle duration (minutes)
    set soundtrack files to {POSIX file "/full/path/music.m4a"}   -- one after the other through the show; {} removes it
    set soundtrack playback to loop           -- play once, off
    set soundtrack volume to 70               -- percent
end tell
```

- **Playing**: `start theDoc from slide 2 of theDoc` plays full screen; `stop theDoc` ends it; `playing` (of the application) says whether one plays; `show next`, `show previous` step through it. Start one only when asked: it takes the user's screen.
- **A recording** (Play ▸ Record Slideshow, a narration with timings) is made only by someone presenting. `recorded of theDoc` says whether there is one; `set recorded of theDoc to false` throws it away: ask first.
- **Exit password**: `change exit password to "…"`, then `set exit password required to true`, makes every slideshow on this Mac ask for it before it ends. It is a Keynote setting, not the deck's; it cannot be read back or removed by script. Only when the user asks.
- **Movies for iPad and iPhone**: `optimize movies theDoc` (or `optimize movies {movie 1 of slide 3 of theDoc}`) converts the movies iOS cannot play (ProRes, …) and leaves the others; a converted movie's `file name` becomes `….m4v`. It waits for Keynote's progress sheet, up to ten minutes; the deck must be open in a window.
