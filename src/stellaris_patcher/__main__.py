"""Stellaris Patcher's command line.

python3 -m stellaris_patcher cold-steel-mix                  # show what it would write
python3 -m stellaris_patcher cold-steel-mix --write          # write the mod and link it
python3 -m stellaris_patcher cold-steel-mix --write --add-to-playset [--cold-steel-closed]
python3 -m stellaris_patcher check-update [--notes]           # after an update: what changed
python3 -m stellaris_patcher check-update --accept <folder>   # once read: the new baseline
"""

import argparse
import sys
from datetime import date, datetime
from pathlib import Path

from stellaris_patcher.coldsteel import files as cold_steel
from stellaris_patcher.coldsteel.records import Playset, PlaysetFile
from stellaris_patcher.paradox import processes, workshop
from stellaris_patcher.paradox.descriptor import Descriptor
from stellaris_patcher.paradox.game import DEFAULT_STEAM_DIRS, Game, find_game
from stellaris_patcher.patchmod import cold_steel_mix
from stellaris_patcher.patchmod.layers import Layers
from stellaris_patcher.patchmod.write import (
    THUMBNAIL,
    check_files,
    mods_dir,
    supported_version,
    thumbnail,
    with_mod_last,
    write_mod,
)
from stellaris_patcher.store.paths import cache_dir, shown
from stellaris_patcher.update import check, notes, snapshot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="stellaris_patcher")
    commands = parser.add_subparsers(dest="command", required=True)
    mix = commands.add_parser("cold-steel-mix", help=f"build the {cold_steel_mix.NAME}")
    mix.add_argument("--write", action="store_true", help="write the mod and link it into mod/")
    mix.add_argument(
        "--add-to-playset",
        action="store_true",
        help=f"also put it last in Cold Steel's {cold_steel_mix.PLAYSET} playset",
    )
    mix.add_argument(
        "--cold-steel-closed",
        action="store_true",
        help="the user says Cold Steel is closed (needed in the container)",
    )
    update = commands.add_parser(
        "check-update", help="after a game or mod update: what changed, and what it may break"
    )
    update.add_argument("--notes", action="store_true", help="also fetch Steam's patch notes")
    update.add_argument(
        "--accept",
        type=Path,
        metavar="FOLDER",
        help="accept the check in this folder, once read, as the baseline for the next one. "
        "Refused if the game or a mod changed since",
    )
    update.add_argument("--out", type=Path, help="the folder for the check (default: in ~/.cache)")
    args = parser.parse_args(argv)
    if args.command == "check-update":
        if args.accept is not None:
            if args.notes or args.out:
                parser.error("--accept takes a check already made: no --notes or --out")
            return _accept(args.accept.expanduser())
        return _check_update(args.notes, args.out)
    return _cold_steel_mix(args.write, args.add_to_playset, args.cold_steel_closed)


def _playset() -> tuple[Game, PlaysetFile, Playset] | None:
    game = find_game(DEFAULT_STEAM_DIRS)
    book = cold_steel.load_playsets()
    found = [p for p in book.playsets if p.name == cold_steel_mix.PLAYSET] if book else []
    if book is None or len(found) != 1:
        print(f"Cold Steel has {len(found)} playsets called {cold_steel_mix.PLAYSET}, not 1.")
        return None
    return game, book, found[0]


def _accept(folder: Path) -> int:
    """Makes the check in `folder` the baseline. Only what that check showed
    counts as reviewed, so it's refused once the game or a mod has changed."""
    seen = check.load_seen(folder)
    if seen is None:
        print(f"{shown(folder)} has no check to accept. Run check-update, and read it first.")
        return 1
    found = _playset()
    if found is None:
        return 1
    game, _, playset = found
    layers = Layers.for_playset(playset, game, skip=cold_steel_mix.own_keys(game))
    try:
        saved = snapshot.accept(layers, game, playset.name, seen.known, seen.layers)
    except snapshot.ChangedError as changed:
        print(f"Not accepted. Changed since that check: {changed}.")
        print("Run check-update again, and read what's new.")
        return 1
    print(f"Baseline saved: {len(saved.layers)} layers, game {saved.game_version}.")
    print(f"{len(saved.known)} findings marked as reviewed.")
    print(f"In {shown(snapshot.snapshots_dir())}. The next check compares with it.")
    return 0


