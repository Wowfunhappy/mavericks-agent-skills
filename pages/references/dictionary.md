# Pages Terminology

Generated from the scripting definition. `r` = read-only. Types after the colon; `|` separates alternatives.

## Commands

- `open` file | file list -> document | document list — Open a document.
- `close` specifier [saving save options] [saving in file] — Close a document.
- `save` specifier [in file] [as saveable file format] — Save a document.
- `print` file list | specifier [with properties print settings] [print dialog boolean] — Print a document.
- `quit` [saving save options] — Quit the application.
- `count` specifier [each type] -> integer — Return the number of elements of a particular class within an object.
- `delete` specifier — Delete an object.
- `duplicate` specifier [to location specifier] [with properties record] — Copy an object.
- `exists` any -> boolean — Verify that an object exists.
- `make` new type [at location specifier] [with data any] [with properties record] -> specifier — Create a new object.
- `move` specifier to location specifier — Move an object to a new location.
- `export` document to file as export format [with properties export options] — Export a document to another file
- `set` specifier to any — Sets the value of the specified object(s).
- `clear` range — Clear the contents of a specified range of cells. Only content is removed; formatting and style are preserved.
- `merge` range — Merge a specified range of cells.
- `sort` table by column [direction NMSD] [in rows range] — Sort the rows of the table.
- `unmerge` range — Unmerge all merged cells in a specified range.
- `unite shapes` specifier list -> iWork item | missing value — Combine shapes into one shape with the outline around all of them, as Format > Shapes and Lines > Unite Shapes does. The rearmost of them takes the new outline, keeping its style and text; the others are deleted. If nothing is left, no shape is.
- `intersect shapes` specifier list -> iWork item | missing value — Combine shapes into one shape with the part that all of them cover, as Format > Shapes and Lines > Intersect Shapes does. The rearmost of them takes the new outline, keeping its style and text; the others are deleted. If nothing is left, no shape is.
- `subtract shapes` specifier list -> iWork item | missing value — Combine shapes into one shape: the rearmost, with the shapes in front of it cut out of it, as Format > Shapes and Lines > Subtract Shapes does. The rearmost of them takes the new outline, keeping its style and text; the others are deleted. If nothing is left, no shape is.
- `exclude shapes` specifier list -> iWork item | missing value — Combine shapes into one shape with the parts that an odd number of them cover, leaving out where they overlap, as Format > Shapes and Lines > Exclude Shapes does. The rearmost of them takes the new outline, keeping its style and text; the others are deleted. If nothing is left, no shape is.
- `create item style` iWork item -> integer — Make a style from the look of an item and add it after the other styles of its kind (shape, line, image or movie) at the top of the Style tab, as Format > Advanced > Create Style does. The item takes the new style.
- `redefine item style` iWork item [updating other items boolean] -> integer — Give the style an item has (its item style) the look of the item, as Redefine Style from Selection in the shortcut menu of the style does.
- `delete item style` iWork item — Delete the style an item has (its item style) from the styles at the top of the Style tab, as Delete Style in the shortcut menu of the style does. The items with that style keep their look, and have the first style from then on. To delete a style that no item has, set the item style of an item to it first.
- `define default text box` iWork item — Make new text boxes look like a text item or shape from then on, as Format > Advanced > Set as Default Text Box Appearance does. The text boxes already there keep their look.
- `paste style` range from range — Give cells the look of other cells, as Format > Copy Style and Paste Style do, without using the clipboard: their format, fill, borders, font and alignment. What is in the cells stays.
- `fill down` range — Copy the first row of a range into the rows below it, as Table > Autofill Cells > Autofill Down does: values and formats are copied, and formulas with their references to other cells moved along. (Like the fill handle, it continues a series where it sees one: “a” is followed by “b”.)
- `fill up` range — Copy the last row of a range into the rows above it, as Autofill Up does.
- `fill right` range — Copy the first column of a range into the columns to its right, as Autofill Right does.
- `fill left` range — Copy the last column of a range into the columns to its left, as Autofill Left does.
- `fit height` range | table — Make rows as high as what is in their cells needs, as Table > Resize Row to Fit Content and the Fit button of Row Height in the Table inspector do. A table that isn't showing is fitted where it is, and the selection stays as it was.
- `fit width` range | table — Make columns as wide as what is in their cells needs, as Table > Resize Column to Fit Content and the Fit button of Column Width do. An empty column stays as it is.
- `change password` document to text [old password text] [hint text] — Give the document a password that it asks for when it is opened, as File ▸ Set Password does, or change the one it has (File ▸ Change Password). It takes effect when the document is next saved. The password isn't put in the keychain.
- `remove password` document old password text — Stop the document asking for a password, as Remove Password in File ▸ Change Password does. It takes effect when the document is next saved.
- `reduce file size` document -> integer — Make the document's file smaller, as File ▸ Reduce File Size does: lower the resolution of its images to the size they are shown at, and leave out the parts of its movies and sounds that are trimmed away. One undo step.
- `save as template` document [in file] [name text] -> file — Save the document as a template, as File ▸ Save as Template does: in the Template Chooser (Add to Template Chooser), or in a file (Save…).
- `accept` specifier — Accept tracked changes: keep the text that was added, and remove for good the text that was deleted.
- `reject` specifier — Reject tracked changes: remove the text that was added, and put back the text that was deleted.

## Classes

### application
The application's top-level scripting object. The Pages application. Who new comments are by.
- elements: document, window, template
- responds to: open, print, quit
- `name` (r): text — The name of the application.
- `frontmost` (r): boolean — Is this the active application?
- `version` (r): text — The version number of the application.
- `author name`: text — The name that new comments, and in Pages tracked changes, are made under: the Author of the General preferences. Changing it changes the author of the comments and changes that open documents have under the old name, as the preferences do; to make a comment by someone else, give its author.
- `scripting author`: text | missing value — The name that comments, cell comments and tracked changes made by scripts are by while it is set, or missing value (the default) for the author name. What scripts add is then by a second author, with a color of its own in each document; the author name, the comments and changes under it, and what is done by hand meanwhile, stay as they are. A comment that is changed keeps its author, as it does in the window. It is not saved: it is missing value again once the app has quit.

### document
A document. A Pages document. The named styles of the document. Whose comments are in which color. The custom formats of the document. The pages of the document, and its tables of contents.
- elements: audio clip, chart, group, image, iWork item, line, movie, page, section, shape, table, text item, paragraph style, character style, list style, custom format, table of contents
- responds to: change password, close, export, print, reduce file size, remove password, save, save as template
- `name` (r): text — Its name.
- `modified` (r): boolean — Has it been modified since the last save?
- `file` (r): file — Its location on disk, if it has one.
- `document template` (r): template — The template assigned to the document.
- `body text`: rich text — The document body text.
- `document body`: boolean — Does the document have body text? A document without it is made of separate pages, which are made and deleted like other objects: make new page at end of pages of document 1. Turning it off deletes the body text; the items in it stay on their pages.
- `current page` (r): page — Current page of the document.
- `author color`: author color kind | missing value — The color of the comments and changes made under the author name (or the scripting author, while it is set) in the document, as View > Comments and Changes > Author Color sets it, or missing value if the document has none by that name yet. Each document gives its authors their own colors.
- `password protected` (r): boolean — Does the document ask for a password when it is opened? (After change password or remove password, what it will do once it is saved.)
- `warnings` (r): text list — What the app changed when it opened the document, as View ▸ Show Warnings lists it: fonts it replaced, and what a Word, Excel, PowerPoint or older iWork file has that it can’t keep. Each warning is one text, followed by where it is, in parentheses, when the app says. An empty list if there are none.
- `password hint` (r): text | missing value — The hint to the document's password, or missing value.
- `selection`: any — What is selected in the document's window: a reference to the selected text; the place of the insertion point (as in "make … at") if no text is selected; the range of selected table cells, or the cell being edited; the comment, or the comment of a cell, whose words are being typed; a list of the selected items; or an empty list. Set it to any of those but a comment to select it.
- `change tracking`: boolean — Are changes to the text of the document tracked?
- `markup view`: markup view kind — How the window shows tracked changes, as chosen in the menu of the bar that shows while changes are tracked: markup, markup without deletions or final. Printing and export as PDF show them the same way, so a PDF of a document with changes has their marks unless this is final. It is saved with the document, and changing it is a step for Undo. A script reads deleted text in any view, until the change is accepted.
- `footnote type`: footnote kind — Whether the notes of the document are footnotes or endnotes, at the end of the document or of each section. Changing it changes all of them.
- `footnote format`: footnote format kind — How the marks of the notes are numbered.
- `footnote numbering`: footnote numbering kind — Where the numbering of the notes starts again.
- `footnote spacing`: real — The space between notes, in whole points from 0 to 999.
- `page width`: real — The width of the pages, in points.
- `page height`: real — The height of the pages, in points.
- `top margin`: real — The top margin of the pages, in points.
- `bottom margin`: real — The bottom margin of the pages, in points.
- `left margin`: real — The left margin of the pages, in points.
- `right margin`: real — The right margin of the pages, in points.
- `header margin`: real — The distance of the header from the top of the page, in points.
- `footer margin`: real — The distance of the footer from the bottom of the page, in points.
- `header showing`: boolean — Do the pages have a header? Turning it off removes the text of the headers.
- `footer showing`: boolean — Do the pages have a footer? Turning it off removes the text of the footers.
- `hyphenation`: boolean — Are words hyphenated at the ends of lines? Off, no paragraph is hyphenated; on, those that are not set to remove hyphenation are.
- `use ligatures`: boolean — Are ligatures used? Off, the document has none, whatever the ligatures of its text are.

### window
A window.
- responds to: close, print, save
- `name` (r): text — The title of the window.
- `id` (r): integer — The unique identifier of the window.
- `index`: integer — The index of the window, ordered front to back.
- `bounds`: rectangle — The bounding rectangle of the window.
- `closeable` (r): boolean — Does the window have a close button?
- `miniaturizable` (r): boolean — Does the window have a minimize button?
- `miniaturized`: boolean — Is the window minimized right now?
- `resizable` (r): boolean — Can the window be resized?
- `visible`: boolean — Is the window visible right now?
- `zoomable` (r): boolean — Does the window have a zoom button?
- `zoomed`: boolean — Is the window zoomed right now?
- `document` (r): document — The document whose contents are displayed in the window.

### template
A styled document layout.
- `id` (r): text — The identifier used by the application.
- `name` (r): text — The localized name displayed to the user.

### section
A section within a document. The headers, footers, page numbers and section masters of the section. Make a new section at a place in the body text; it begins there. Deleting a section deletes its text.
- elements: audio clip, chart, group, image, iWork item, line, movie, page, shape, table, text item, section master
- `body text`: rich text — The section body text.
- `left header`: rich text — The left part of the header.
- `center header`: rich text — The middle part of the header.
- `right header`: rich text — The right part of the header.
- `left footer`: rich text — The left part of the footer.
- `center footer`: rich text — The middle part of the footer.
- `right footer`: rich text — The right part of the footer.
- `different first page`: boolean — Are the header and footer left off the first page of the section?
- `reuse headers and footers`: boolean — Does the section have the headers and footers of the section before it? Its headers and footers are then those of that section, and changing them changes both.
- `page number start`: integer | missing value — The number of the first page of the section, or missing value if the numbers go on from the section before.
- `page number format`: page number format kind | missing value — How the page numbers in the headers and footers of the section are written, or missing value if they have none.

### page (inherits iWork container)
A page of the document. The section master of the page.
- `body text`: rich text — The page body text.
- `section master` (r): section master — The master whose items the page shows.

