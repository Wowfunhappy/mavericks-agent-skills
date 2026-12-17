# Builds, motion paths and transitions: the details

For the basics see SKILL.md (Builds and transitions). Here `s` is a slide, as in `set s to slide 4 of theDoc`; `read.py` lists a slide's builds in their build order with their options and steps. Every term is in `dictionary.md` (`build`, `build step`, `slide`, `transition settings`).

## Making builds

```applescript
tell s
    make new build with properties {target:default body item, effect:"Move In", delivery:"By Bullet", direction:"Left to Right", bounce:false}
    make new build with properties {target:image 1, kind:build out, effect:"Dissolve", build duration:0.5}
    make new build with properties {target:shape 1, kind:action, effect:"Rotate", rotation angle:180, acceleration:"Ease Both"}
end tell
```

- `kind` is `build in` (the default), `build out` or `action`. An item has at most one build in and one build out, and any number of actions. A new build goes at the end of the build order, except that a build in goes before the item's other builds: make an item's actions before its build out, or `move` them there.
- Effects for text and shapes. **In**: Appear, Dissolve, Move In, Fly In, Pop, Scale, Wipe, Typewriter, Drift and Scale, Fade and Scale, … **Out**: Disappear, Dissolve, Move Out, Fly Out, Pop, Scale, Wipe, Vanish, … **Actions**: Move, Rotate, Scale, Opacity, Jiggle, Bounce, Pulse, Blink, Flip, Pop. A wrong name's error lists every effect the item has for that kind.
- `delivery`: text with bullets "By Bullet", "By Bullet Group", "By Highlighted Bullet"; text without bullets "By Paragraph", …; charts "By Series", "By Set", "By Element in Series", "Background First", …; tables "By Row", "By Column", "By Cell", "By Row Content", …. "All at Once" for anything.

## Options

They are the Animate inspector's, with the names its menus show. An option the effect does not have reads `missing value`, and setting it fails (`The effect “Dissolve” has no bounce.`).

| Option | Values | Effects |
|---|---|---|
| `direction` | "Left to Right", "Right to Left", "Top to Bottom", "Bottom to Top", …; "Clockwise", "Counterclockwise" | Move In/Out, Wipe, Fly In, Rotate, … |
| `text delivery` | "By Object", "By Word", "By Character" | most effects on text |
| `text delivery order` | "Forward", "Backward", "From Center", "From Edges", "Random" | with text by word or character |
| `bounce` | true / false | Move In, Move Out, … |
| `acceleration` | "None", "Ease In", "Ease Out", "Ease Both" | Move, Rotate, Scale, Opacity actions |
| `rotation angle` | degrees (720 is two turns) | Rotate |
| `build scale` | percent of the item's size | Scale, Pop, Pulse |
| `opacity` | percent | Opacity action |
| `repetitions` | count | Flip, Bounce, Blink, Pulse |
| `intensity` | "Small", "Medium", "Large" | Jiggle |
| `decay` | true / false | Bounce, Blink |

`build duration` and `build delay` are in seconds.

## Steps and the Build Order

A build delivered in parts (by bullet, by series, by row, …) has a `build step` for each part, each with its own `trigger` and `build delay`; those of step 1 are the build's own. `delivery start` and `delivery end` choose which parts build (the inspector's "Build from … to"); the parts before the start are on the slide from the beginning.

```applescript
tell s
    move build 3 to before build 1                                  -- a whole build, with its steps
    set delivery start of build 2 to 2                              -- bullet 1 is there from the start
    set trigger of build step 2 of build 2 to after previous build   -- also: on click, with previous build
    set build delay of build step 2 of build 2 to 0.5
    set order of build step 1 of build 3 to 3                       -- build 3 plays between the two bullets that build
end tell
```

- Moving a whole build keeps the steps of every build as they were set: interleaved steps, triggers and delays stay.
- `order` is a step's place in the slide's Build Order (as the Build Order list numbers every step); `index` is its place in its build. A step cannot start "with previous build" right after a step of the same item.
- `read.py` shows `each on click` when every step starts the same way, `steps: …` otherwise, and `(Build Order 1, 3, 4)` when steps of different builds are interleaved.

## Motion paths

A Move action takes an item along a path: its centre goes through the path's points.

```applescript
tell s
    set mv to make new build with properties {target:image 1, kind:action, motion path:line 1}   -- the line's path; the image moves to its start
    delete line 1                                                                               -- the line itself would show in the slideshow
    set motion path of mv to {{0, 0}, {400, 0}, {400, 300}}                                     -- or straight lines through these points
end tell
```

- Given to `make`, a shape or line (of the same slide) gives its path, curves included, and moves the item to the path's start, as Format ▸ Shapes and Lines ▸ Make Motion Path from Shape does. The effect is "Move".
- A list of points keeps its shape and is moved to start where the item is when the Move begins (its centre, or where an earlier Move left it): give offsets from `{0, 0}`. A shape or line set later also starts there.
- A later Move starts where the earlier one ended, and follows when that one changes. `end position` is where the item's top left corner ends up; `acceleration` shapes the speed.

## Transitions

```applescript
set transition properties of s to {transition effect:magic move, transition duration:1.5}
set text matching of s to "By Word"                    -- Magic Move moves matching words, not just whole objects
set transition properties of slide 5 of theDoc to {transition effect:push, transition duration:1, automatic transition:true, transition delay:3}
set transition direction of slide 5 of theDoc to "Top to Bottom"
```

- `transition effect` is a constant (`dissolve`, `push`, `magic move`, `fade through color`, `twist`, … under `transition effects` in the dictionary). `automatic transition:true` moves on by itself after `transition delay` seconds.
- Options are properties of the slide, `missing value` when its effect has none: `transition direction` ("Left to Right", "Top to Bottom", …), `transition bounce`, `transition color` (Fade Through Color), `twistiness` (Twist, 1 to 10), and for Magic Move `text matching` ("By Object", "By Word", "By Character"), `fade unmatched objects`, `transition acceleration` ("None", "Ease In", "Ease Out", "Ease In & Ease Out").
- **Magic Move** animates the objects two slides share: duplicate the slide, then move, resize or recolor objects on the copy, and give the first slide the transition.
- Read the record through a variable: `set tp to transition properties of s` then `transition duration of tp`.