def _check_update(fetch_notes: bool, out: Path | None) -> int:
    """Reads only, except our kept notes (--notes) and the check folder."""
    found = _playset()
    if found is None:
        return 1
    game, _, playset = found
    layers = Layers.for_playset(playset, game, skip=cold_steel_mix.own_keys(game))
    base = snapshot.load_baseline()
    if base is not None and base.playset != playset.name:
        print(f"The baseline is for {base.playset}, not {playset.name}. Ignoring it.")
        base = None
    if fetch_notes:
        _archive_notes()
    record = cold_steel.build_record(playset.id)
    updated = workshop.update_times(game)
    kept = notes.load_archive()
    patch = mods_dir() / cold_steel_mix.FOLDER
    fixes = cold_steel_mix.plan(layers)
    report = check.check(layers, game, base, fixes, record, updated, kept, patch)
    folder = out or cache_dir() / "checks" / datetime.now().strftime("%Y-%m-%d_%H%M")
    written = check.write(report, folder)
    print(check.render(report).split("\n## ", 1)[0].rstrip())
    print(f"\nThe whole check: {shown(written)}")
    if base is None:
        print("No baseline yet.")
    print(f"Once it's read: check-update --accept {shown(folder)}")
    return 0


def _archive_notes() -> None:
    """Fetches Steam's announcements and keeps the new ones. Steam lists only
    the newest, so the archive is what keeps a release's notes for mods that
    haven't caught up with it."""
    try:
        found = notes.fetch(count=40)
    except notes.NotesError as why:
        print(why)
        return
    new = notes.archive(found)
    print(f"Patch notes: {new} new of {len(found)} fetched, kept in {shown(notes.notes_dir())}")


def _cold_steel_mix(write: bool, add: bool, closed: bool) -> int:
    found = _playset()
    if found is None:
        return 1
    game, book, playset = found

    layers = Layers.for_playset(playset, game, skip=cold_steel_mix.own_keys(game))
    files: dict[str, bytes] = {}
    outcomes = cold_steel_mix.plan(layers)
    for outcome in outcomes:
        mark = "BROKEN" if outcome.broken else "left out" if outcome.left_out else "ok"
        print(f"{outcome.number}. {outcome.title}: {mark}")
        for line in (outcome.left_out, *outcome.notes):
            if line:
                print(f"     {line}")
        files.update(outcome.files)
    broken = [str(o.number) for o in outcomes if o.broken]
    if broken:
        print(f"\nBroken, and left out: fix {', '.join(broken)}. The code needs mending.")
    if problems := check_files(files):
        print("\nNot written. These files wouldn't load:", *problems, sep="\n  ")
        return 1
    if not write:
        print(f"\n{len(files)} files. Nothing written: pass --write.")
        return 1 if broken else 0

    if processes.running(processes.GAME | processes.LAUNCHER):
        print("\nClose the game and the Paradox launcher, then try again.")
        return 1
    order = [layer.key for layer in layers.layers]
    names = {k: layers.name(k) for k in cold_steel_mix.patched_mods(outcomes, order)}
    descriptor = Descriptor(
        name=cold_steel_mix.NAME,
        version=date.today().strftime("%Y.%m.%d"),
        supported_version=supported_version(game.version),
        tags=("Fixes", "Graphics"),
        picture=THUMBNAIL,
        dependencies=tuple(names.values()),
    )
    files[THUMBNAIL] = thumbnail()
    folder = write_mod(files, cold_steel_mix.FOLDER, cold_steel_mix.LINK, descriptor, game)
    print(f"\nWrote {len(files)} files to {shown(folder)}, linked as mod/{cold_steel_mix.LINK}.")
    text = cold_steel_mix.workshop_description(outcomes, names, game.version)
    about = folder.with_name(f"{cold_steel_mix.FOLDER}.workshop.txt")
    about.write_text(text, "utf-8")
    print(f"Workshop description: {shown(about)}")

    uploaded = cold_steel_mix.workshop_key(game)
    if add and uploaded in {e.key for e in playset.entries}:
        print(f"{playset.name} has the Workshop copy, {uploaded}. Left it as it is.")
    elif add:
        new = with_mod_last(book, playset.id, cold_steel_mix.KEY, cold_steel_mix.NAME)
        if new == book:
            print(f"It's already last in {playset.name}.")
        else:
            try:
                backup = cold_steel.save_playsets(new, cold_steel_closed=closed)
            except (cold_steel.ColdSteelOpenError, cold_steel.UnknownFormatError) as why:
                print(f"Not added to {playset.name}: {why}")
                return 1
            print(f"Added to {playset.name}. Backup: {shown(backup) if backup else 'none'}.")
        print(f"In Cold Steel, rebuild {playset.name} so the build includes it.")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