### rich text
This provides the base rich text class for all iWork applications. Formatting of the text. Character formatting is read at the start of the text and applies to all of it when set; paragraph formatting belongs to the paragraphs the text is in. The footnotes, fields and tracked changes in the text.
- elements: character, paragraph, word, attribute run, misspelled word, comment, footnote, page number, page count, date field, placeholder text, change
- `color`: color — The color of the font. Expressed as an RGB value consisting of a list of three color values from 0 to 65535. ex: Blue = {0, 0, 65535}.
- `font`: text — The name of the font. Can be the PostScript name, such as: “TimesNewRomanPS-ItalicMT”, or display name: “Times New Roman Italic”. TIP: Use the Font Book application get the information about a typeface.
- `size`: integer — The size of the font.
- `properties` (r): record — All of the text's properties.
- `character offset` (r): integer — The position of the text's first character in the whole text it is part of, counting from 1.
- `length` (r): integer — The number of characters in the text.
- `contents`: text — The text itself. Setting it replaces the text, as setting the text does: set contents of word 3 of paragraph 2 of … to "…". In Pages the text that takes the place of placeholder text is no longer a placeholder, as when it is typed.
- `bold`: boolean — Is the text bold?
- `italic`: boolean — Is the text italic?
- `underline type`: underline kind — How the text is underlined.
- `underline color`: color | missing value — The color of the underline, or missing value for the color of the text.
- `strikethrough type`: strikethrough kind — How the text is struck through.
- `strikethrough color`: color | missing value — The color of the strikethrough, or missing value for the color of the text.
- `outline`: boolean — Is the text drawn in outline?
- `superscript`: boolean — Is the text superscript?
- `subscript`: boolean — Is the text subscript?
- `baseline shift`: real — How far the text is raised above the baseline, in points. Negative to lower it.
- `capitalization type`: capitalization kind — How the text is capitalized.
- `tracking`: real — The character spacing, as a percentage of the font size added between characters. 0 is normal.
- `ligatures`: ligature kind — Which ligatures are used.
- `character background color`: color | missing value — The color behind the characters, or missing value for none.
- `shadow`: boolean — Do the characters cast a shadow (the Shadow of the font options)? Turning it off keeps its settings.
- `shadow angle`: real — The direction in which the shadow of the characters is cast, in degrees from 0 to 360.
- `shadow blur`: real — The blur of the shadow of the characters, in points from 0 to 100.
- `shadow color`: color — The color of the shadow of the characters.
- `shadow offset`: real — The distance of the shadow from the characters, in points from 0 to 50.
- `shadow opacity`: real — The opacity of the shadow of the characters, from 0 (transparent) to 100 (opaque).
- `link`: text | missing value — The URL the text links to, or missing value if it isn't a link. Setting it makes all of the text one link.
- `paragraph style`: paragraph style | text — The named style of the paragraphs. Set it to a paragraph style or to the name of one. In a tell block for the text, write its paragraph style: the name alone is the class.
- `character style`: character style | text | missing value — The named character style of the text, or missing value for none. Set it to a character style, to the name of one, or to missing value. In a tell block for the text, write its character style: the name alone is the class.
- `list style`: list style | text — The list style of the paragraphs. Set it to a list style or to the name of one, such as "Bullet", "Numbered" or "None". In a tell block for the text, write its list style: the name alone is the class.
- `indent level`: integer — The level of the paragraphs in a list or outline, from 1 to 9.
- `list number start`: integer | missing value — The number a numbered list starts again at with the paragraphs (Start from), or missing value if they go on from the items before (Continue from previous).
- `alignment`: tAHT — The horizontal alignment of the paragraphs.
- `first line indent`: real — The indent of the first line of the paragraphs, in points from the left margin.
- `left indent`: real — The indent of the other lines of the paragraphs, in points from the left margin.
- `right indent`: real — The indent of the paragraphs from the right margin, in points.
- `line spacing type`: line spacing kind — How the line spacing is measured. Changing it resets the line spacing.
- `line spacing`: real — The line spacing: a multiple of the line height if the line spacing type is relative, otherwise points.
- `space before`: real — The space before each paragraph, in points.
- `space after`: real — The space after each paragraph, in points.
- `keep lines together`: boolean — Are the lines of a paragraph kept on the same page?
- `keep with next paragraph`: boolean — Is each paragraph kept on the same page as the one after it?
- `start new page`: boolean — Does each paragraph start on a new page?
- `prevent widows and orphans`: boolean — Are single lines of a paragraph kept from being left alone at the top or bottom of a page?
- `remove hyphenation`: boolean — Are the paragraphs never hyphenated?
- `paragraph background color`: color | missing value — The color behind the paragraphs, or missing value for none.
- `paragraph border type`: stroke kind — The kind of line of the border of the paragraphs (Borders & Rules): solid, short dash, medium dash, long dash or round dash, or no stroke for none. A paragraph that gets a border has it below unless its border position is set.
- `paragraph border color`: color | missing value — The color of the border of the paragraphs, or missing value if there is none. Setting a color gives a paragraph without a border a solid one.
- `paragraph border width`: real — The width of the line of the border of the paragraphs, in points from 0 to 100; 0 for none.
- `paragraph border position`: paragraph border position | missing value — Where the border of the paragraphs is, or missing value if there is none. Setting it gives a paragraph without a border a solid one.
- `paragraph border offset`: real — How far the border of the paragraphs is from the text, in points from 0 to 100.
- `tab stops`: tab stop info list — The tab stops of the paragraphs, from left to right: a list of records like {position:400, alignment:right, leader:"."}. Set the whole list at once.
- `default tab spacing`: real — The distance between the tab stops of the paragraphs that follow those set, in points (Default Spacing in the Tabs pane), greater than 0 and at most 468.
- `decimal tab character`: text — The character that a decimal tab stop of the paragraphs lines up, like "." or "," (Decimal Character in the Tabs pane).
- `placeholder`: boolean — Is all of the text placeholder text? Setting it to true makes the text one placeholder, as Format ▸ Advanced ▸ Define as Placeholder Text does; false makes any placeholder text in it ordinary text.
- `column count`: integer — The number of columns the text is set in. The columns of body text are those of a section: set for any text of a section, they change for all of it. (A column break in the text goes on to the next column.)
- `column gutter`: real | missing value — The space between the columns, in points, or missing value for text in one column.
- `deleted` (r): boolean — Is the text a tracked deletion? Text removed while changes are tracked stays in the text, and in what a script reads, until the change is accepted. Attribute runs end where tracked changes do.
- `containing page` (r): page | missing value — The page on which the text starts: for body text the page it is laid out on, for the text of a shape or text box the page of its shape, for the text of a table cell the page of the cell. Missing value for text that is on no one page (that of a header, a footer or a section master item, which is on every page of its section).
- `position` (r): point | missing value — Where the text starts on its containing page, in points from the top left corner of the page, as for an item: the left edge of its first character and the top of that character’s line. For the text of a table cell, the top left corner of the cell. Missing value if the text has no containing page.
- `line height` (r): real | missing value — The height of the line the text starts in, in points (the position is at its top). Missing value for the text of a table cell, and for text that has no containing page.

### character (inherits rich text)
One of some text's characters.

### paragraph (inherits rich text)
One of some text's paragraphs.
- elements: character, word

### word (inherits rich text)
One of some text's words.
- elements: character

### iWork container
A container for iWork items
- elements: audio clip, chart, image, iWork item, group, line, movie, shape, table, text item

### iWork item
An item which supports formatting How the item sits in the text of the document. The items of a document include the ones that are inline in its text. Make an item at a place in the body text (make new table at after paragraph 3 of body text of document 1) and it is inline there, or anchored there if its placement is given as moving, where Insert puts it: in the middle of the column, just below the line of the place. Given a position too, the item that moves with the text is put at that position on the page of the place, and anchored to the text beside it, as when it is dragged there; setting its position later anchors it again in the same way. Move an item to a place in the body text to anchor it there; an item that was fixed becomes inline. An item other than a table can have one comment: make new comment at shape 1 of document 1 with properties {text:"…"}.
- elements: iWork item, comment
- responds to: exclude shapes, intersect shapes, subtract shapes, unite shapes
- `height`: integer — The height of the iWork item.
- `locked`: boolean — Whether the object is locked.
- `parent` (r): iWork container — The iWork container containing this iWork item.
- `position`: point — The horizontal and vertical coordinates of the top left point of the iWork item.
- `width`: integer — The width of the iWork item.
- `properties` (r): record — All of the item's properties.
- `constrain proportions`: boolean — Does the item keep its proportions when it is resized by hand? (Charts decide this for themselves.)
- `placement`: placement kind — Whether the item stays on its page, moves with the text, or is inline in it.
- `wrap`: wrap kind — How text wraps around the item. An inline item has no wrap.
- `extra space`: real — The space kept between the item and text that wraps around it, in points.
- `text fit`: text fit kind — Whether text that wraps around the item goes around its box or follows its outline (Text Fit).
- `wrap alpha`: real | missing value — For a picture whose outline text follows: how opaque, in percent, its edge is (Alpha). missing value for other items.
- `character offset` (r): integer | missing value — For an item that moves with the text or is inline: the position in the body text where it is anchored, counting from 1. Otherwise missing value. The character there stands for the item: deleting it deletes the item, and moving it moves the item’s anchor.

### audio clip (inherits iWork item)
An audio clip
- `file name`: file | text — The name of the audio file.
- `clip volume`: integer — The volume setting for the audio clip, from 0 (none) to 100 (full volume).
- `repetition method`: playback repetition method — If or how the audio clip repeats.

### shape (inherits iWork item)
A shape container
- responds to: create item style, define default text box, delete item style, exclude shapes, intersect shapes, redefine item style, subtract shapes, unite shapes
- `background fill type`: item fill options — The kind of fill the item has. Setting it changes the fill as the Fill menu of the Style inspector does: what can be kept of the colors, the angle and the image is kept, the rest comes from the theme.
- `object text`: rich text — The text contained within the shape.
- `reflection showing`: boolean — Is the iWork item displaying a reflection?
- `reflection value`: integer — The percentage of reflection of the iWork item, from 0 (none) to 100 (full).
- `rotation`: integer — The rotation of the iWork item, in degrees from 0 to 359.
- `opacity`: integer — The opacity of the object, in percent.
- `fill color`: color | missing value — The color the item is filled with, or missing value if it has no fill or is filled with a gradient or an image. Set it to missing value to remove the fill. (The fill has the same properties as that of cells and charts: background fill type, start color, end color, color angle, gradient stops, gradient type, fill image, image fill type, image scale, image tint color and image tint opacity.)
- `start color`: color | missing value — The first color of the item's gradient fill, or missing value if it has none. Setting it fills the item with a gradient.
- `end color`: color | missing value — The last color of the item's gradient fill, or missing value if it has none. Setting it fills the item with a gradient.
- `color angle`: real | missing value — The angle of the item's gradient fill, in degrees from 0 to 360, or missing value if it has none. Setting it fills the item with a gradient.
- `gradient stops`: color stop list | missing value — The colors of the gradient the item is filled with, from the start, or missing value if it has none. Setting it to two or more color stops fills the item with an advanced gradient.
- `gradient type`: gradient kind | missing value — Whether the gradient the item is filled with is linear or radial, or missing value if it has none. Setting it fills the item with an advanced gradient.
- `fill image`: file | missing value — The image the item is filled with, as a file, or missing value if it has none. Set it to an image file, which is scaled to fill (or, in place of an image, is shown as that one was), or to missing value to take the image away.
- `image fill type`: image fill type | missing value — How the image the item is filled with fills it, or missing value if it has none.
- `image scale`: integer | missing value — The size the image the item is filled with is shown at, in percent of its own, from 10 to 200; missing value unless its image fill type is original or tile, the two that have one.
- `image tint color`: color | missing value — The color the image the item is filled with is tinted with (an advanced image fill), or missing value if it has no tint. Set it to missing value to take the tint away.
- `image tint opacity`: integer | missing value — The opacity of the tint of the image the item is filled with, in percent, or missing value if it has no tint.
- `flipped horizontally`: boolean — Is the item mirrored left to right? (To flip an item top to bottom, as Flip Vertically does, flip it horizontally and add 180 to its rotation.)
- `shape type`: shape kind — The kind of shape. Setting it reshapes the shape within its bounds.
- `corner radius`: real | missing value — The radius of the corners of a rounded rectangle or a callout, in points; missing value for other shapes.
- `point count`: integer | missing value — The number of points of a star (3 to 20) or of sides of a polygon (3 to 11); missing value for other shapes.
- `stroke type`: stroke kind — The kind of line drawn around the item.
- `stroke color`: color | missing value — The color of the item's stroke, or missing value if it has no stroke. Setting it gives an item without a stroke a solid one; missing value takes the stroke away.
- `stroke width`: real — The width of the item's stroke, in points; 0 if it has no stroke. Setting it gives an item without a stroke a solid one, and setting it to 0 removes the stroke.
- `shadow`: boolean — Does the item have a shadow?
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360. A contact shadow has none (0).
- `shadow blur`: real — The blur of the shadow, in points from 0 to 100 (10 to 100 for a contact shadow).
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from the item, in points: from 0 to 50 for a drop shadow, -50 to 50 for a curved shadow and -75 to 75 for a contact shadow.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).
- `shadow kind`: shadow kind — The kind of shadow. Setting it gives the item the theme's first shadow of that kind and turns the shadow on, as the Shadow popup does.
- `shadow curve`: real | missing value — How much a curved shadow curves, from -100 (inward) to 100 (outward), or missing value for other kinds.
- `shadow perspective`: real | missing value — The perspective of a contact shadow, in degrees from 5 to 35, or missing value for other kinds.
- `item style`: integer | missing value — The number of the style the item has, or is a variation of, among the styles of its kind (shape, line, image or movie) at the top of the Style tab of the Format inspector, or missing value if it has none of them (as a text item has at first: its style is the default text box). Setting it gives the item that style, as clicking it does; a shape also takes the style's text.
- `vertical alignment`: tAVT — The vertical alignment of the text in the item.
- `text inset`: real — The space between the text and the edges of the item, in points.
- `column count`: integer — The number of columns the item's text is laid out in.
- `shrink text to fit`: boolean — Is the text made smaller when it doesn't fit in the item?
- `text overflows` (r): boolean — Is there more text than the item shows? The window marks such an item with the clipping indicator, a plus sign at its bottom edge.

