# Update check: Cold Steel Mix, UI Overhaul Dynamic and Extended Topbar, 29 November 2026

**UI Overhaul Dynamic and its Extended Topbar for DLCs updated on 28
November. Neither touches the patch. No game file changed, and nothing in
the check is new. All 35 fixes build, and a fresh build matches the written
patch byte for byte, so the patch needn't be rewritten. Cold Steel's build,
from 28 November at 12:00, predates both updates, so it needs a rebuild
before play. No fix proposed.**

- **Its window tabs use the game's shortcuts again.** UI Overhaul Dynamic's
  Council, Edicts, Factions and Ideologies tabs are now Z, X, C and V, as
  in the game. Before, Edicts was C and Factions X, and two windows gave
  Ideologies X too, the same key as Factions.
- **Its Manage Faction window is restyled.** The window in
  `ideologies.gui` is wider, 452 by 420 in place of 382 by 382, with a
  centred header and a thicker scrollbar. It drops `header_line`, a
  decorative line, the only element the game's file has that UI Overhaul
  Dynamic's lacks.
- **The megastructure view gets an upgrade entry.** UI Overhaul Dynamic now
  defines `megastructure_upgrade_entry`. The game's code asks for it, but
  none of the game's `.gui` files defines it, and the last error log had no
  line about it.
- **The bottom bar's ideology icon is placed.** Its `#UIOD_WIP` marker
  goes, and the icon moves and shrinks from 50 to 46 px.
- **A new Force of Will crisis background.** UI Overhaul Dynamic ships its
  own `force_of_will_crisisBG.dds`, which replaces the game's.
- **Extended Topbar catches up to 4.6.** Its `supported_version` moves
  from `v4.4.*` to `v4.6.*`, so it's no longer outdated. It renames its four
  resource groups with a `tb_` prefix, the game's own prefix for topbar
  groups, and its topbar uses the new names.

## The 4.6.1 and 4.6.2 previews

The one new announcement is Dev Diary #442, published 27 November. It
previews 4.6.1, now on the `stellaris_test` beta branch, and 4.6.2, planned
for about two weeks later. The game here is still 4.6.0, so none of it
applies yet. When 4.6.1 is released, read its final notes against these
lines in particular:

| Note | Why it matters to the playset |
|---|---|
| A new Arkship is built without Cryo-Pods. Deep Sleep changes | Fix 44 keeps tier-3 arkships' own parts with Starbase Extended |
| Defense module tooltips on starbases and Arkships | Starbase Extended replaces many starbase files (fixes 29 to 34) |
| Golden Museum one per empire. Ideological Array unique per network | Any mod copy of those buildings would undo it |
| Fixed crash on launch when script has a non-existent effect | The error log may name effects it didn't before |
| Fixed crashes on damaged or unsupported DDS textures from mods | Same as above, for textures |
| Modding: `has_free_slot_for_building`, `combined_emitter_reach_score` | New triggers only. Nothing is removed |

## The two mods

UI Overhaul Dynamic, updated 28 November at 23:38 UTC: version `4.6.*`,
for `v4.6.*`. 7 files changed, 1 of them new.

| File | Then | Now | Result |
|---|---|---|---|
| `council_view.gui`, `edicts_view.gui`, `topbar_factions_view.gui` | Edicts C, Factions X, and Ideologies X in two of them | Z, X, C, V, as the game's | Ok |
| `ideologies.gui` | Same shortcuts. 382 by 382 Manage Faction window | Game's shortcuts. 452 by 420 window, no `header_line` | Ok. Item 3 |
| `megastructure_view.gui` | No `megastructure_upgrade_entry` | Defines it | Ok. Item 3 |
| `Ω_uiod_main_bottom.gui` | Ideology icon marked `#UIOD_WIP`, 50 px | Placed, 46 px | Ok |
| `gfx/interface/crisis/force_of_will_crisisBG.dds` | None, so the game's | Its own | Ok |

UI Overhaul Dynamic - Extended Topbar for DLCs, updated 28 November at
19:26 UTC: version `4.4.*` to `4.6.*`. 3 files changed.

| File | Then | Now | Result |
|---|---|---|---|
| `descriptor.mod` | `v4.4.*` | `v4.6.*` | No longer outdated |
| `interface/resource_groups/ui_overhaul_merged_resource_groups.txt` | `uiod_merged_research_group`, `uiod_crisis_group` and their dropdowns | The same four with `tb_` | Ok |
| `interface/main_topbar.gui` | Uses the old names | Uses the `tb_` names | Ok |

Both mods ship `ui_overhaul_merged_resource_groups.txt` at the same path.
Extended Topbar loads after UI Overhaul Dynamic, so its file replaces the
whole of UI Overhaul Dynamic's. UI Overhaul Dynamic's own `uiod_` groups are
then gone, but nothing used them: no `.gui` file in either mod names them.
Extended Topbar's crisis group also lists integrity, feral insight and
entropy crystals, which UI Overhaul Dynamic's lacks. That was so before.

Only the game and these two mods have the changed paths. Dark UI,
Universal Resource Patch and the patch don't. Fix 30 copies UI Overhaul
Dynamic's starbase window, which didn't change.

## What to do next

1. **Rebuild Cold Steel Mix in Cold Steel.** Its build predates both
   updates. The patch itself needn't be rewritten: a fresh build is the
   written patch, from 25 November.
2. **Done** with this report: **accept the check** with
   `check-update --accept`, so the baseline holds both mods.
3. **In the next game run, look at** the Council window's tabs (Z, X, C
   and V should open each), the Manage Faction window in the Ideologies
   tab, a megastructure's upgrade list, and the topbar's merged research
   and crisis resources with their dropdowns.
4. **When 4.6.1 is released, run the update check again** and read its
   final notes against the lines in [the previews](#the-461-and-462-previews).

## How it was worked out

- `check-update --notes`, in `~/.cache/stellaris-patcher/checks/2026-11-29_0637/`.
  3 new announcements were fetched, and one is to read: Dev Diary #442. No
  game file changed, and two mods changed. The 3 undefined variables and
  the 823 older copies were all reviewed before.
- The two mods' changed files were read from the baseline's snapshot and
  the Workshop folder, and diffed.
- The tab shortcuts were compared with the game's four window files. The
  element names in UI Overhaul Dynamic's `ideologies.gui` and
  `megastructure_view.gui` were compared with the game's.
  `megastructure_upgrade_entry` was searched for in the game's interface
  files and its binary.
- Every Workshop mod and the game were searched for the changed paths, and
  both UI Overhaul mods for the old and new resource group names.
- The last error log, from 28 November, was searched for the changed
  names. None showed.
- The patch was built in memory and compared with the written patch: 69
  files, all the same.
- Update times are Steam's, from `appworkshop_281990.acf`.

## Limits

- **Nothing about play.** Whether the shortcuts, the topbar groups and the
  upgrade entry work needs a run.
- **Positions weren't judged.** The wider Manage Faction window may
  overlap at some resolutions. Only a look in game shows it.
- **The `.dds` file wasn't looked at.** It's an image, compared by size.
- **The 4.6.1 notes are preliminary.** The final ones may add or drop
  lines.
