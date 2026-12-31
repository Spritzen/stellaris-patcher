# Development

**Everything runs through `make`.** Run `make check` before calling a change
done.

| Command | Does |
|---|---|
| `make check` | Everything below except `format` |
| `make lint` | ruff (lint and format check), then mypy |
| `make format` | Fixes formatting and the lint issues ruff can fix itself |
| `make test` | Runs the tests |
| `make docs` | Checks that every link in the docs points at a real file and heading |
| `make check-install` | Checks the patch's fixes and the merge rules against the installed game and mods. Not part of `make check` |

GitHub runs `make check` too, on every pull request and every push to `main`
([check.yml](../.github/workflows/check.yml), [decision 36](decisions.md)).

**`make check` tests the code. `make check-install` tests the code against
what Steam last installed**, so a mod update can fail it with no change here
([decision 80](decisions.md)). Then an update has ended a fix or broken it:
[drop it or mend it](patches/cold-steel-mix.md#drop-a-fix), once the user
agrees. Or the game has a folder whose objects
[merge_rules.json](../src/stellaris_patcher/data/merge_rules.json) can't tell
apart: give its row the field that names them. Run it after adding or
changing a fix, before a build, and after an update.

To build a patch mod, see [patches/cold-steel-mix.md](patches/cold-steel-mix.md). After
a game or mod update, see [update-check.md](update-check.md).

## Commit and merge

**Each change reaches `main` through a pull request, merged with a merge
commit. Every branch merged into `main` is then deleted, locally and on
GitHub** ([decision 34](decisions.md)). The `commit` skill does this when
the user asks.

1. **Check.** `make check` must pass.
2. **Commit on a branch named for the work**, in kebab-case, from `main`:
   `cold-steel-mix-4.5.2-fixes`. Read `git status` and the diff, and stage
   files by name, never with `git add -A`. Write the message like the
   history's: a title, a short paragraph, one line per area changed, and
   Claude Code's attribution line.
3. **Push and open a PR into `main`.** Write the body like a doc: the result
   first, then "Changes", then the `make check` result, and Claude Code's
   attribution line.

   ```sh
   git push -u origin <branch>
   gh pr create --base main --head <branch> --title "…" --body-file -
   ```

4. **Wait for GitHub's check to finish.** GitHub runs `make check` on the PR
   ([decision 36](decisions.md)). It takes a minute or two. For a few seconds
   after the PR opens, GitHub reports no checks, and `--watch` would stop at
   once, so wait for the check to show up first:

   ```sh
   until gh pr checks <number> 2>&1 | grep -qv 'no checks reported'; do sleep 5; done
   gh pr checks <number> --watch --fail-fast
   ```

   **If it fails, don't merge.** Read why, fix it on the branch, run
   `make check`, commit, push, and wait again:

   ```sh
   gh run view --log-failed $(gh run list --branch <branch> --limit 1 --json databaseId --jq '.[0].databaseId')
   ```

5. **Once it passes, merge with a merge commit.** Squash or rebase would
   leave the branch unmerged as far as git can tell, and step 7 would skip it.

   ```sh
   gh pr merge <number> --merge
   ```

6. **Go back to `main`** and bring it up to date:

   ```sh
   git switch main && git pull --ff-only && git fetch --prune
   ```

7. **Delete every branch merged into `main`**, locally and on GitHub. List
   them first, and never delete `main`:

   ```sh
   git branch --merged main | grep -vE '^\*|^\s*main$'                  # local
   git branch -r --merged origin/main | grep -vE 'origin/(main|HEAD)'    # GitHub
   git branch -d <branch>...              # -d refuses a branch that isn't merged
   git push origin --delete <branch>...
   git fetch --prune && git branch -a     # only main and origin/main left, bar open work
   ```

## Setup

Open the folder in the dev container ([.devcontainer/](../.devcontainer/)). It
installs every package from pacman ([decision 2](decisions.md)). There is no
venv and nothing to `pip install`.

The code isn't installed as a package. `make` sets `PYTHONPATH=src`, and
pytest does the same through `pyproject.toml`. To run Python by hand:

```sh
PYTHONPATH=src python3 -c 'from stellaris_patcher.paradox.game import DEFAULT_STEAM_DIRS, find_game; print(find_game(DEFAULT_STEAM_DIRS).version)'
```

## Code layout

```
src/stellaris_patcher/
├── __main__.py      the command line: python3 -m stellaris_patcher
├── coldsteel/       Cold Steel's own files: its playsets and conflict choices
│   ├── files.py     where they are; loading; guarded saving (closed, known fields, backed up)
│   └── records.py   the records in its data files
├── core/            plain Python built on paradox/
│   ├── definitions.py  one file → the objects it defines, using its folder's rule
│   ├── merge_rules.py  reads merge_rules.json: who wins, per game folder
│   └── version.py   is a mod outdated?
├── data/
│   ├── merge_rules.json  who wins a clash, one row per game folder
│   └── patch-icon.svg, thumbnail.png  our patch mods' icon
├── paradox/         reading and writing Paradox and Steam files
│   ├── backup.py    dated backups, made before every write
│   ├── descriptor.py  .mod files
│   ├── dlc_load.py  dlc_load.json: what the game loads
│   ├── error_log.py logs/error.log: its entries, and the file each one names
│   ├── game.py      finding Stellaris through Steam's libraries
│   ├── launcher_db.py  launcher-v2.sqlite: its playsets, read only
│   ├── localisation.py  .yml localisation keys
│   ├── processes.py is the launcher or the game running?
│   ├── script.py    the Paradox script parser, and the fast scanner
│   ├── vdf.py       Steam's .vdf files
│   └── workshop.py  when Steam last updated each Workshop mod
├── patchmod/        making a patch mod
│   ├── cold_steel_mix.py  the Cold Steel Mix patch's fixes
│   ├── layers.py    a playset as the game sees it: which file wins, what's defined
│   └── write.py     checking, writing and linking a patch mod; adding it to a playset
├── store/
│   ├── files.py     atomic msgspec save and load
│   └── paths.py     where our data lives (XDG folders)
└── update/          the check after a game or mod update
    ├── check.py     what changed, and what it may break; check.md and diffs
    ├── notes.py     Stellaris's announcements from Steam's news API, and our archive of them
    ├── older.py     mod copies older than the game files they replace; names the notes removed
    └── snapshot.py  baselines: the game's and mods' text files at the last check
tests/               pytest; fixtures/ is a small fake install
tools/
├── check_links.py   the docs link checker, run by make check
└── collection_background.py  the Workshop collection's background picture
```

The code is ours. It doesn't import or follow Cold Steel's code
([decision 7](decisions.md)).

## Container and host

The container sees Cold Steel's files but not its process, so a write there
needs the user to say Cold Steel is closed
([decision 12](decisions.md)). On the host, the check is automatic.

New mounts in [devcontainer.json](../.devcontainer/devcontainer.json) take
effect only after **Rebuild Container**. `initializeCommand` makes the mounted
folders on the host first, since a missing one stops the container starting.

## Tests

- `tests/fixtures/` holds a small fake install: two Steam libraries, three
  Workshop mods (one zipped), a local mod and a launcher database.
  `conftest.py` copies it to a temporary folder for each test, and builds the
  binary parts there. The `sample_install` fixture gives its paths.
- `snapshot()` in `conftest.py` records every file under a folder. Use it to
  prove a test changed nothing it shouldn't.
- `test_records_read_cold_steels_real_files` reads Cold Steel's real data
  files with our records, and fails when they hold something new
  ([decision 13](decisions.md)). It's skipped when there's no Cold Steel data.
- Tests marked `real_install` or `check_install` read this machine's own files
  and must never write to them. `check_install` tests run only with
  `make check-install`, and skip themselves when the game or the playset isn't
  there.

## Type checking

mypy runs in strict mode on `src/`, `tests/` and `tools/`
([decision 3](decisions.md)). `tests/` is on mypy's path, so tests can import
helpers from `conftest.py`.