### chart (inherits iWork item)
A chart
- elements: series
- `chart type`: chart kind — The type of the chart. Changing it keeps the chart's data.
- `row names`: text list — The names of the rows of the chart's data. In Numbers, setting them changes the cells they are taken from.
- `column names`: text list — The names of the columns of the chart's data. In Numbers, setting them changes the cells they are taken from.
- `data`: any — The chart's data, as the Chart Data editor shows it: a list of rows, each a list of numbers, dates or missing value for an empty cell. In Numbers a chart shows cells of tables: its data are their values, as the tables have them; setting the data to a list of as many rows and columns changes the cells, and setting it to a range of a table (or a list of ranges of one table) makes the chart show those cells instead.
- `group by`: chart grouping — Whether the rows or the columns of the data are the chart's series.
- `category labels reference`: range | range list | missing value — In Numbers, the cells that the chart takes its category labels from: a range of a table, or a list of ranges; missing value if any of the labels is the chart's own, and for a chart that has data of its own. Set it to as many cells as the chart has categories.
- `shared x values`: boolean — Does a scatter or bubble chart take the x values of all its series from the first row or column of its data? If not, each series has x values of its own, before its y values.
- `current data set`: integer | missing value — The index of the set of data that an interactive chart is showing; missing value for other charts.
- `chart style`: integer | missing value — The index of the chart's style among the chart styles of the document's theme, or missing value if it has none of them.
- `chart colors`: text | integer | missing value — The colors of Chart Colors in the Chart inspector that the series of the chart are filled with, by name, or missing value if their fills aren’t those of one of them. Setting it gives every series its fill from that set, in one step, as choosing it in the Colors tab of Chart Colors does. A set can also be given by its index in that tab, from 1.
- `chart images`: text | integer | missing value — The images of Chart Colors that the series are filled with, by name, or missing value; setting it gives every series its image from that set, as the Images tab of Chart Colors does.
- `chart textures`: text | integer | missing value — The textures of Chart Colors that the series are filled with, by name, or missing value; setting it gives every series its texture from that set, as the Textures tab of Chart Colors does. A 2D chart gets them as images. (Some names are those of colors or images as well: each tab has its own property.)
- `hidden data included`: boolean — In Numbers, does the chart show the cells of hidden rows and columns of its tables? (At first it leaves them out.) False outside Numbers.
- `font name`: text — The font of the chart's text. Setting it changes the title, legend and every label to that font's family.
- `font size`: real | missing value — The size of the text of the chart's legend, in points. Setting it makes all the text of the chart larger or smaller in proportion, as the Chart inspector's font size buttons do.
- `title font`: chart font | missing value — The look of the chart's title: a chart font record.
- `legend font`: chart font | missing value — The look of the text of the chart's legend: a chart font record.
- `depth`: real | missing value — How deep a 3D chart is, from 0 to 100 (the Chart Depth slider); missing value for other charts. Setting it fits the scene to the chart's frame, which stays as it is. The depth of cylinders follows their width, and can't be set.
- `x rotation`: real | missing value — How far a 3D chart is tipped toward the viewer, in degrees (for a column chart from -9 to 30); missing value for other charts.
- `y rotation`: real | missing value — How far a 3D chart is turned to the side, in degrees (from -40 to 40, for a bar chart to 9); missing value for other charts.
- `lighting`: lighting style | missing value — The lighting of a 3D chart; missing value for other charts.
- `bar shape`: bar shape | missing value — The shape of the bars of a 3D bar or column chart; missing value for other charts.
- `beveled edges`: boolean — Do the bars or wedges of a 3D stacked bar, stacked column or pie chart have beveled edges? (Can be set for those only.)
- `depth gap`: real | missing value — The gap between the series of a 3D chart from front to back, as a percentage of their depth; missing value for other charts.
- `background color`: color | missing value — The color of the background of the whole chart, behind its title, legend and plot area, or missing value if it has none or is filled with a gradient or an image. (The Background of the Chart pane is the plot area fill.)
- `background fill type`: item fill options — The kind of fill the background of the whole chart has. Setting it changes the fill keeping what it can of its colors and image; the rest comes from the theme.
- `start color`: color | missing value — The first color of the gradient the chart's background is filled with, or missing value if it has none. Setting it fills the background with a gradient.
- `end color`: color | missing value — The last color of the gradient the chart's background is filled with, or missing value if it has none. Setting it fills the background with a gradient.
- `color angle`: real | missing value — The angle of the gradient the chart's background is filled with, in degrees from 0 to 360, or missing value if it has none. Setting it fills the background with a gradient.
- `gradient stops`: color stop list | missing value — The colors of the gradient the chart's background is filled with, from the start, or missing value if it has none. Setting it to two or more color stops fills the background with an advanced gradient.
- `gradient type`: gradient kind | missing value — Whether the gradient the chart's background is filled with is linear or radial, or missing value if it has none. Setting it fills the background with an advanced gradient.
- `fill image`: file | missing value — The image the chart's background is filled with, as a file, or missing value if it has none. Set it to an image file, which is scaled to fill (or, in place of an image, is shown as that one was), or to missing value to take the image away.
- `image fill type`: image fill type | missing value — How the image the chart's background is filled with fills it, or missing value if it has none.
- `image scale`: integer | missing value — The size the image the chart's background is filled with is shown at, in percent of its own, from 10 to 200; missing value unless its image fill type is original or tile, the two that have one.
- `image tint color`: color | missing value — The color the image the chart's background is filled with is tinted with (an advanced image fill), or missing value if it has no tint. Set it to missing value to take the tint away.
- `image tint opacity`: integer | missing value — The opacity of the tint of the image the chart's background is filled with, in percent, or missing value if it has no tint.
- `plot area fill` (r): chart fill | missing value — The fill of the plot area of the chart, inside its axes: the Background of the Chart pane. Its properties can be set. Missing value for a 3D chart, which has none.
- `plot area opacity`: integer | missing value — The opacity of the plot area fill, in percent, or missing value for a 3D chart. (A chart style can give it one; the Format inspector has no control for it.)
- `border showing`: boolean — Is the border of the chart shown?
- `bar gap`: real — The gap between the bars of a set in a column or bar chart, as a percentage of the width of a bar.
- `set gap`: real — The gap between the sets of bars in a column or bar chart, as a percentage of the width of a bar.
- `stroke color`: color | missing value — The color of the chart's border, or missing value if it has none. Setting it shows the border; missing value hides it.
- `stroke width`: real — The width of the chart's border, in points; 0 if it has none. Setting it shows the border, and setting it to 0 hides it.
- `stroke type`: stroke kind — The kind of line of the chart's border; no stroke if it has none. Setting it shows the border, and setting it to no stroke hides it.
- `grouped shadows`: boolean | missing value — Do the series of a column, bar or pie chart cast one shadow together (Grouped) rather than each its own (Individual Series)? Missing value for other charts.
- `pie rotation`: real | missing value — The angle a pie chart is turned by, in degrees from 0 to 360 (Rotation Angle); missing value for other charts.
- `data set name location`: name location kind | missing value — Where an interactive chart shows the name of its data set: top or bottom; missing value for other charts.
- `control type`: chart control kind | missing value — The control with which a reader of an interactive chart changes the data set it shows: slider and buttons, or buttons only; missing value for other charts.
- `data set name font`: chart font | missing value — The look of the name of the data set of an interactive chart: a chart font record; missing value for other charts.
- `title`: text — The title of the chart.
- `title showing`: boolean — Is the title of the chart shown?
- `legend showing`: boolean — Is the legend of the chart shown?
- `legend position`: point — The horizontal and vertical coordinates of the top left point of the legend, on the slide, sheet or page.
- `legend width`: real — The width of the legend, in points.
- `legend height`: real — The height of the legend, in points.
- `legend stroke color`: color | missing value — The color of the line around the legend, or missing value if it has none. Setting it gives the legend a solid line; missing value takes the line away.
- `legend stroke width`: real — The width of the line around the legend, in points; 0 if it has none.
- `legend stroke type`: stroke kind — The kind of line around the legend.
- `legend background color`: color | missing value — The color the legend is filled with, or missing value for none. (For a gradient or an image, see legend fill.)
- `legend fill` (r): chart fill — The fill of the legend, as the Legend pane has it. Its properties can be set.
- `legend opacity`: integer — The opacity of the legend as a whole (its fill, line and text), in percent. (The Format inspector has no control for it; Format > Paste Style gives the legend the opacity of a shape.)
- `legend shadow`: chart shadow | missing value — The shadow of the legend: a chart shadow record, or missing value for none.
- `value axis` (r): chart axis | missing value — The value axis of the chart (the y axis of a scatter or bubble chart); missing value for a pie chart.
- `category axis` (r): chart axis | missing value — The category axis of the chart (for a scatter or bubble chart its x axis, which is a value axis too); missing value for a pie chart.
- `second value axis` (r): chart axis | missing value — The second value axis of a two axis chart; missing value for other charts.

### image (inherits iWork item)
An image container Whether the image is a media placeholder.
- responds to: create item style, delete item style, redefine item style
- `description`: text — Text associated with the image, read aloud by VoiceOver.
- `file` (r): file — The image file.
- `file name`: file | text — The name of the image file.
- `opacity`: integer — The opacity of the object, in percent.
- `reflection showing`: boolean — Is the iWork item displaying a reflection?
- `reflection value`: integer — The percentage of reflection of the iWork item, from 0 (none) to 100 (full).
- `rotation`: integer — The rotation of the iWork item, in degrees from 0 to 359.
- `stroke type`: stroke kind — The kind of line drawn around the item.
- `stroke color`: color | missing value — The color of the item's stroke, or missing value if it has no stroke. Setting it gives an item without a stroke a solid one; missing value takes the stroke away.
- `stroke width`: real — The width of the item's stroke, in points; 0 if it has no stroke. Setting it gives an item without a stroke a solid one, and setting it to 0 removes the stroke.
- `shadow`: boolean — Does the item have a shadow?
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360. A contact shadow has none (0).
- `shadow blur`: real — The blur of the shadow, in points from 0 to 100 (10 to 100 for a contact shadow).
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from the item, in points: from 0 to 50 for a drop shadow, -50 to 50 for a curved shadow and -75 to 75 for a contact shadow.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).
- `shadow kind`: shadow kind — The kind of shadow. Setting it gives the item the theme's first shadow of that kind and turns the shadow on, as the Shadow popup does.
- `shadow curve`: real | missing value — How much a curved shadow curves, from -100 (inward) to 100 (outward), or missing value for other kinds.
- `shadow perspective`: real | missing value — The perspective of a contact shadow, in degrees from 5 to 35, or missing value for other kinds.
- `item style`: integer | missing value — The number of the style the item has, or is a variation of, among the styles of its kind (shape, line, image or movie) at the top of the Style tab of the Format inspector, or missing value if it has none of them (as a text item has at first: its style is the default text box). Setting it gives the item that style, as clicking it does; a shape also takes the style's text.
- `flipped horizontally`: boolean — Is the item mirrored left to right? (To flip an item top to bottom, as Flip Vertically does, flip it horizontally and add 180 to its rotation.)
- `natural size` (r): real list — The width and height of the image file's picture, in points.
- `mask frame`: real list | missing value — The part of the image that shows, if it is masked (cropped): {left, top, width, height}, in points from the top left corner of the whole image at the size it has on the page; missing value if it isn't masked. The image's position, width and height are then those of the part that shows. Setting it masks the image (Format ▸ Image ▸ Mask, then Edit Mask); missing value removes the mask (Unmask).
- `mask shape`: shape kind | missing value — The shape of the mask, or missing value if the image isn't masked. Setting it masks the image with that shape (Mask with Shape), in the mask frame if it has one and over the whole image if not; missing value removes the mask.
- `mask corner radius`: real | missing value — The radius of the corners of the mask, in points, if its shape is a rounded rectangle (the handle at its corner while the mask is edited); otherwise missing value.
- `exposure`: real — How much lighter (above 0) or darker (below 0) the picture is made, in percent from -100 to 100 (Exposure).
- `saturation`: real — How much more (above 0) or less (below 0) colorful the picture is made, in percent from -100 to 100; -100 is black and white (Saturation).
- `contrast`: real — How much the contrast of the picture is raised or lowered, in percent from -100 to 100 (Contrast, in the Adjust Image window).
- `highlights`: real — How much the light parts of the picture are made lighter or darker, in percent from -100 to 100 (Highlights).
- `shadows`: real — How much the dark parts of the picture are made lighter or darker, in percent from -100 to 100 (Shadows).
- `sharpness`: real — How much the picture is sharpened or softened, in percent from -100 to 100 (Sharpness).
- `noise reduction`: real — How much noise is taken out of the picture, in percent from 0 to 100 (De-noise).
- `temperature`: real — How much warmer (above 0) or cooler (below 0) the colors of the picture are made, in percent from -100 to 100 (Temperature).
- `tint`: real — How much the colors of the picture are shifted towards magenta (above 0) or green (below 0), in percent from -100 to 100 (Tint).
- `black level`: real — The level of the picture that becomes black, in percent from 0 to 100; 0 leaves it as it is (Levels).
- `white level`: real — The level of the picture that becomes white, in percent from 0 to 100; 100 leaves it as it is (Levels).
- `enhanced`: boolean — Is the picture corrected by iWork, on top of its other adjustments (Enhance)? All of the adjustments are 0, the levels 0 and 100, and enhanced false for a picture as it came.
- `instant alpha`: boolean — Has Instant Alpha made parts of the picture transparent? It is applied by hand; set this to false to remove it, as Remove Instant Alpha does.
- `placeholder`: boolean — Is the image a media placeholder, as a template's pictures are: one that shows a button for choosing another to take its place, and that one dropped on it replaces? Setting it is Format ▸ Advanced ▸ Define as Media Placeholder.

### group (inherits iWork container)
A group container How the group sits in the text of the document, and its comment.
- elements: comment
- `height`: integer — The height of the iWork item.
- `parent` (r): iWork container — The iWork container containing this iWork item.
- `position`: point — The horizontal and vertical coordinates of the top left point of the iWork item.
- `width`: integer — The width of the iWork item.
- `rotation`: integer — The rotation of the iWork item, in degrees from 0 to 359.
- `properties` (r): record — All of the group's properties.
- `locked`: boolean — Whether the group is locked.
- `constrain proportions` (r): boolean — Does the group keep its proportions when it is resized by hand? (A group always does.)
- `placement`: placement kind — Whether the group stays on its page, moves with the text, or is inline in it.
- `wrap`: wrap kind — How text wraps around the group. An inline group has no wrap.
- `extra space`: real — The space kept between the group and text that wraps around it, in points.
- `text fit`: text fit kind — Whether text that wraps around the group goes around its box or follows its outline (Text Fit).
- `wrap alpha`: real | missing value — For a picture whose outline text follows: how opaque, in percent, its edge is (Alpha). missing value for other items.
- `character offset` (r): integer | missing value — For a group that moves with the text or is inline: the position in the body text where it is anchored, counting from 1. Otherwise missing value.

### line (inherits iWork item)
A line
- responds to: create item style, delete item style, redefine item style
- `end point`: point — A list of two numbers indicating the horizontal and vertical position of the line ending point.
- `reflection showing`: boolean — Is the iWork item displaying a reflection?
- `reflection value`: integer — The percentage of reflection of the iWork item, from 0 (none) to 100 (full).
- `rotation`: integer — The rotation of the iWork item, in degrees from 0 to 359.
- `start point`: point — A list of two numbers indicating the horizontal and vertical position of the line starting point.
- `stroke type`: stroke kind — The kind of line drawn around the item.
- `stroke color`: color | missing value — The color of the item's stroke, or missing value if it has no stroke. Setting it gives an item without a stroke a solid one; missing value takes the stroke away.
- `stroke width`: real — The width of the item's stroke, in points; 0 if it has no stroke. Setting it gives an item without a stroke a solid one, and setting it to 0 removes the stroke.
- `head endpoint type`: endpoint kind — The shape of the line's end at its end point.
- `tail endpoint type`: endpoint kind — The shape of the line's end at its start point.
- `connected from`: iWork item | missing value — The item the start of a connection line (Insert > Line > Straight, Curved or Right Angle Connection Line) is connected to, or missing value if it is free or the line is no connection line. Setting it connects the start to another item of the line's page, slide, sheet or group, as dragging the end onto it does, or with missing value leaves it free. A line can't be connected to a line, nor to an item in a line of text or that moves with the text. To make a connection line: make new line with properties {connected from:shape 1, connected to:shape 2}.
- `connected to`: iWork item | missing value — The item the end of a connection line is connected to (where its arrowhead is at first), or missing value. Set it as connected from.
- `connection kind`: connection kind | missing value — The kind of a connection line, or missing value for a line that is no connection line.
- `start offset`: real | missing value — How far the start of a connection line stops short of the item it is connected to, in points from 0 to 4000 (Offsets: Start), or missing value for a line that is no connection line.
- `end offset`: real | missing value — How far the end of a connection line stops short of the item it is connected to, in points from 0 to 4000 (Offsets: End), or missing value.
- `shadow`: boolean — Does the item have a shadow?
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360. A contact shadow has none (0).
- `shadow blur`: real — The blur of the shadow, in points from 0 to 100 (10 to 100 for a contact shadow).
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from the item, in points: from 0 to 50 for a drop shadow, -50 to 50 for a curved shadow and -75 to 75 for a contact shadow.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).
- `shadow kind`: shadow kind — The kind of shadow. Setting it gives the item the theme's first shadow of that kind and turns the shadow on, as the Shadow popup does.
- `shadow curve`: real | missing value — How much a curved shadow curves, from -100 (inward) to 100 (outward), or missing value for other kinds.
- `shadow perspective`: real | missing value — The perspective of a contact shadow, in degrees from 5 to 35, or missing value for other kinds.
- `item style`: integer | missing value — The number of the style the item has, or is a variation of, among the styles of its kind (shape, line, image or movie) at the top of the Style tab of the Format inspector, or missing value if it has none of them (as a text item has at first: its style is the default text box). Setting it gives the item that style, as clicking it does; a shape also takes the style's text.

