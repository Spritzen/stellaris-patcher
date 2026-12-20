# Ten years as the United Nations of Earth: Cold Steel Mix, 20 December 2026

**The first run with Real Space 4.0.13 and fix 55 logged 67 problems, 8
of them after the galaxy was made. Nothing looked wrong, nothing is
broken, and no problem is new. No fix is proposed.** That's 8 more than
the [last run](2026-12-11-ten-years-4.6.2.md), and every one of the 8 was
expected or seen before. The six new Inquisitor ring world textures and the three
stale launcher descriptors came with the 18 December updates. The
Gundersen Research Society's setup and the Sadrell placement came in
earlier runs.

- **Fix 55 works.** The game logs the three titan ranges as already
  taken in the game's `03_scripted_variables_ships.txt` and in Ships in
  Scaling's file. No notice names the patch's file, so its `!!_` copy,
  with Ships in Scaling's values, wins.
- **Real Space's catch-up holds.** No `sc_quaternary_1`, Dyson Swarm,
  shader, federation or Ratling entry, so the five dropped fixes aren't
  missed. Stewart's Resolve spawned with Real Space's own
  `sc_quaternary_1`, and an empire's outpost holds it.
- **Every prediction in the [update check](2026-12-20-real-space-4.0.13-update.md#what-to-do-next)
  came true** (item 8), and the [Stellar AI 0.21.5 check](2026-12-13-stellar-ai-0.21.5-update.md#what-to-do-next)'s
  too (item 4).
- **The patch held.** The build's 69 patch files match our folder byte
  for byte.

## The run

| | |
|---|---|
| Game | Stellaris 4.6.2 (Corona Borealis), native Linux, in English |
| Loaded | One mod: `Cold Steel build: Cold Steel Mix` (playset `d8f5e037…`), 26 mods with `Cold Steel Mix patch` last |
| Patch | The local copy with 36 fixes, written today at 11:31, with fix 55 and without fixes 43, 46, 47, 49 and 51. Its 69 files in the build match our patch folder |
| Built | Cold Steel rebuilt it today at 11:32, with Real Space 4.0.13, System Scale 1.8.10, Ships in Scaling 1.20 and Stellar AI 0.21.6. The build record has no mismatches |
| Session | Started 11:32:48. The galaxy was made at 11:33:53, seed 1107636114: medium, `spiral_3`, 18 empires, one Fallen Empire, one Marauder, one Nomad empire, Grand Admiral, as last run. The Caravaneers are off. The ironman save reached 2210.04.11 at 11:47 |
| Empire | United Nations of Earth |
| What the user saw | Nothing out of place, over about ten years |
| Logs | `error.log`: 6,706 entries. 5,724 resources not installed, 915 override notices and 67 problems. 59 before the galaxy was made, 8 after. The last entry is at 11:40:58 |

## Compared with the last run

| Group | [Last run](2026-12-11-ten-years-4.6.2.md) | This run | Change |
|---|---:|---:|---|
| Diverse Rooms (All in One) | 27 | 27 | None |
| **Real Space family, with Cinematic Camera** | 8 | **14** | **+6: `crusader_ring_world_habitat_…` and `crusader_ring_world_tech_…`**, beside the six Infernal ones. System Scale 1.8.10's new Inquisitor phase-3 parts name them, and nothing has them: the game's are `crusader_01_ring_world_…`. The update check left them to System Scale. Two `nospec.dds` as before |
| **Descriptors, Just Star Names, Apocryphos** | 7 | **10** | **+3 "Could not find files for mod".** Four now: Stellar AI, Real Space, System Scale and Ships in Scaling. The launcher wrote their `ugc_*.mod` files on 13 December, and they still name the versions from before the 18 December updates. The game loads only the build. Harmless |
| The game's own, while loading | 1 | 1 | None: the missing `trait_organic` |
| More Events Mod, at game start | 7 | 7 | None: the Leviathan parade's 6 missing tooltips and the ancient robots' empty effect |
| More Events Mod's graphical culture, at game start | 1 | 0 | Not this galaxy |
| **The game's United Nations of Earth start, at game start** | 0 | **4** | The game's `nomad_country_initial_setup_effect` for the Gundersen Research Society, which has no capital yet: two `capital_scope` and two `could not get a coordinate`. Real Space's `une_vela_system` calls it as the game's does. Seen on [24 November](../2026-11/2026-11-24-two-years-4.6.0-fix-47.md) and in October. The country is alive in 2210, nomadic, with a capital and five fleets |
| **More Events Mod's Sadrell systems, at game start** | 0 | **1** | `spawn_system` couldn't keep its preferred distance from other systems and retried without it, at `mem_sadrell.txt` line 125. All five Sadrell systems are in the save. Seen on [9 October](../2026-10/2026-10-09-three-mods-off.md#more-events-mod-1). It depends on the galaxy |
| The game's astral rift message, in play | 5 | 0 | It didn't come |
| The game's timeline texts, in play | 1 | 1 | None: `Planet.GetName` |
| Overlord holdings, in play | 2 | 2 | None |
| **Total** | **59** | **67** | |

Override notices: 915, six more than last run. 353 duplicate objects
(353), 485 entities (485), 36 events (36), 23 section templates (23) and
18 variables (12). The 6 more variables are fix 55's, as predicted. The
object count holds: fix 49's `dyson_swarm_1` is gone, and Stellar AI
0.21.5's `planet_politicians` is new.

## In play

| Time | Entries | What |
|---|---:|---|
| 11:33:57 | 4 | The Gundersen Research Society's setup, 4 seconds after the galaxy was made |
| 11:34:07 | 1 | More Events Mod's Sadrell placement, retried without the distance check |
| 11:37:30 | 1 | The game's `Planet.GetName` timeline text, as every run on 4.6 |
| 11:40:58 | 2 | `Invalid context switch [owner.overlord] from Earth`, in Ascension Worlds' `pd_aw_overlord_holdings.txt` line 17 and More Events Mod's `mem_scfe_buildings.txt` line 710. The player has no overlord, so neither holding is offered, as it shouldn't be. As last run |

## The 18 December updates

These answer item 8 of the [update check](2026-12-20-real-space-4.0.13-update.md#what-to-do-next).

| Looked for | Found |
|---|---|
| 6 new `crusader_ring_world_habitat_…` and `crusader_ring_world_tech_…` textures, beside the 6 Infernal ones | All 6, at 11:33:12, beside the 6 Infernal ones |
| 6 "already taken" lines for the titan ranges: 3 naming the game's `03_scripted_variables_ships.txt`, 3 naming Ships in Scaling's file, none the patch's | `perdition_beam_collateral_range`, `ion_cannon_collateral_range` and `arkship_devastator_collateral_range`, at lines 158, 160 and 162 of the game's file and lines 6, 7 and 8 of Ships in Scaling's. None names the patch's |
| No `add_building: no room` in `game.log` for Fallen Empire homeworlds | None. `game.log` has 13 lines: the version, the galaxy, More Events Mod's Hollow Sanctum and six event choices |
| No unknown `sc_quaternary_1` or `sc_crisis_quaternary_1` | None. Stewart's Resolve has `sc_quaternary_1` in the save |

Stellar AI's changes logged nothing. No entry names its astral planes
country types, its market scripts, `stellarai_settings.5`, or the two
politician modifiers the [0.21.5 check](2026-12-13-stellar-ai-0.21.5-update.md#what-to-do-next)
asked about. Its one line in the log is the `planet_politicians` notice
that check predicted, at line 35 of `~stellarai_research_job_categories.txt`.

## The patch's fixes

| Fix | In this run |
|---|---|
| 55 | Works, as above. Whether the ranges look right in a fight wasn't seen: the log can't show it |
| 54 | The game logs `mem_rift_warzone.60`, `.71`, `.80` and `.81` as already defined in More Events Mod's `mem_wargames.txt`: the patch's copies win. The War Zone rift is still in all 20 rift pools in the save, so nobody explored it |
| 52 | The game logs that it uses the patch's `district_hive` and `district_nexus` |
| 50 | The game logs `mem_surveyor.3` as already defined in More Events Mod's file: the patch's copy wins. No `story.7` entry |
| 48 | Stewart's Resolve spawned, from the patch's copy of the game's system. The game logs that it uses the patch's `is_trinary`, which counts four stars. An empire's outpost holds the system. Nobody has tried to build a Dyson sphere or ring world there |
| 45 | No `has_megacorp` in the log |
| 1 | No entry names a Dyson sphere, quantum catapult, Starlit system or Voidspawn storm, other than override notices |
| 43, 46, 47, 49, 51, dropped | No `sc_quaternary_1`, shader, `Unexpected token`, federations initializer or `create_ratling_species_effect` in the log. The game uses Real Space's own Dyson Swarm with no notice |
| All others | Nothing logged against them. All 50 lines naming the patch's files are override notices |

## What to do next

| # | Problem | Proposal |
|---|---|---|
| 72 | No new problem. The Inquisitor ring world textures and the stale descriptors came with the 18 December updates. The Gundersen setup and the Sadrell placement came before. The rest as last run | None, as item 71 of the [last run](2026-12-11-ten-years-4.6.2.md#what-to-do-next) |
| — | Fix 55 in play | Not seen. Look when a titan, an Ion Cannon or an arkship fires: its collateral damage should reach about a sixth as far as in the game |
| — | Fix 53's drop | Still open. This galaxy has no Volcanic Fumarole deposit |
| — | Fix 54 in play | Not seen. Look again when someone explores the War Zone rift |
| — | More Events Mod's Lost Emperor | Still open from the [4.6.1 update](2026-12-05-4.6.1-update.md#what-to-do-next), item 4. This galaxy rolled the old story, which flags an unowned neutron star (Ehsmyke). The new story's `spawn_system`, which logged "found no possible system", didn't roll: the save has no `mem_system_spawned` flag |

## How it was worked out

- `error.log` read with our
  [error_log.py](../../../../src/stellaris_patcher/paradox/error_log.py),
  split by time with `game.log`, and grouped as in the last run. Resource
  and override notices were counted apart.
- The build record of 11:32 was read: the patch is last, its 69 winning
  files match our folder byte for byte, and there are no mismatches. The
  build's copies of seven files the updates changed match the installed
  mods.
- Each group was checked against the last run's. The two returning groups
  were found in earlier reports. The four launcher descriptors were
  compared with the installed mods' versions.
- The entries with no file were traced by their text: the Gundersen
  setup to the game's `01_start_of_game_effects.txt`, called from Real
  Space's `prescripted_species_systems.txt` line 1248.
- The raw log was searched for the names the dropped fixes handled, the
  update check's predictions and Stellar AI's changes. `game.log` was
  read whole.
- The ironman save was unpacked to a scratch folder, for its date, the
  galaxy setup, the Sadrell systems, the Gundersen Research Society,
  Stewart's Resolve, the War Zone rift, the Volcanic Fumarole deposit and
  the Lost Emperor.

## Limits

- **Nothing on screen was checked on purpose.** The user saw nothing out
  of place.
- **Fix 55's ranges weren't seen in a fight.** The notices show which
  values load, not how far collateral damage reaches.
- **The override counts are compared by total.** Last run's log wasn't
  kept, so a notice gained and another lost in the same kind would cancel
  out.
- **The log stops at 11:40:58**, six minutes before the save.
