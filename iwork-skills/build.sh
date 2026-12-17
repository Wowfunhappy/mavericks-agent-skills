#!/bin/bash
# Assembles the three skills (pages, keynote, numbers) in the repository's
# top-level pages/, keynote/ and numbers/ folders and, with
# "install", copies them into ~/.claude/skills/.
#
# Each skill is self-contained: its own SKILL.md and reader, a copy of the
# shared scripts, and a reference of its app's dictionary generated from the
# script library that the iWorkScripting plugin's build made (in
# /Library/Script Libraries, or in the plugin's build folder if IWORKSCRIPTING
# points at the plugin's source folder).
set -e
cd "$(dirname "$0")"
ROOT=..

PLUGIN="${IWORKSCRIPTING:-$HOME/Desktop/mip-plugins/iWorkScripting}"

for SKILL in pages keynote numbers; do
    rm -rf "$ROOT/$SKILL"
    case $SKILL in
        pages) APP=Pages ;;
        keynote) APP=Keynote ;;
        numbers) APP=Numbers ;;
    esac
    OUT="$ROOT/$SKILL"
    mkdir -p "$OUT/scripts" "$OUT/references"
    cp "$SKILL/SKILL.md" "$OUT/SKILL.md"
    cp common/iwork.py common/changes.py common/run.py common/render.py common/convert.py common/replace.py "$OUT/scripts/"
    cp "$SKILL"/*.py "$OUT/scripts/"
    # References written by hand, next to the generated dictionary.
    if [ -d "$SKILL/references" ]; then
        cp "$SKILL"/references/*.md "$OUT/references/"
    fi
    # The shared scripts default to this skill's app.
    sed -i '' "s/^APP = None.*/APP = '$APP'/" "$OUT/scripts/run.py" "$OUT/scripts/render.py"
    chmod +x "$OUT/scripts/"*.py

    SDEF="/Library/Script Libraries/$APP Scripting.scptd/Contents/Resources/$APP Scripting.sdef"
    if [ -f "$PLUGIN/build/$APP Scripting.scptd/Contents/Resources/$APP Scripting.sdef" ]; then
        SDEF="$PLUGIN/build/$APP Scripting.scptd/Contents/Resources/$APP Scripting.sdef"
    fi
    if [ ! -f "$SDEF" ]; then
        echo "No dictionary for $APP: build the iWorkScripting plugin first." >&2
        exit 1
    fi
    python tools/gen_dictionary.py "$SDEF" > "$OUT/references/dictionary.md"
done
echo "Built pages keynote numbers"

if [ "$1" = "install" ]; then
    mkdir -p "$HOME/.claude/skills"
    for SKILL in pages keynote numbers; do
        rm -rf "$HOME/.claude/skills/$SKILL"
        cp -R "$ROOT/$SKILL" "$HOME/.claude/skills/$SKILL"
    done
    echo "Installed in ~/.claude/skills"
fi