### movie (inherits iWork item)
A movie container Whether the movie is a media placeholder.
- responds to: create item style, delete item style, redefine item style
- `file name`: file | text — The name of the movie file.
- `movie volume`: integer — The volume setting for the movie, from 0 (none) to 100 (full volume).
- `opacity`: integer — The opacity of the object, in percent.
- `reflection showing`: boolean — Is the iWork item displaying a reflection?
- `reflection value`: integer — The percentage of reflection of the iWork item, from 0 (none) to 100 (full).
- `repetition method`: playback repetition method — If or how the movie repeats.
- `rotation`: integer — The rotation of the iWork item, in degrees from 0 to 359.
- `stroke type`: stroke kind — The kind of line drawn around the item.
- `stroke color`: color | missing value — The color of the item's stroke, or missing value if it has no stroke. Setting it gives an item without a stroke a solid one; missing value takes the stroke away.
- `stroke width`: real — The width of the item's stroke, in points; 0 if it has no stroke. Setting it gives an item without a stroke a solid one, and setting it to 0 removes the stroke.
- `shadow`: boolean — Does the item have a shadow?
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360. A contact shadow has none (0).
- `shadow blur`: real — The blur of the shadow, in points from 0 to 100 (10 to 100 for a contact shadow).
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from the item, in points: from 0 to 50 for a drop shadow, -50 to 50 for a curved shadow and -75 to 75 for a contact shadow.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).
- `shadow kind`: shadow kind — The kind of shadow. Setting it gives the item the theme's first shadow of that kind and turns the shadow on, as the Shadow popup does.
- `shadow curve`: real | missing value — How much a curved shadow curves, from -100 (inward) to 100 (outward), or missing value for other kinds.
- `shadow perspective`: real | missing value — The perspective of a contact shadow, in degrees from 5 to 35, or missing value for other kinds.
- `item style`: integer | missing value — The number of the style the item has, or is a variation of, among the styles of its kind (shape, line, image or movie) at the top of the Style tab of the Format inspector, or missing value if it has none of them (as a text item has at first: its style is the default text box). Setting it gives the item that style, as clicking it does; a shape also takes the style's text.
- `placeholder`: boolean — Is the movie a media placeholder, as a template's pictures are: one that shows a button for choosing another to take its place, and that one dropped on it replaces? Setting it is Format ▸ Advanced ▸ Define as Media Placeholder.

### table (inherits iWork item)
A table The rest of the Table inspector: the outline, grid lines, alternating row color, font and font size of the whole table. How the table runs on from page to page.
- elements: cell, row, column, range, merged range
- responds to: fit height, fit width, sort
- `name`: text — The item's name.
- `cell range` (r): range — The range describing every cell in the table.
- `selection range`: range — The cells currently selected in the table.
- `row count`: integer — The number of rows in the table.
- `column count`: integer — The number of columns in the table.
- `header row count`: integer — The number of header rows in the table.
- `header column count`: integer — The number of header columns in the table.
- `footer row count`: integer — The number of footer rows in the table.
- `table style`: integer — Which of the Table Styles of the Table inspector the table was last given, from 1 (the first) to 6. Setting it gives the table that style, as clicking it does.
- `name visible`: boolean — Is the table's name shown above it?
- `alternating rows`: boolean — Does every other row of the body have the table style's alternating row color?
- `alternating row color`: color | missing value — The color of the alternating rows (missing value if the table style gives them a fill that isn't a color). Setting it doesn't turn alternating rows on.
- `outline`: border | missing value — The line around the table, or missing value if it has none. Setting it to missing value (or a border of no stroke) takes away the outline of the name too.
- `name outlined`: boolean — Does the outline go around the table's name too?
- `horizontal gridlines`: boolean — Are there lines between the rows of the body?
- `vertical gridlines`: boolean — Are there lines between the columns of the body?
- `header column gridlines`: boolean — Are there lines between the rows of the header columns?
- `header row gridlines`: boolean — Are there lines between the columns of the header rows?
- `footer row gridlines`: boolean — Are there lines between the columns of the footer rows?
- `auto fit rows`: boolean — Do the rows grow and shrink to fit what is in their cells (Resize rows to fit cell contents)?
- `right to left`: boolean — Do the columns go from right to left, the first on the right (Table Direction)?
- `font name`: text — The font of the whole table: of every cell and of the name. A family (“Georgia”) keeps the cells that are bold or italic so. A font (“Georgia-Bold”) is a family and a typeface, as the Text inspector chooses them with the table selected: every cell and the name get that font, and the table’s styles keep their bold header and footer rows for later changes. The table gives back the family.
- `font size`: real — The size of the text of the body, in points. Setting it makes all the text of the table, headers and name included, larger or smaller by the same proportion, as the Table Font Size buttons do.
- `header rows repeated`: boolean — Are the header rows repeated at the top of each page the table is printed on?
- `header columns repeated`: boolean — Are the header columns repeated at the left of each page the table is printed on?
- `repeating header rows`: boolean — Are the header rows of the table repeated at the top of each page or column it runs on to (Repeat Header Rows on Each Page)?

### text item (inherits iWork item)
A text container
- responds to: create item style, define default text box, delete item style, exclude shapes, intersect shapes, redefine item style, subtract shapes, unite shapes
- `background fill type`: item fill options — The kind of fill the item has. Setting it changes the fill as the Fill menu of the Style inspector does: what can be kept of the colors, the angle and the image is kept, the rest comes from the theme.
- `object text`: rich text — The text contained within the text item.
- `opacity`: integer — The opacity of the object, in percent.
- `reflection showing`: boolean — Is the iWork item displaying a reflection?
- `reflection value`: integer — The percentage of reflection of the iWork item, from 0 (none) to 100 (full).
- `rotation`: integer — The rotation of the iWork item, in degrees from 0 to 359.
- `fill color`: color | missing value — The color the item is filled with, or missing value if it has no fill or is filled with a gradient or an image. Set it to missing value to remove the fill. (The fill has the same properties as that of cells and charts: background fill type, start color, end color, color angle, gradient stops, gradient type, fill image, image fill type, image scale, image tint color and image tint opacity.)
- `start color`: color | missing value — The first color of the item's gradient fill, or missing value if it has none. Setting it fills the item with a gradient.
- `end color`: color | missing value — The last color of the item's gradient fill, or missing value if it has none. Setting it fills the item with a gradient.
- `color angle`: real | missing value — The angle of the item's gradient fill, in degrees from 0 to 360, or missing value if it has none. Setting it fills the item with a gradient.
- `gradient stops`: color stop list | missing value — The colors of the gradient the item is filled with, from the start, or missing value if it has none. Setting it to two or more color stops fills the item with an advanced gradient.
- `gradient type`: gradient kind | missing value — Whether the gradient the item is filled with is linear or radial, or missing value if it has none. Setting it fills the item with an advanced gradient.
- `fill image`: file | missing value — The image the item is filled with, as a file, or missing value if it has none. Set it to an image file, which is scaled to fill (or, in place of an image, is shown as that one was), or to missing value to take the image away.
- `image fill type`: image fill type | missing value — How the image the item is filled with fills it, or missing value if it has none.
- `image scale`: integer | missing value — The size the image the item is filled with is shown at, in percent of its own, from 10 to 200; missing value unless its image fill type is original or tile, the two that have one.
- `image tint color`: color | missing value — The color the image the item is filled with is tinted with (an advanced image fill), or missing value if it has no tint. Set it to missing value to take the tint away.
- `image tint opacity`: integer | missing value — The opacity of the tint of the image the item is filled with, in percent, or missing value if it has no tint.
- `stroke type`: stroke kind — The kind of line drawn around the item.
- `stroke color`: color | missing value — The color of the item's stroke, or missing value if it has no stroke. Setting it gives an item without a stroke a solid one; missing value takes the stroke away.
- `stroke width`: real — The width of the item's stroke, in points; 0 if it has no stroke. Setting it gives an item without a stroke a solid one, and setting it to 0 removes the stroke.
- `shadow`: boolean — Does the item have a shadow?
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360. A contact shadow has none (0).
- `shadow blur`: real — The blur of the shadow, in points from 0 to 100 (10 to 100 for a contact shadow).
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from the item, in points: from 0 to 50 for a drop shadow, -50 to 50 for a curved shadow and -75 to 75 for a contact shadow.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).
- `shadow kind`: shadow kind — The kind of shadow. Setting it gives the item the theme's first shadow of that kind and turns the shadow on, as the Shadow popup does.
- `shadow curve`: real | missing value — How much a curved shadow curves, from -100 (inward) to 100 (outward), or missing value for other kinds.
- `shadow perspective`: real | missing value — The perspective of a contact shadow, in degrees from 5 to 35, or missing value for other kinds.
- `item style`: integer | missing value — The number of the style the item has, or is a variation of, among the styles of its kind (shape, line, image or movie) at the top of the Style tab of the Format inspector, or missing value if it has none of them (as a text item has at first: its style is the default text box). Setting it gives the item that style, as clicking it does; a shape also takes the style's text.
- `vertical alignment`: tAVT — The vertical alignment of the text in the item.
- `text inset`: real — The space between the text and the edges of the item, in points.
- `column count`: integer — The number of columns the item's text is laid out in.
- `shrink text to fit`: boolean — Is the text made smaller when it doesn't fit in the item?
- `text overflows` (r): boolean — Is there more text than the item shows? The window marks such an item with the clipping indicator, a plus sign at its bottom edge.

