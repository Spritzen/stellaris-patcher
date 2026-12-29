# Thirty years as the United Nations of Earth: Cold Steel Mix, 29 December 2026

**The first run with Stellar AI 0.21.9 logged 66 problems, 8 of them after
the galaxy was made. Nothing looked wrong in 30 years. One problem is new
and worth a small fix: More Events Mod's Under the Blanket story fails to
create a scientist. The log names the patch's file, because fix 26 ships a
copy of that event, but the mistake is More Events Mod's.** Everything else
is harmless or was seen before.

- **Stellar AI 0.21.9 works.** The game uses all 11 of its new overrides,
  nothing names its new scripts, and one AI world has been converted to
  research.
- **More Events Mod's Lost Emperor system spawned** with its new story, and
  no spawn error. That answers the item open since the
  [4.6.1 update](2026-12-05-4.6.1-update.md#what-to-do-next).
- **The patch held.** The build's 69 patch files match our folder byte for
  byte.

## The run

| | |
|---|---|
| Game | Stellaris 4.6.2 (Corona Borealis), native Linux, in English |
| Loaded | One mod: `Cold Steel build: Cold Steel Mix` (playset `d8f5e037…`), 26 mods with `Cold Steel Mix patch` last |
| Patch | The local copy with 36 fixes, written on 20 December. Its 69 files in the build match our patch folder |
| Built | Cold Steel rebuilt it today at 20:33, with Stellar AI 0.21.9. The build record has no mismatches |
| Session | Started 20:33:41. The galaxy was made at 20:34:49, seed 1049987334: medium, `spiral_3`, 18 empires, one Fallen Empire, one Marauder, one Nomad empire, Grand Admiral, as last run. The Caravaneers are off. The ironman save reached 2230.10.21 at 21:43 |
| Empire | United Nations of Earth |
| What the user saw | Everything played smoothly, over 30 years |
| Logs | `error.log`: 6,716 entries. 5,724 resources not installed, 926 override notices and 66 problems. 58 before the galaxy was made, 8 after. The last entry is at 21:24:19 |

## Compared with the last run

| Group | [Last run](2026-12-20-ten-years-real-space-4.0.13.md) | This run | Change |
|---|---:|---:|---|
| Diverse Rooms (All in One) | 27 | 27 | None |
| Real Space family, with Cinematic Camera | 14 | 14 | None: 12 ring world textures and two `nospec.dds` |
| Descriptors, Just Star Names, Apocryphos | 10 | 9 | Three "Could not find files for mod", not four: Stellar AI, Apocryphos and Kammarheit. The launcher's `.mod` files still name the versions from before their updates. The game loads only the build. Harmless |
| The game's own, while loading | 1 | 1 | None: the missing `trait_organic` |
| More Events Mod, while loading | 7 | 7 | None: six Leviathan parade tooltips and the ancient robots' empty effect |
| More Events Mod's graphical culture | 0 | 1 | Depends on the galaxy. Seen before |
| **Real Space 4.0, at game start** | 0 | **1** | The Coggan system, from `custom_starting_init_03`, is larger than the game expects. Same kind as Algorab on [4 November](../2026-11/2026-11-04-two-years-4.5.3.md). Harmless |
| The game's United Nations of Earth start | 4 | 0 | The Gundersen Research Society isn't in the log |
| More Events Mod's Sadrell systems | 1 | 0 | Not this galaxy |
| The game's policies, in play | 0 | 1 | `diplo_stance_ignorant` looks for the capital of the Voldareen Civilization, a pre-FTL empire without one. The game's own. Seen on [24 November](../2026-11/2026-11-24-two-years-4.6.0-une.md) |
| The game's timeline texts, in play | 1 | 2 | `Planet.GetName` twice, in a longer run |
| Overlord holdings, in play | 2 | 2 | None |
| **More Events Mod's Under the Blanket, in play** | 0 | **1** | **New.** [Below](#under-the-blanket) |
| **Total** | **67** | **66** | |

Override notices: 926, 11 more than last run. All 11 are duplicate objects
(364, was 353), the number Stellar AI 0.21.9 added.

## After the galaxy was made

| Time | Entries | What |
|---|---:|---|
| 20:34:57 | 1 | More Events Mod's graphical culture |
| 20:35:03 | 1 | Real Space's Coggan system is too big |
| 20:38:33 | 1 | The game's `diplo_stance_ignorant` |
| 20:39:52, 21:09:03 | 2 | The game's `Planet.GetName` timeline text |
| 20:43:06 | 2 | `Invalid context switch [owner.overlord] from Earth`, in Ascension Worlds' and More Events Mod's holdings. The player has no overlord. As every run on 4.6 |
| 21:24:19 | 1 | Under the Blanket's scientist |

## Under the Blanket

`create_leader … species: 'none' is invalid`, at line 459 of
`!!_stellaris_patcher_cold_steel_mix_under_blanket.txt`.

- **What happened.** An AI empire's story began in 2224. Three
  options send one of its own scientists, and a fourth creates a new one. The
  AI most likely took the fourth, and the game refused to create the
  scientist.
- **Why.** The event's `create_leader` gives a class but no `species`. The
  game's own scripts give a species in all 388 places they create a leader.
- **Whose.** More Events Mod's: its own `mem_under_blanket.txt` has the same
  lines, at 453. Fix 26 copies the event and changes only who can be picked.
- **What it costs.** The story goes on without its scientist. No leader in
  the save has the story's "selected" flag, so no other leader seems to have
  been taken instead. The player could meet it too.
- **The option shouldn't have been there.** More Events Mod's comment says
  it's "only if you really dont have any leaders". Its condition is true as
  soon as one leader wasn't picked for the story, which is nearly always.

More Events Mod creates leaders without a species in 12 other places: three
in the Lost Emperor story, six in the Surveyor's files and three in the
Sadrell's. No run has logged any of them, so whether they fail too isn't
known.

## Stellar AI 0.21.9

These answer item 4 of the [update check](2026-12-29-stellar-ai-0.21.9-update.md#what-to-do-next).

| Looked for | Found |
|---|---|
| Override notices for the 11 new objects | All 11, each naming Stellar AI's file: the Stronghold, six strategic resource buildings and four Arc Furnace levels |
| Errors naming `stellarai_` in its five changed or new files | None |
| World conversions | One, on an AI's size 13 ocean world, with its first industry zone turned into research |
| Armies taking undefended planets | Not yet: no planet has the flag |
| More Events Mod's two buildings lost in a conversion | Not reached: neither is in the save |

## The patch's fixes

| Fix | In this run |
|---|---|
| 26 | Its copy of the event ran, and the leaders it picked can take a normal trait. The missing species is More Events Mod's, as above |
| 55 | The game logs the three titan ranges as already taken in its own file and in Ships in Scaling's. None names the patch's, so its values win |
| 54, 50 | The game logs More Events Mod's copies as already defined: the patch's win. No `story.7` entry |
| 48 | Stewart's Resolve didn't spawn in this galaxy |
| 45 | No `has_megacorp` in the log |
| All others | Nothing logged against them. 50 of the 51 lines naming the patch's files are override notices. The other is fix 26's event |

## What to do next

| # | Problem | Proposal |
|---|---|---|
| 73 | Under the Blanket creates a scientist without a species, so none is made | **A small addition to fix 26.** In the event it already ships, add `species = owner_main_species`, the game's usual value, and offer the option only when the empire has no scientist to pick, as More Events Mod's comment means. **Done** on 29 December ([decision 40](../../../decisions.md)). Not yet checked in game |
| 74 | More Events Mod's 12 other leaders without a species | None yet. Look for `species: 'none'` in later runs. If one is logged, propose a fix for it |
| 75 | The Lost Emperor's spawn error is on the patch doc's "too small to matter" list ([decision 41](../../../decisions.md)) | Drop it from the list. The new story placed its system, Luminous Flame, with no error. One galaxy, so it comes back if the error does. **Done** on 29 December |
| — | The Coggan system, the policy check and the rest | None. Harmless, or as last run |
| — | Fixes 53's drop, 54 and 55 in play | Still open, as last run |

## How it was worked out

- `error.log` read with our
  [error_log.py](../../../../src/stellaris_patcher/paradox/error_log.py),
  split by time with `game.log`, and grouped as in the last run. Resource
  and override notices were counted apart.
- The build record of 20:33 was read: the patch is last, its 69 winning
  files match our folder byte for byte, and there are no mismatches.
- Under the Blanket's lines were compared with More Events Mod's own file.
  Every `create_leader` in the game's and More Events Mod's `events/` and
  `common/` was checked for a species.
- The raw log was searched for the names earlier fixes handled and the
  update check's predictions. `game.log` was read whole.
- The ironman save was unpacked to a scratch folder, for its date, the
  galaxy setup, the story's empire and leaders, Stellar AI's planet flags,
  and Stewart's Resolve.

## Limits

- **Nothing on screen was checked on purpose.** The user saw nothing out of
  place.
- **The story's missing scientist is worked out** from the log line and the
  save's leader flags. The save is six years later, so a leader taken and
  since dead wouldn't show.
- **How Stellar AI's wars and markets changed wasn't measured.** Only that
  they logged nothing.
- **The override counts are compared by total.** Last run's log wasn't
  kept, apart from the 11 new notices, which were found by name.