### range
A range of cells in a table
- elements: cell, column, row, highlight rule
- responds to: clear, fill down, fill left, fill right, fill up, fit height, fit width, merge, paste style, unmerge
- `font name`: text — The font of the range's cells.
- `font size`: real — The font size of the range's cells.
- `format`: NMCT | any — The format the cells show their values in (that of the first cell). Cells with the automatic format take one from what was typed in them or from their formula: “$5” is shown as currency, “12%” as percent, “1h 30m” as a duration, a date as date and time, “1E3” as scientific and “1 1/2” as a fraction, and that is the format given; for plain numbers and text it is automatic. (automatic format tells whether the format is the cells' own.) It is missing value for a custom format (see custom format name). The formats number and text are given as the classes of those names, which is what a script compiles the words to, so that “format of cell 1 is number” holds. Setting it gives the cells that format as their own (automatic takes it away), and keeps their values, but a duration given a format for numbers (number, currency, percent, a slider and so on) becomes that many days; a duration can’t have the date and time format.
- `alignment`: tAHT — The horizontal alignment of content in the range's cells.
- `name` (r): text — The range's coordinates.
- `text color`: color — The text color of the range's cells.
- `text wrap`: boolean — Whether text should wrap in the range's cells.
- `background color`: color | missing value — The color the cells are filled with (that of the first cell), or missing value if they have no fill or are filled with a gradient or an image. Set it to missing value to take the fill away, as No Fill in the Cell inspector does, even from header cells that the table style fills.
- `vertical alignment`: tAVT — The vertical alignment of content in the range's cells.
- `table` (r): table — The table that the cells are in.
- `value`: any — The values of the cells: for a row or a column a list with a value for each cell, for another range a list of rows, each a list. To set it, give such a list (missing value empties a cell; cells beyond the end of the list are left alone) or one value for every cell. All the cells change in one step.
- `formatted value` (r): any — The values of the cells as the table shows them, in lists like those of value.
- `formula`: any — The formulas of the cells, each text that begins with “=” or missing value for a cell without a formula, in lists like those of value. When setting it, missing value leaves a cell as it is.
- `coordinate formula` (r): any — The formulas of the cells with every reference written as coordinates, in lists like those of formula.
- `bold`: boolean — Is the text of the cells bold?
- `italic`: boolean — Is the text of the cells italic?
- `underline type`: underline kind — How the text of the cells is underlined.
- `strikethrough type`: strikethrough kind — How the text of the cells is struck through.
- `top border`: border | missing value — The line along the top of the range, or missing value for none. When setting it, what the record leaves out stays as it is.
- `bottom border`: border | missing value — The line along the bottom of the range, or missing value for none.
- `left border`: border | missing value — The line along the left side of the range, or missing value for none.
- `right border`: border | missing value — The line along the right side of the range, or missing value for none.
- `outside border`: border | missing value — The line around the range. It is missing value if there is none or if the four sides differ.
- `inner horizontal border`: border | missing value — The lines between the rows of the range, or missing value for none.
- `inner vertical border`: border | missing value — The lines between the columns of the range, or missing value for none.
- `automatic format` (r): boolean — Do the cells have the automatic format, as the Data Format menu shows it (that of the first cell)? Their values are then shown in the format they were typed in. Set format to automatic to give cells the automatic format.
- `decimal places`: integer | missing value — The number of decimal places that numbers, currencies and percentages are shown with, or missing value for as many as needed.
- `thousands separator`: boolean — Are numbers shown with a thousands separator?
- `negative style`: negative number style | missing value — How negative numbers are shown, or missing value if the cells don't have a number format.
- `currency code`: text | missing value — The three-letter code of the currency of cells with the currency format, like “USD”, or missing value.
- `currency symbol` (r): text | missing value — The symbol of the currency of cells with the currency format, or missing value.
- `accounting style`: boolean — Do cells with the currency format have the currency symbol at the edge of the cell?
- `fraction accuracy`: fraction kind | missing value — How exact the fractions in cells with the fraction format are, or missing value for other cells.
- `date format`: text | missing value — The pattern that dates are shown with, like “EEEE, MMMM d, y”, or missing value if the cells show no date.
- `time format`: text | missing value — The pattern that times are shown with, like “h:mm a”, or missing value if the cells show no time.
- `automatic duration units`: boolean — Do cells with the duration format choose their units by the values in them?
- `largest duration unit`: duration unit | missing value — The largest unit that durations are shown in, or missing value if the cells don't have the duration format.
- `smallest duration unit`: duration unit | missing value — The smallest unit that durations are shown in, or missing value if the cells don't have the duration format.
- `duration style`: duration unit style | missing value — How the units of durations are labeled, or missing value if the cells don't have the duration format.
- `text inset`: real | missing value — The space between the text of the cells and their edges, in points (that of the first cell).
- `start color`: color | missing value — The first color of the gradient the cells are filled with (that of the first cell), or missing value if they have none. Setting it fills the cells with a gradient.
- `end color`: color | missing value — The last color of the gradient the cells are filled with, or missing value if they have none. Setting it fills the cells with a gradient.
- `color angle`: real | missing value — The angle of the gradient the cells are filled with, in degrees from 0 to 360, or missing value if they have none. Setting it fills the cells with a gradient.
- `fill image`: file | missing value — The image the cells are filled with, as a file, or missing value if they have none. Set it to an image file, which is scaled to fill each cell (or, in place of an image, is shown as that one was), or to missing value to take the image away.
- `background fill type`: item fill options — The kind of fill the cells have (that of the first cell). Setting it changes the fill as the Fill menu of the Cell inspector does: what can be kept of the colors, the angle and the image is kept, the rest comes from the theme.
- `gradient stops`: color stop list | missing value — The colors of the gradient the cells are filled with, from the start, or missing value if they have none. Setting it to two or more records fills the cells with an advanced gradient: set gradient stops of range "B2:D4" of table 1 to {{color:{65535, 0, 0}, location:0}, {color:{65535, 65535, 0}, location:40, midpoint:30}, {color:{0, 0, 65535}, location:100, opacity:50}}.
- `gradient type`: gradient kind | missing value — Whether the gradient the cells are filled with is linear or radial, or missing value if they have none. Setting it fills the cells with an advanced gradient.
- `image fill type`: image fill type | missing value — How the image the cells are filled with fills each cell, or missing value if they have none.
- `image scale`: integer | missing value — The size the image the cells are filled with is shown at, in percent of its own, from 10 to 200; missing value unless its image fill type is original or tile, the two that have one.
- `image tint color`: color | missing value — The color the image the cells are filled with is tinted with (an advanced image fill), or missing value if it has no tint. Set it to missing value to take the tint away.
- `image tint opacity`: integer | missing value — The opacity of the tint of the image the cells are filled with, in percent, or missing value if it has no tint.
- `numeral base`: integer | missing value — The base that cells with the numeral system format show numbers in, from 2 to 36, or missing value for other cells.
- `base places`: integer | missing value — The least number of digits that cells with the numeral system format show, with zeros in front (0 for no zeros), or missing value for other cells.
- `twos complement`: boolean | missing value — Do cells with the numeral system format show negative numbers in two's complement, rather than with a minus sign? Only bases 2, 8 and 16 can; missing value for cells of other formats.
- `minimum value`: real | missing value — The least value of a slider or stepper, or missing value for other cells.
- `maximum value`: real | missing value — The greatest value of a slider or stepper, or missing value for other cells.
- `increment`: real | missing value — The step of a slider or stepper, or missing value for other cells.
- `control format`: NMCT | any | missing value — How a slider or stepper shows its value: number, currency, percent, fraction or scientific; missing value for other cells.
- `pop up menu starts blank`: boolean | missing value — Does a pop-up menu cell start blank, rather than with the first item of its menu, as Start with Blank and Start with First Item choose? Missing value for other cells.
- `pop up menu items`: any — The items of a pop-up menu cell (a list of text, numbers, dates or booleans), or missing value for other cells. The value of the cell is one of them. Setting it to a list of text gives every cell of the range a menu of those items: a cell keeps its value if that is still an item, and gets the first item otherwise. (Set the format of the cells to pop up menu first.)
- `custom format name`: text | missing value — The name of the custom format of the cells, or missing value if they have none. Setting it gives the cells one of the document's custom formats (see the custom format class), as choosing it in the Data Format menu does.

### cell (inherits range)
A cell in a table
- `column` (r): column — The cell's column.
- `row` (r): row — The cell's row.
- `value`: number | date | text | boolean | missing value — The value of the cell: a number, text, a date or a boolean, or missing value if the cell is empty. A duration is a number of seconds. Text is taken as if it were typed into the cell, so “12%” is a number, “1h 30m” a duration and “=A1+1” a formula. A new value leaves the format of the cell as it is: a number set in a currency cell is a currency, in a duration cell a duration of that many seconds, in a cell with the text format text, and a slider, stepper, star rating or checkbox stays one. (A value that the format can’t show, like a date in a currency cell, gets the automatic format, as it does when typed. Giving a duration one of the number formats turns it into a number of days.)
- `formatted value` (r): text — The formatted value in the cell, or missing value if the cell is empty.
- `formula`: text | missing value — The formula of the cell, as text that begins with “=”, or missing value if the cell has none.
- `coordinate formula` (r): text | missing value — The formula of the cell with every reference written as coordinates (“=B2×Costs::$C$4”), where formula names cells by their headers as the formula bar does (“=Rent Jan×Rate”); or missing value if the cell has no formula. It can be set as the formula of a cell.
- `formula error` (r): text | missing value — What is wrong, if the formula of the cell has an error (its value is then missing value); otherwise missing value.
- `merged range` (r): range | missing value — The range of merged cells that the cell belongs to, or missing value if it isn't merged.
- `comment`: text | missing value — The text of the comment on the cell, or missing value if there is none.
- `comment author` (r): text | missing value — Who the comment on the cell is by, or missing value if there is none.
- `object text`: rich text — The text of the cell as rich text: its words, paragraphs and attribute runs, with formatting that can differ from one part to another, links, and line and paragraph breaks. Each change is made as if typed in the cell, and so is one step for Undo. Formatting all of the text formats the cell, which keeps its value (a number stays one); otherwise text that has no formatting of its own goes back into the cell as plain text, as typed. (The value of the cell is this text, without the formatting.) Setting it replaces the text, which takes the formatting of the start of the old.

### row (inherits range)
A row of cells in a table
- `address` (r): integer — The row's index in the table (e.g., the second row has address 2).
- `height`: real — The height of the row.
- `hidden`: boolean — Is the row hidden? (Also true for a row that a filter hides.)

### column (inherits range)
A column of cells in a table
- `address` (r): integer — The column's index in the table (e.g., the second column has address 2).
- `width`: real — The width of the column.
- `hidden`: boolean — Is the column hidden?

### misspelled word (inherits rich text)
A word that the spell checker finds misspelled: one that Check Spelling While Typing underlines, whether it is on or not. The text is checked when its misspelled words are asked for, in the language of each paragraph; grammar is not. Setting a misspelled word replaces it, as choosing a suggestion does.
- `suggestions` (r): text list — The spell checker's guesses at the word meant, as Spelling and Grammar shows them; perhaps none.

### attribute run (inherits rich text)
A stretch of text with the same character formatting throughout; runs also end where a link begins or ends and where the paragraph style changes.

### paragraph style
One of a document's named paragraph styles. Changing a property of the style changes every paragraph in the style that hasn't been given a value of its own.
- `name`: text — The name of the style.
- `properties` (r): record — All of the style's properties.
- `font`: text — The name of the font.
- `size`: real — The size of the font, in points.
- `color`: color — The color of the text. In a tell block for the text, write its color: color alone is the type.
- `bold`: boolean — Is text in the style bold?
- `italic`: boolean — Is text in the style italic?
- `underline type`: underline kind — How text in the style is underlined.
- `underline color`: color | missing value — The color of the underline, or missing value for the color of text in the style.
- `strikethrough type`: strikethrough kind — How text in the style is struck through.
- `strikethrough color`: color | missing value — The color of the strikethrough, or missing value for the color of text in the style.
- `outline`: boolean — Is text in the style drawn in outline?
- `superscript`: boolean — Is text in the style superscript?
- `subscript`: boolean — Is text in the style subscript?
- `baseline shift`: real — How far text in the style is raised above the baseline, in points. Negative to lower it.
- `capitalization type`: capitalization kind — How text in the style is capitalized.
- `tracking`: real — The character spacing, as a percentage of the font size added between characters. 0 is normal.
- `ligatures`: ligature kind — Which ligatures are used.
- `character background color`: color | missing value — The color behind the characters, or missing value for none.
- `shadow`: boolean — Do characters in the style cast a shadow (the Shadow of the font options)? Turning it off keeps its settings.
- `shadow angle`: real — The direction in which the shadow of the characters is cast, in degrees from 0 to 360.
- `shadow blur`: real — The blur of the shadow of the characters, in points from 0 to 100.
- `shadow color`: color — The color of the shadow of the characters.
- `shadow offset`: real — The distance of the shadow from the characters, in points from 0 to 50.
- `shadow opacity`: real — The opacity of the shadow of the characters, from 0 (transparent) to 100 (opaque).
- `alignment`: tAHT — The horizontal alignment of paragraphs in the style.
- `first line indent`: real — The indent of the first line of paragraphs in the style, in points from the left margin.
- `left indent`: real — The indent of the other lines of paragraphs in the style, in points from the left margin.
- `right indent`: real — The indent of paragraphs in the style from the right margin, in points.
- `line spacing type`: line spacing kind — How the line spacing is measured. Changing it resets the line spacing.
- `line spacing`: real — The line spacing: a multiple of the line height if the line spacing type is relative, otherwise points.
- `space before`: real — The space before each paragraph in the style, in points.
- `space after`: real — The space after each paragraph in the style, in points.
- `keep lines together`: boolean — Are the lines of a paragraph in the style kept on the same page?
- `keep with next paragraph`: boolean — Is each paragraph in the style kept on the same page as the one after it?
- `start new page`: boolean — Does each paragraph in the style start on a new page?
- `prevent widows and orphans`: boolean — Are single lines of a paragraph in the style kept from being left alone at the top or bottom of a page?
- `remove hyphenation`: boolean — Are paragraphs in the style never hyphenated?
- `paragraph background color`: color | missing value — The color behind paragraphs in the style, or missing value for none.
- `paragraph border type`: stroke kind — The kind of line of the border of paragraphs in the style (Borders & Rules): solid, short dash, medium dash, long dash or round dash, or no stroke for none. A paragraph that gets a border has it below unless its border position is set.
- `paragraph border color`: color | missing value — The color of the border of paragraphs in the style, or missing value if there is none. Setting a color gives a paragraph without a border a solid one.
- `paragraph border width`: real — The width of the line of the border of paragraphs in the style, in points from 0 to 100; 0 for none.
- `paragraph border position`: paragraph border position | missing value — Where the border of paragraphs in the style is, or missing value if there is none. Setting it gives a paragraph without a border a solid one.
- `paragraph border offset`: real — How far the border of paragraphs in the style is from the text, in points from 0 to 100.
- `tab stops`: tab stop info list — The tab stops of paragraphs in the style, from left to right: a list of records like {position:400, alignment:right, leader:"."}. Set the whole list at once.
- `default tab spacing`: real — The distance between the tab stops of paragraphs in the style that follow those set, in points (Default Spacing in the Tabs pane), greater than 0 and at most 468.
- `decimal tab character`: text — The character that a decimal tab stop of paragraphs in the style lines up, like "." or "," (Decimal Character in the Tabs pane).
- `following paragraph style`: paragraph style | text | missing value — The style of the paragraph begun by pressing Return in this one, or missing value for the same style.
- `list style`: list style | text — The list style that goes with the style. Giving text the paragraph style doesn't change its list style.

### character style
One of a document's named character styles. The first, None, stands for no character style.
- `name`: text — The name of the style.
- `properties` (r): record — All of the style's properties.
- `font`: text | missing value — The name of the font, or missing value if the style leaves the font to the paragraph style.
- `size`: real | missing value — The size of the font, in points, or missing value if the style leaves the size to the paragraph style.
- `color`: color | missing value — The color of the text, or missing value if the style leaves the color to the paragraph style. In a tell block for the style, write its color: color alone is the type.
- `bold`: boolean — Is text in the style bold?
- `italic`: boolean — Is text in the style italic?
- `underline type`: underline kind — How text in the style is underlined.
- `underline color`: color | missing value — The color of the underline, or missing value for the color of text in the style.
- `strikethrough type`: strikethrough kind — How text in the style is struck through.
- `strikethrough color`: color | missing value — The color of the strikethrough, or missing value for the color of text in the style.
- `outline`: boolean — Is text in the style drawn in outline?
- `superscript`: boolean — Is text in the style superscript?
- `subscript`: boolean — Is text in the style subscript?
- `baseline shift`: real — How far text in the style is raised above the baseline, in points. Negative to lower it.
- `capitalization type`: capitalization kind — How text in the style is capitalized.
- `tracking`: real — The character spacing, as a percentage of the font size added between characters. 0 is normal.
- `ligatures`: ligature kind — Which ligatures are used.
- `character background color`: color | missing value — The color behind the characters, or missing value for none.
- `shadow`: boolean — Do characters in the style cast a shadow (the Shadow of the font options)? Turning it off keeps its settings.
- `shadow angle`: real — The direction in which the shadow of the characters is cast, in degrees from 0 to 360.
- `shadow blur`: real — The blur of the shadow of the characters, in points from 0 to 100.
- `shadow color`: color — The color of the shadow of the characters.
- `shadow offset`: real — The distance of the shadow from the characters, in points from 0 to 50.
- `shadow opacity`: real — The opacity of the shadow of the characters, from 0 (transparent) to 100 (opaque).

### list style
One of a document's named list styles: bullets, numbers and so on. The first, None, makes paragraphs that aren't list items. Each of its nine list levels says how the paragraphs of that indent level are labelled and indented. The properties it shares with its levels are those of every level: missing value when the levels differ, and setting one, or giving it to make, sets every level.
- elements: list level
- `name`: text — The name of the style.
- `properties` (r): record — All of the style's properties.
- `label color`: color | missing value — The color of the bullets and numbers of every level, or missing value for the color of the text.
- `label type`: list label kind | missing value — The kind of label (Bullets & Lists in the Format inspector), or missing value if the levels differ.
- `text label string`: text | missing value — The characters of a text bullet, or missing value if the levels differ.
- `number label style`: list number format | missing value — The format of the numbers of a numbered level, or missing value if the levels differ. Missing value too for a format of another script, such as Chinese numerals.
- `number label tiered`: boolean | missing value — Do the numbers show those of the levels above as well, like 2.1 (Tiered Numbers)? Missing value if the levels differ.
- `label indent`: real | missing value — The distance from the left margin to the label, in points (Bullet indent), or missing value if the levels differ.
- `text indent`: real | missing value — The distance from the label to the text (Text indent), as a percentage of the size of the text, so that the list suits text of any size: 100 makes it 12 points for 12-point text. The inspector shows it in points for the selected text, or missing value if the levels differ.
- `label size`: real | missing value — The size of the label, as a percentage of the size of the text, or missing value if the levels differ.
- `label baseline shift`: real | missing value — How far the label is raised above the baseline of the first line, in points (Align); negative to lower it, or missing value if the levels differ.
- `label image`: file | missing value — The picture of an image bullet, as a copy in a temporary folder, or missing value if there is none or the levels differ. Set it to an image file.

### list level
One of the nine levels of a list style: how paragraphs of that indent level are labelled and indented, as the Bullets & Lists inspector sets them.
- `properties` (r): record — All of the level's properties.
- `label type`: list label kind — The kind of label (Bullets & Lists in the Format inspector).
- `text label string`: text — The characters of a text bullet.
- `number label style`: list number format | missing value — The format of the numbers of a numbered level. Missing value too for a format of another script, such as Chinese numerals.
- `number label tiered`: boolean — Do the numbers show those of the levels above as well, like 2.1 (Tiered Numbers)?
- `label indent`: real — The distance from the left margin to the label, in points (Bullet indent).
- `text indent`: real — The distance from the label to the text (Text indent), as a percentage of the size of the text, so that the list suits text of any size: 100 makes it 12 points for 12-point text. The inspector shows it in points for the selected text.
- `label size`: real — The size of the label, as a percentage of the size of the text.
- `label baseline shift`: real — How far the label is raised above the baseline of the first line, in points (Align); negative to lower it.
- `label image`: file | missing value — The picture of an image bullet, as a copy in a temporary folder, or missing value if there is none. Set it to an image file.

### comment
A comment on some text, or on an item (in Numbers, the comments of cells are their comment property). Make one at the text or item it is about: make new comment at word 3 of body text of document 1 with properties {text:"…"}. Text has one comment at most, and so has an item. Highlighted text is a comment without words. Deleting a comment leaves its text or item.
- `text`: text — The words of the comment.
- `author`: text — The name of the person who made the comment. It can be given when making a comment, and not changed afterwards.
- `creation date` (r): date — When the comment was made.
- `highlighted text` (r): rich text | missing value — The text that the comment is about; missing value for a comment on an item.
- `properties` (r): record — All of the comment's properties.

### highlight rule
A rule of conditional highlighting: cells that meet its condition take its style. The rules of a range are those of its cells (where the cells have different ones, all of them, as Combine Rules puts them together); making, changing or deleting one gives every cell of the range the rules that result, in one step. The first rule a cell meets gives it its style. Make one with its condition and the values it compares with: make new highlight rule at end of highlight rules of range "B2:B9" of table 1 with properties {condition: number greater than, value: 100, highlight style: green fill}. Without a style it gets the one the inspector gives a new rule of its kind; giving bold, a color and the like makes a custom style.
- `properties`: record — All of the rule's properties. Setting several at once changes the rule in one step, so that a condition and its values can change together.
- `condition`: condition kind — The test that cells must meet. Changing it keeps the values if they suit the new test.
- `value`: any — What the condition compares with: a number, text, a date, a duration (a number of seconds), or a number of days, weeks, … from today, by the kind of condition; or a cell, whose value it compares with (from each cell of the range, the cell that far from it). A cell named with $, as in a formula, keeps its column, its row or both, as Preserve Column and Preserve Row of the inspector keep them: with cell "$H$2" every cell of the range compares with H2; the value reads back with the $. missing value for a condition without a value.
- `second value`: any — The other end of a condition's range of values (between), or missing value.
- `unit`: condition unit | missing value — What the value counts: calendar days, weeks, months, quarters or years for a date from today (and for date in this, next and last), ranked values or percent for in top and in bottom; missing value for other conditions.
- `ago`: boolean — Is a date that is a number of days, weeks, … from today counted back from today (“3 days ago”) rather than forward?
- `highlight style`: highlight style kind — The style that cells meeting the condition take: one of the inspector's, or custom.
- `bold`: boolean — Is the text of cells meeting the condition bold?
- `italic`: boolean — Is the text of cells meeting the condition italic?
- `underline type`: underline kind — How the text of cells meeting the condition is underlined.
- `strikethrough type`: strikethrough kind — How the text of cells meeting the condition is struck through.
- `text color`: color | missing value — The color of the text of cells meeting the condition, or missing value to leave it as it is.
- `background color`: color | missing value — The fill of cells meeting the condition, or missing value to leave it as it is.

### custom format
One of the document's custom formats, as Create Custom Format in the Data Format menu makes them (or as a spreadsheet brings them in): a format for numbers, with rules for the numbers that meet a condition; for dates and times; or for text. Make one with its format code: make new custom format at document 1 with properties {name:"Weight", format code:"0.0 \"kg\""}. Give it to cells, or to the labels of a chart, by setting their custom format name. Changing its name or format code changes what is in it; deleting it gives what was in it the plain format of its kind.
- `properties` (r): record — All of its properties.
- `name`: text — Its name, as the Data Format menu shows it. A new one without a name gets the one the Custom Format sheet would suggest.
- `format` (r): NMCT | any — What it formats: number (numbers), date and time, or text.
- `format code`: text — What it shows, as a format code of spreadsheets. For numbers: 0 for a digit, # for a digit shown only when needed, ? for a digit or a space, a comma for thousands separators (and, after the digits, for each thousand to divide by), a point for the decimals, % for percent, E+00 for scientific notation, # ?/? for a fraction, [$€-407] or [$EUR] for a currency symbol, and text in quotes. Sections separated by semicolons are rules: each but the last begins with a condition such as [>=1000] (=, <, <=, >, >=) and formats the numbers that meet it, the last formats the others; as in spreadsheets, sections without a condition stand for positive numbers and zero; negative numbers; zero. For dates and times: yyyy, yy, m, mm, mmm, mmmm, d, dd, ddd, dddd, h, hh, m, mm, s, ss and AM/PM, with text in quotes. For text: @ for the cell's text, with text in quotes around it, as "Name: "@. Setting it redefines the custom format; it keeps its kind.

### merged range (inherits range)
A range of merged cells: an element of a table, from the top row down and from left to right in a row. Merged ranges are ranges, and are given back as ranges. The merge command makes one, unmerge removes it.

### chart axis
An axis of a chart. A chart's axes are its value axis, category axis and second value axis properties.
- `properties` (r): record — All of the axis's properties.
- `title`: text — The title of the axis.
- `title showing`: boolean — Is the title of the axis shown?
- `labels showing`: boolean — Are the labels along the axis shown?
- `gridlines showing`: boolean — Are the major gridlines of the axis shown?
- `minor gridlines showing`: boolean — Are the minor gridlines of the axis shown?
- `axis line showing`: boolean — Is the line of the axis shown?
- `minimum value`: real | missing value — The value at which the axis begins, or missing value if the chart chooses it. Missing value for a category axis.
- `maximum value`: real | missing value — The value at which the axis ends, or missing value if the chart chooses it. Missing value for a category axis.
- `major steps`: integer | missing value — The number of steps the axis is divided into by its major gridlines. Missing value for a category axis.
- `minor steps`: integer | missing value — The number of steps each major step is divided into by the minor gridlines. Missing value for a category axis.
- `scale type`: axis scale | missing value — The scale of the axis. Missing value for a category axis.
- `decimal places`: integer | missing value — The number of decimal places of the labels of the axis, or missing value for as many as the values need.
- `prefix`: text — The text before each of the labels of the axis.
- `suffix`: text — The text after each of the labels of the axis.
- `thousands separator`: boolean — Do the labels of the axis have a thousands separator?
- `format`: NMCT | any | missing value — The format of the labels of the axis (the Data Format menu): automatic for the format of the chart's data, number, currency, percent, scientific, fraction, date and time, or duration; missing value for a custom format (see custom format name). Setting one of the properties below that belong to a format gives the labels that format.
- `negative style`: negative number style | missing value — How negative numbers are shown, with a minus sign or in parentheses; missing value if the labels aren't numbers, currencies or percentages.
- `currency code`: text | missing value — The three-letter code of the currency of labels with the currency format, like “USD”, or missing value.
- `accounting style`: boolean — Do labels with the currency format have the accounting style?
- `fraction accuracy`: fraction kind | missing value — How exact the fractions of labels with the fraction format are, or missing value for other labels.
- `date format`: text | missing value — The pattern that the dates of labels with the date and time format are shown with, like “M/d/yy”, or missing value.
- `time format`: text | missing value — The pattern that the times of labels with the date and time format are shown with, like “h:mm a”, or missing value.
- `automatic duration units`: boolean — Do labels with the duration format choose their units by their values?
- `largest duration unit`: duration unit | missing value — The largest unit that the durations of labels are shown in, or missing value if they don't have the duration format.
- `smallest duration unit`: duration unit | missing value — The smallest unit that the durations of labels are shown in, or missing value if they don't have the duration format.
- `duration style`: duration unit style | missing value — How the units of durations are labeled, or missing value if the labels don't have the duration format.
- `labels font`: chart font | missing value — The look of the labels along the axis: a chart font record.
- `title font`: chart font | missing value — The look of the title of the axis: a chart font record.
- `custom format name`: text | missing value — The name of the custom format of the labels, one of the document's custom formats (made with the Custom Format sheet); missing value if they don't have a custom format. Set it to the name of a custom format for numbers or for dates and times to give the labels that format; the prefix and suffix stay.
- `tick marks`: tick mark placement — The tick marks of the axis: no tick marks, inside, centered or outside.
- `minor tick marks showing`: boolean — Are there tick marks at the minor steps too (when the axis has tick marks)?
- `label angle`: real — The angle of the labels, in degrees from 0 to 360: 0 is horizontal, 45 left diagonal, 90 left vertical, 270 right vertical, 315 right diagonal.
- `label interval`: integer | missing value — Which labels a category axis shows: 1 for all of them, n for every nth one (from 2 to 50), missing value for as many as fit. Missing value for a value axis.
- `last label showing`: boolean | missing value — Does a category axis show the label of the last category, whatever the label interval? Missing value for a value axis.
- `plotted to edges`: boolean | missing value — Are the series of a line or area chart drawn out to the edges of the category axis? Missing value for a value axis.
- `series names showing`: boolean | missing value — Does the category axis of a column or bar chart show the names of the series beside their bars? Missing value for a value axis.
- `minimum label showing`: boolean | missing value — Does a value axis label its minimum value? Missing value for a category axis.
- `decades`: integer | missing value — How many decades a value axis with a logarithmic scale shows, from 1 to 10; missing value for a category axis.
- `label location`: axis label location | missing value — Where a 3D chart puts the labels of its value axis: automatic, left or right (top or bottom in a 3D bar chart); missing value for other axes.
- `gridline color`: color | missing value — The color of the major gridlines, or missing value if they have no stroke; missing value takes them away.
- `gridline width`: real — The width of the major gridlines, in points.
- `gridline stroke type`: stroke kind — The kind of line of the major gridlines.
- `minor gridline color`: color | missing value — The color of the minor gridlines, or missing value if they have no stroke; missing value takes them away.
- `minor gridline width`: real — The width of the minor gridlines, in points.
- `minor gridline stroke type`: stroke kind — The kind of line of the minor gridlines.

### series
A series of a chart: a row or a column of its data, as the chart's group by says. In a pie chart each series is a wedge. To add one: make new series at end of series of a chart with properties {…}; in Numbers give the cells it is to show (values reference, and for a scatter or bubble chart x values reference and size values reference, unless the x values are shared); a chart with data of its own gets a row or column for it, with its name and values if given. Delete a series to take it out of its chart (its row or column of data, or in Numbers its cells); a chart keeps one at least.
- `properties` (r): record — All of the series's properties.
- `name`: text — The name of the series. In Numbers, a name that is set is the chart's own, and no longer that of a cell.
- `index` (r): integer — The index of the series in its chart.
- `values`: any — The values of the series: a list of numbers, dates or missing value. (The y values of a scatter or bubble series. A pie chart shows the first value of each series; an interactive chart has one value for the set of data it is showing.) A chart with data of its own takes new values for the series, as many as it has categories at most; in Numbers set the values reference instead.
- `x values`: any — The x values of a scatter or bubble series; missing value for other series. Settable as values is.
- `size values`: any — The sizes of the bubbles of a bubble series; missing value for other series. Settable as values is.
- `name reference`: cell | missing value — In Numbers, the cell of a table that the series takes its name from; missing value if the name is the chart's own. Set it to missing value to make the name the chart's own.
- `values reference`: range | range list | missing value — In Numbers, the cells that the series takes its values from: a range of a table (range "B2:B5" of table 1 of sheet 1 of document 1), or a list of ranges if they are apart. Set it to have the series show other cells; a column or row of a table, or all the body cells of one, makes the series follow the table as it grows. Missing value for a chart that has data of its own.
- `x values reference`: range | range list | missing value — In Numbers, the cells that a scatter or bubble series takes its x values from (the same for every series of a chart with shared x values); missing value for other series.
- `size values reference`: range | range list | missing value — In Numbers, the cells that a bubble series takes its sizes from; missing value for other series.
- `series type`: chart kind — How the series is drawn: the type of its chart, except in a mixed chart or two axis chart, where each series is a column chart, line chart or area chart of its own and can be set to another of those.
- `on second value axis`: boolean — Is the series plotted against the second value axis of a two axis chart?
- `fill color`: color | missing value — The color the series (its bars, area, wedge or bubbles) is filled with, or missing value if it has no fill or is filled with a gradient, an image or a texture. (The data symbols of a series have a symbol fill.)
- `background fill type`: item fill options | missing value — The kind of fill the series has; missing value for a texture (see texture). Setting it gives the series the fill of that kind that the Fill menu of the Series pane gives, from the theme. Only a 2D column, bar, area, pie or bubble series can have a gradient.
- `texture`: text | integer | missing value — The set of textures of Chart Colors that the series’ texture is from, by name, or missing value if the series isn’t filled with a texture. Setting it fills the series with a texture of that set, as the Textures tab of the popover of the Fill pane does, for a 2D series as well as a 3D one: the one at the index of its texture, or for a series without one at its own index, as the Texture Fill menu item does. A set can also be given by its index among the textures, from 1.
- `texture index`: integer | missing value — The index of the series' texture in its set, from 1, or missing value if the series isn't filled with a texture. Setting it fills the series with that texture of its set, or for a series without a texture of the set the chart's style offers.
- `opacity`: integer — The opacity of the series, in percent. (The Format inspector has no control for it; Format > Paste Style gives a series the opacity of a shape.)
- `start color`: color | missing value — The first color of the gradient the series is filled with, or missing value if it has none. Setting it fills the series with a gradient.
- `end color`: color | missing value — The last color of the gradient the series is filled with, or missing value if it has none. Setting it fills the series with a gradient.
- `color angle`: real | missing value — The angle of the gradient the series is filled with, in degrees from 0 to 360, or missing value if it has none. Setting it fills the series with a gradient.
- `gradient stops`: color stop list | missing value — The colors of the gradient the series is filled with, from the start, or missing value if it has none. Setting it to two or more color stops fills the series with an advanced gradient.
- `gradient type`: gradient kind | missing value — Whether the gradient the series is filled with is linear or radial, or missing value if it has none. Setting it fills the series with an advanced gradient.
- `fill image`: file | missing value — The image the series is filled with, as a file, or missing value if it has none. Set it to an image file, which is scaled to fill (or, in place of an image, is shown as that one was), or to missing value to take the image away.
- `image fill type`: image fill type | missing value — How the image the series is filled with fills it, or missing value if it has none.
- `image scale`: integer | missing value — The size the image the series is filled with is shown at, in percent of its own, from 10 to 200; missing value unless its image fill type is original or tile, the two that have one.
- `image tint color`: color | missing value — The color the image the series is filled with is tinted with (an advanced image fill), or missing value if it has no tint. Set it to missing value to take the tint away.
- `image tint opacity`: integer | missing value — The opacity of the tint of the image the series is filled with, in percent, or missing value if it has no tint.
- `stroke color`: color | missing value — The color of the stroke of the series (the outline of its bars, area, wedge or symbols; the line of a line series), or missing value if it has no stroke; missing value takes the stroke away.
- `stroke width`: real — The width of the stroke of the series, in points; 0 if it has no stroke.
- `stroke type`: stroke kind — The kind of line of the stroke of the series: solid, short dash, medium dash, long dash, round dash, or no stroke.
- `value labels showing`: boolean — Are the values of the series shown as labels in the chart?
- `value labels font`: chart font | missing value — The look of the value labels: a chart font record.
- `value label position`: label position kind | missing value — Where the value labels are (the Location menu); missing value for a series whose labels can't be placed. Each kind of series has some of the positions only.
- `value labels axis`: label axis kind | missing value — Which values the value labels of a scatter or bubble series show: x axis, y axis, x and y axes (scatter) or size axis (bubble); missing value for other series.
- `value labels in front`: boolean | missing value — Are the value labels of a bubble chart drawn in front of all the bubbles? Missing value for other charts.
- `name showing`: boolean | missing value — Is the name of the series shown beside its wedge, points or bubbles (Format > Chart > Show Series Names)? Missing value for a series of a chart other than a pie, scatter or bubble chart; the names of other series are shown by their category axis (series names showing).
- `custom format name`: text | missing value — The name of the custom format of the value labels, one of the document's custom formats (made with the Custom Format sheet); missing value if they don't have a custom format. Set it to the name of a custom format for numbers or for dates and times to give the labels that format; the prefix and suffix stay.
- `format`: NMCT | any | missing value — The format of the value labels (the Data Format menu): automatic for the format of the chart's data, number, currency, percent, scientific, fraction, date and time, or duration; missing value for a custom format (see custom format name). Setting one of the properties below that belong to a format gives the labels that format.
- `negative style`: negative number style | missing value — How negative numbers are shown, with a minus sign or in parentheses; missing value if the labels aren't numbers, currencies or percentages.
- `currency code`: text | missing value — The three-letter code of the currency of value labels with the currency format, like “USD”, or missing value.
- `accounting style`: boolean — Do value labels with the currency format have the accounting style?
- `fraction accuracy`: fraction kind | missing value — How exact the fractions of value labels with the fraction format are, or missing value for other labels.
- `date format`: text | missing value — The pattern that the dates of value labels with the date and time format are shown with, like “M/d/yy”, or missing value.
- `time format`: text | missing value — The pattern that the times of value labels with the date and time format are shown with, like “h:mm a”, or missing value.
- `automatic duration units`: boolean — Do value labels with the duration format choose their units by their values?
- `largest duration unit`: duration unit | missing value — The largest unit that the durations of value labels are shown in, or missing value if they don't have the duration format.
- `smallest duration unit`: duration unit | missing value — The smallest unit that the durations of value labels are shown in, or missing value if they don't have the duration format.
- `duration style`: duration unit style | missing value — How the units of durations are labeled, or missing value if the value labels don't have the duration format.
- `decimal places`: integer | missing value — The number of decimal places of the value labels, or missing value for as many as the values need.
- `prefix`: text — The text before each of the value labels.
- `suffix`: text — The text after each of the value labels.
- `thousands separator`: boolean — Do the value labels have a thousands separator?
- `symbol type`: chart symbol | missing value — The data symbols of a line, area or scatter series; missing value for a series that can't have any.
- `symbol size`: real | missing value — The size of the data symbols, in points; missing value if the series can't have any, or if their size follows the width of the line.
- `symbol fill` (r): chart fill | missing value — The fill of the data symbols of the series, whose properties can be set, or missing value for a series without data symbols. Setting one of its properties makes the symbols use it (their symbol fill source becomes own fill), as choosing a kind in the Fill menu does.
- `symbol fill source`: symbol fill source | missing value — Where the fill of the data symbols comes from: their own symbol fill, or the fill color or the stroke color of the series; missing value for a series without data symbols.
- `symbol stroke color`: color | missing value — The color of the line around the data symbols, or missing value if they have none; missing value takes the line away.
- `symbol stroke width`: real — The width of the line around the data symbols, in points; 0 if they have none.
- `symbol stroke type`: stroke kind | missing value — The kind of line around the data symbols; missing value for a series without data symbols.
- `bubble sizing`: bubble size kind | missing value — Whether the size values of a bubble series give the bubble area or the bubble diameter; missing value for other series.
- `negative bubbles showing`: boolean | missing value — Are the bubbles of negative size values shown? Missing value for other series than those of bubble charts.
- `connection`: series connection | missing value — The line that connects the points of a line or scatter series; missing value for other series.
- `wedge explosion`: real | missing value — How far the wedge of a pie chart is moved out from the center, as a percentage of the radius from 0 to 100; missing value for the series of other charts.
- `label distance`: real | missing value — How far from the center of a pie the value labels of the wedge are, as a percentage of the radius from 30 to 200 (Distance from Center); missing value for the series of other charts.
- `shadow`: boolean — Does the series cast a shadow? (3D and interactive charts have none.)
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360.
- `shadow blur`: real — The blur of the shadow, in points.
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from the series, in points.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).
- `trendline`: trendline kind | missing value — The trendline of the series; missing value for a series of a chart that can't have one (pie, 3D and interactive charts, among others).
- `trendline order`: integer — The order of a polynomial trendline, from 2 to 6.
- `trendline period`: integer — The number of values a moving average takes the average of, from 2 to the number of values of the series.
- `trendline equation showing`: boolean — Is the equation of the trendline shown?
- `trendline r squared showing`: boolean — Is the R² value of the trendline shown?
- `trendline name`: text | missing value — The name of the trendline in the legend, or missing value if it is named after the series.
- `trendline name showing`: boolean — Is the trendline in the legend?
- `trendline equation font`: chart font | missing value — The look of the equation of the trendline: a chart font record.
- `trendline r squared font`: chart font | missing value — The look of the R² value of the trendline: a chart font record.
- `trendline color`: color | missing value — The color of the trendline, or missing value if it has no stroke; missing value takes the stroke away.
- `trendline width`: real — The width of the trendline, in points; 0 if it has no stroke.
- `trendline stroke type`: stroke kind — The kind of line of the trendline.
- `error bars`: error bar setting | missing value — The error bars of the values of the series; missing value for a series of a chart that can't have any.
- `error bar kind`: error bar kind | missing value — What the length of the error bars is; missing value for a series of a chart that can't have any.
- `error bar fixed value`: real — The length of error bars of the fixed value kind.
- `error bar percentage`: real — The length of error bars of the percentage kind, as a percentage of each value.
- `error bar deviations`: real — The number of standard deviations that error bars of the standard deviation kind are long.
- `positive errors reference`: range | range list | missing value — In Numbers, the cells that error bars of the custom values kind take the lengths of their positive bars from, one for each value; missing value if there are none, and outside Numbers.
- `negative errors reference`: range | range list | missing value — The same, for the negative bars.
- `error bar color`: color | missing value — The color of the error bars, or missing value if they have no stroke; missing value takes the stroke away.
- `error bar width`: real — The width of the lines of the error bars, in points; 0 if they have no stroke.
- `error bar stroke type`: stroke kind — The kind of line of the error bars.
- `x error bars`: error bar setting | missing value — The error bars of the x values of a scatter or bubble series; missing value for other series. The x error bar properties are those of the error bars, for these.
- `x error bar kind`: error bar kind | missing value — What the length of the x error bars is; missing value for other series than scatter and bubble ones.
- `x error bar fixed value`: real — The length of x error bars of the fixed value kind.
- `x error bar percentage`: real — The length of x error bars of the percentage kind, as a percentage of each x value.
- `x error bar deviations`: real — The number of standard deviations that x error bars of the standard deviation kind are long.
- `x positive errors reference`: range | range list | missing value — In Numbers, the cells that x error bars of the custom values kind take the lengths of their positive bars from.
- `x negative errors reference`: range | range list | missing value — The same, for the negative bars.
- `x error bar color`: color | missing value — The color of the x error bars, or missing value if they have no stroke; missing value takes the stroke away.
- `x error bar width`: real — The width of the lines of the x error bars, in points.
- `x error bar stroke type`: stroke kind — The kind of line of the x error bars.
- `trendline shadow`: chart shadow | missing value — The shadow of the trendline: a chart shadow record, or missing value for none (and for a series of a chart that can't have trendlines).
- `error bar shadow`: chart shadow | missing value — The shadow of the error bars: a chart shadow record, or missing value for none (and for a series of a chart that can't have error bars).

### chart fill
The fill of a part of a chart that is no object of its own: the plot area fill or the legend fill of a chart, or the symbol fill of a series. It has the fill properties of a series or of a range of cells; set them to change the fill: set gradient stops of plot area fill of chart 1 to {{color:{65535, 65535, 65535}, location:0}, {color:{0, 0, 65535}, location:100}}.
- `properties` (r): record — All of the fill's properties.
- `fill color`: color | missing value — The color the part is filled with, or missing value if it has no fill or is filled with a gradient or an image. Set it to missing value to take the fill away.
- `background fill type`: item fill options — The kind of fill the part has. Setting it gives the part the fill of that kind that the Fill menu of the inspector gives: from the theme, or for the plot area white, or white to black.
- `start color`: color | missing value — The first color of the gradient the part is filled with, or missing value if it has none. Setting it fills the part with a gradient.
- `end color`: color | missing value — The last color of the gradient the part is filled with, or missing value if it has none. Setting it fills the part with a gradient.
- `color angle`: real | missing value — The angle of the gradient the part is filled with, in degrees from 0 to 360, or missing value if it has none. Setting it fills the part with a gradient.
- `gradient stops`: color stop list | missing value — The colors of the gradient the part is filled with, from the start, or missing value if it has none. Setting it to two or more color stops fills the part with an advanced gradient.
- `gradient type`: gradient kind | missing value — Whether the gradient the part is filled with is linear or radial, or missing value if it has none. Setting it fills the part with an advanced gradient.
- `fill image`: file | missing value — The image the part is filled with, as a file, or missing value if it has none. Set it to an image file, which is scaled to fill (or, in place of an image, is shown as that one was), or to missing value to take the image away.
- `image fill type`: image fill type | missing value — How the image the part is filled with fills it, or missing value if it has none.
- `image scale`: integer | missing value — The size the image the part is filled with is shown at, in percent of its own, from 10 to 200; missing value unless its image fill type is original or tile, the two that have one.
- `image tint color`: color | missing value — The color the image the part is filled with is tinted with (an advanced image fill), or missing value if it has no tint. Set it to missing value to take the tint away.
- `image tint opacity`: integer | missing value — The opacity of the tint of the image the part is filled with, in percent, or missing value if it has no tint.

### page break (inherits rich text)
A page break in text. Make one at a place in text; in the text it is the character with id 5, and is deleted like any other.

### column break (inherits rich text)
A column break in text. Make one at a place in text; in the text it is the character with id 12.

### page number (inherits rich text)
A field in text that shows the number of the page it is on. Make one at a place in text, usually in a header or footer. The page numbers of some text are its elements; as text each is a single character.

### page count (inherits rich text)
A field in text that shows the number of pages in the document. Make one at a place in text, usually in a header or footer. The page counts of some text are its elements; as text each is a single character.

### date field (inherits rich text)
A date and time field in text (Insert ▸ Date & Time): the date it shows, in one of the formats of its menu. As text it is the date as shown. Make one at a place in text; as with the Insert menu it shows today’s date, in full, unless the date or format are given, and keeps the date it was given.
- `date`: date — The date and time of the field (Set Date). Set it to the current date for Set to Today.
- `format`: date format kind | missing value — How the field shows the date (Choose Date Format), or missing value for a format of its own, as a field from a Word document can have.

### placeholder text (inherits rich text)
Placeholder text (Format ▸ Advanced ▸ Define as Placeholder Text), as a template has: text that a click selects whole, for typing over. The placeholder texts of some text are those that start in it, each whole; deleting one deletes its text. Setting one replaces it, as typing over it does: set placeholder text 1 of body text of document 1 to "…" (or its contents). The new text looks as the placeholder did, and is not placeholder text. Set the placeholder of some text to make it placeholder text, or to stop it being that.

### change
A change to text made while the document's changes were being tracked.
- responds to: accept, reject
- `kind` (r): change kind — Whether text was added or removed.
- `author` (r): text — The name of the person who made the change.
- `creation date` (r): date — When the change was made.
- `changed text` (r): rich text — The text that was added or removed.
- `properties` (r): record — All of the change's properties.

### footnote (inherits rich text)
A footnote, or an endnote if that is what the document has (its footnote type): its text. Its character offset is the place of its mark in the body text. Make one at a place in the body text, with the text of the note as data.

### table of contents
A table of contents in the body text: the headings of the document with the numbers of their pages, kept up to date by Pages. Make one at a place in the body text (make new table of contents at before paragraph 1 of body text of document 1); as with Insert ▸ Table of Contents ▸ Document, a page break follows it. In the text it is one character; deleting it leaves the page break.
- elements: entry style
- `character offset` (r): integer — The position in the body text where the table of contents is, counting from 1.
- `entries` (r): text list — The headings that the table of contents lists, in order, without their page numbers.
- `scope`: table of contents scope — The part of the document whose headings it lists (the Range of the Table of Contents inspector). A new table of contents lists the entire document.
- `included styles`: paragraph style list | text list — The paragraph styles whose paragraphs it lists: the styles ticked in the inspector. Set it to a list of paragraph styles or of their names. A new table of contents lists the styles of the document’s template (the Title and Heading styles); give the ones to list when making it.
- `showing page numbers`: boolean | missing value — Do its entries have page numbers (the inspector’s #’s column)? Setting it sets it for every style listed; missing value if some show them and some don’t. To set it for one style, set that of its entry style.
- `properties` (r): record — All of the table of contents’s properties.

### entry style (inherits paragraph style)
How a table of contents formats the entries of one of the paragraph styles it lists: the format of those entries, which selecting them and using the Format inspector changes. Its name is that of the paragraph style; its left indent is how far in the entries are. There is one for each of the table’s paragraph styles; changing one changes that table alone.
- `paragraph style` (r): paragraph style — The paragraph style whose paragraphs these entries list.
- `showing page numbers`: boolean — Do these entries have page numbers?

### section master (inherits iWork container)
What Arrange ▸ Section Masters ▸ Move Object to Section Master puts an item on: its items are drawn on every page of the section that shows the master, behind the text. A section has one master in use, unless its first page, or its left and right pages, are different (which Pages 5 doesn’t set, but a document from Pages ’09 or Word can have). The positions of its items are their positions on the page. Make an item at the master (make new shape at section master 1 of section 1); move an item of a page to it (move shape 1 of page 1 to section master 1 of section 1), and back to a page (move shape 1 of section master 1 of section 1 to page 1). An item moved to a page is a copy, which the move answers.
- `properties` (r): record — All of the master's properties.
- `shown on` (r): section master pages — The pages of the section that show the master.

## Record types

### print settings
- `copies`: integer — the number of copies of a document to be printed
- `collating`: boolean — Should printed copies be collated?
- `starting page`: integer — the first page of the document to be printed
- `ending page`: integer — the last page of the document to be printed
- `pages across`: integer — number of logical pages laid across a physical page
- `pages down`: integer — number of logical pages laid out down a physical page
- `requested print time`: date — the time at which the desktop printer should print the document
- `error handling`: printing error handling — how errors are handled
- `fax number`: text — for fax number
- `target printer`: text — for target printer

### export options
- `image quality`: image quality — The quality of the images of a PDF, as the Export panel offers it: Good, Better or Best. Without, they are as they are in the document (Best); the panel starts at Good.
- `title`: text — The title of an ePub book. Without, the document’s name, as the Export panel starts with.
- `author`: text — The author of an ePub book. Without, the full name of the user, as the Export panel starts with.
- `genre`: text — The primary category of an ePub book: one of those the Export panel offers (“Fiction & Literature”) or any other. Without, none.
- `language`: text — The language of an ePub book: its name, as the Export panel lists it (“French”), or its ISO 639 code (“fr”). Without, the language of the user.
- `cover`: boolean — Is the first page of the document the cover image of an ePub book, as Use the first page as the book cover image of the Export panel makes it? The page is then left out of the book’s text. Without, false.
- `password`: text — A password that the exported file asks for before it opens, as Require password to open of the Export panel gives one.
- `password hint`: text — A hint to the password.

### tab stop info
- `position`: real — The distance of the tab stop from the left edge of the text, in points.
- `alignment`: tab alignment — What is lined up at the tab stop. Left, if it isn’t given.
- `leader`: text — The characters that fill the space before the tab stop, like “.” for a dotted line. A tab stop without a leader has no such property.

### color stop
- `color`: color — The color of the stop.
- `location`: real — Where the stop is, as a percentage of the way along the gradient, from 0 to 100. Give every stop a location, or none of them to spread them evenly.
- `midpoint`: real — Where the color is halfway to that of the next stop, as a percentage of the way to it, from 0 to 100; 50 if not given.
- `opacity`: integer — The opacity of the color, in percent; 100 if not given.

### border
- `stroke color`: color | missing value — The color of the line. When setting a border, missing value takes the line away, as missing value for the border does.
- `stroke width`: real — The width of the line, in points.
- `stroke type`: stroke kind — The kind of line.

### chart shadow
- `shadow angle`: real — The direction in which the shadow is cast, in degrees from 0 to 360.
- `shadow blur`: real — The blur of the shadow, in points.
- `shadow color`: color — The color of the shadow.
- `shadow offset`: real — The distance of the shadow from what casts it, in points.
- `shadow opacity`: real — The opacity of the shadow, from 0 (transparent) to 100 (opaque).

### chart font
- `font name`: text — The PostScript name of the font, like “Helvetica-Bold”.
- `font size`: real — The size of the text, in points.
- `text color`: color — The color of the text.
- `bold`: boolean — Is the text bold?
- `italic`: boolean — Is the text italic?
- `underline type`: underline kind — How the text is underlined.
- `strikethrough type`: strikethrough kind — How the text is struck through.
- `character background color`: color | missing value — The color behind the characters, or missing value for none.
- `alignment`: tAHT — How the text is aligned (the Text inspector has it for the title of a chart).
- `text shadow`: chart shadow | missing value — The shadow of the text: a chart shadow record, or missing value for none.

## Enumerations

- **save options**: `yes`, `no`, `ask`
- **printing error handling**: `standard`, `detailed`
- **saveable file format**: `Pages Format`
- **export format**: `epub`, `unformatted text`, `PDF`, `Microsoft Word`, `Pages 09`
- **tAVT**: `bottom`, `center`, `top`
- **tAHT**: `auto align`, `center`, `justify`, `left`, `right`
- **NMSD**: `ascending`, `descending`
- **NMCT**: `automatic`, `checkbox`, `currency`, `date and time`, `fraction`, `number`, `percent`, `pop up menu`, `scientific`, `slider`, `stepper`, `text`, `duration`, `rating`, `numeral system`
- **item fill options**: `no fill`, `color fill`, `gradient fill`, `advanced gradient fill`, `image fill`, `advanced image fill`
- **playback repetition method**: `none`, `loop`, `loop back and forth`
- **underline kind**: `no underline`, `single underline`, `double underline`
- **strikethrough kind**: `no strikethrough`, `single strikethrough`, `double strikethrough`
- **capitalization kind**: `normal capitalization`, `all caps`, `small caps`, `title case`
- **ligature kind**: `default ligatures`, `no ligatures`, `all ligatures`
- **tab alignment**: `left`, `center`, `right`, `decimal`
- **line spacing kind**: `relative`, `at least`, `exactly`, `inbetween`
- **paragraph border position**: `rule below`, `rule above`, `rules above and below`, `box around`
- **list label kind**: `none`, `text bullet`, `image bullet`, `numbered`
- **list number format**: `number paren zero`, `number paren one`, `number paren two`, `roman upper paren zero`, `roman upper paren one`, `roman upper paren two`, `roman lower paren zero`, `roman lower paren one`, `roman lower paren two`, `letter upper paren zero`, `letter upper paren one`, `letter upper paren two`, `letter lower paren zero`, `letter lower paren one`, `letter lower paren two`
- **author color kind**: `yellow color`, `green color`, `blue color`, `pink color`, `purple color`, `teal color`, `orange color`, `gray color`
- **stroke kind**: `no stroke`, `solid`, `short dash`, `medium dash`, `long dash`, `round dash`, `calligraphy`, `chalk`, `dry brush`, `feathered brush`, `pen`, `picture frame`
- **shadow kind**: `drop shadow`, `contact shadow`, `curved shadow`
- **connection kind**: `straight connection`, `curved connection`, `corner connection`
- **shape kind**: `plain rectangle`, `rounded rectangle`, `oval`, `triangle`, `right triangle`, `diamond`, `arrow`, `double arrow`, `quote`, `callout`, `polygon`, `star`, `custom`
- **endpoint kind**: `no endpoint`, `simple arrow`, `filled arrow`, `open arrow`, `inverted arrow`, `filled circle`, `open circle`, `filled square`, `open square`, `filled diamond`, `perpendicular line`
- **negative number style**: `minus sign`, `red text`, `parentheses`, `red parentheses`
- **fraction kind**: `up to one digit`, `up to two digits`, `up to three digits`, `halves`, `quarters`, `eighths`, `sixteenths`, `tenths`, `hundredths`
- **duration unit**: `duration weeks`, `duration days`, `duration hours`, `duration minutes`, `duration seconds`, `duration milliseconds`
- **duration unit style**: `no unit labels`, `short unit labels`, `long unit labels`
- **condition kind**: `text equal to`, `text not equal to`, `text starting with`, `text ending with`, `text containing`, `text not containing`, `number equal to`, `number not equal to`, `number greater than`, `number greater than or equal to`, `number less than`, `number less than or equal to`, `number between`, `number not between`, `number above average`, `number below average`, `number in top`, `number in bottom`, `date today`, `date yesterday`, `date tomorrow`, `date in this`, `date in next`, `date in last`, `date equal to`, `date before`, `date after`, `date between`, `duration equal to`, `duration not equal to`, `duration greater than`, `duration greater than or equal to`, `duration less than`, `duration less than or equal to`, `duration between`, `duration not between`, `duration above average`, `duration below average`, `duration in top`, `duration in bottom`, `cell blank`, `cell not blank`
- **condition unit**: `calendar days`, `calendar weeks`, `calendar months`, `calendar quarters`, `calendar years`, `ranked values`, `percent`
- **highlight style kind**: `italic text`, `bold text`, `red text`, `green text`, `blue text`, `gray text`, `red fill`, `orange fill`, `yellow fill`, `green fill`, `teal fill`, `blue fill`, `custom`
- **gradient kind**: `linear`, `radial`
- **image fill type**: `original`, `stretch`, `tile`, `scale fill`, `scale fit`
- **chart kind**: `column chart`, `stacked column chart`, `bar chart`, `stacked bar chart`, `area chart`, `stacked area chart`, `line chart`, `pie chart`, `scatter chart`, `mixed chart`, `two axis chart`, `bubble chart`, `three D column chart`, `three D stacked column chart`, `three D bar chart`, `three D stacked bar chart`, `three D area chart`, `three D stacked area chart`, `three D line chart`, `three D pie chart`, `interactive column chart`, `interactive bar chart`, `interactive scatter chart`, `interactive bubble chart`
- **chart grouping**: `chart row`, `chart column`
- **axis scale**: `linear scale`, `logarithmic scale`, `percentage scale`
- **chart symbol**: `no symbol`, `circle symbol`, `triangle symbol`, `inverted triangle symbol`, `square symbol`, `diamond symbol`, `cross symbol`, `plus symbol`
- **symbol fill source**: `own fill`, `series fill color`, `series stroke color`
- **series connection**: `no connection`, `straight connection`, `curved connection`
- **trendline kind**: `no trendline`, `linear trendline`, `logarithmic trendline`, `polynomial trendline`, `power trendline`, `exponential trendline`, `moving average`
- **error bar setting**: `no error bars`, `positive and negative`, `positive only`, `negative only`
- **error bar kind**: `fixed value`, `percentage`, `standard deviation`, `standard error`, `custom values`
- **lighting style**: `default lighting`, `glossy`, `medium center`, `medium left`, `medium right`, `soft fill`, `soft light`
- **bar shape**: `rectangle shape`, `cylinder shape`
- **tick mark placement**: `no tick marks`, `inside`, `centered`, `outside`
- **axis label location**: `automatic`, `left`, `right`, `top`, `bottom`
- **label position kind**: `center`, `inside`, `outside`, `top`, `bottom`, `left`, `right`, `top left`, `top right`, `bottom left`, `bottom right`
- **label axis kind**: `x axis`, `y axis`, `x and y axes`, `size axis`
- **bubble size kind**: `bubble area`, `bubble diameter`
- **name location kind**: `top`, `bottom`
- **chart control kind**: `slider and buttons`, `buttons only`
- **date format kind**: `full date`, `long date`, `medium date`, `short date`, `short time`, `medium time`, `long date and time`
- **change kind**: `insertion`, `deletion`
- **image quality**: `Good`, `Better`, `Best`
- **markup view kind**: `markup`, `markup without deletions`, `final`
- **footnote kind**: `page footnotes`, `document endnotes`, `section endnotes`
- **footnote format kind**: `arabic numerals`, `roman numerals`, `symbols`
- **footnote numbering kind**: `continuous`, `restart on each page`, `restart on each section`
- **page number format kind**: `decimal page numbers`, `upper roman page numbers`, `lower roman page numbers`, `upper letter page numbers`, `lower letter page numbers`
- **table of contents scope**: `entire document`, `this section`, `until next table of contents`
- **placement kind**: `fixed`, `moving`, `inline`
- **wrap kind**: `automatic wrap`, `wrap around`, `wrap above and below`, `no wrap`
- **text fit kind**: `box fit`, `outline fit`
- **section master pages**: `all pages`, `first page`, `left pages`, `right pages`

