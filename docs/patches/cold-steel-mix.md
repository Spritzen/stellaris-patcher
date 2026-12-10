# Cold Steel Mix patch

**A mod named "Cold Steel Mix patch" that fixes problems in the Cold Steel
Mix playset.** [What each fix does](#what-each-fix-does) lists them.
Most were proposed in a [report](../README.md#reports). Problems it leaves to
the mods' authors are listed on its Workshop page
([Left to the authors](#left-to-the-authors)).
The code is [cold_steel_mix.py](../../src/stellaris_patcher/patchmod/cold_steel_mix.py).

## Build it

```sh
PYTHONPATH=src python3 -m stellaris_patcher cold-steel-mix              # show what it would write
PYTHONPATH=src python3 -m stellaris_patcher cold-steel-mix --write      # write it and link it
PYTHONPATH=src python3 -m stellaris_patcher cold-steel-mix --write --add-to-playset --cold-steel-closed
```

- The mod is written to `~/.local/share/stellaris-patcher/mods/cold_steel_mix_patch/`.
  The game's mod folder gets a link, `mod/stellaris_patcher_cold_steel_mix`,
  and a `.mod` file beside it ([decision 15](../decisions.md)).
- Its thumbnail is Cold Steel's icon with the sword in emerald
  instead of silver:
  [patch-icon.svg](../../src/stellaris_patcher/data/patch-icon.svg), rendered
  to `thumbnail.png` beside it with `rsvg-convert -w 512 -h 512`. Render it
  again after changing the SVG.
- The build skips the patch itself, under its local key and, once uploaded,
  its Workshop key (`workshop:` and the `remote_file_id` in its descriptor).
  Otherwise it reads its own files as another mod's and leaves every fix out.
- `--add-to-playset` puts it last in Cold Steel's Cold Steel Mix playset,
  as `local:stellaris_patcher_cold_steel_mix`. It leaves the playset alone
  when the Workshop copy is already in it. Close Cold Steel first. In the
  container, pass `--cold-steel-closed` once the user says it's closed.
- Then **rebuild Cold Steel Mix in Cold Steel**. You play the built mod, and
  it only has the patch once it's rebuilt.

**Run it again after every game or mod update.** Each fix is worked out from
the files on disk, not from a saved copy ([decision 14](../decisions.md)). If
an update changes a fix's cause, that fix is left out and the reason printed.
The other fixes are still written. A fix is left out too when none of the mods
it patches is switched on in the playset.

## Switching a mod off

**Planetary Diversity - Planet View is switched off**, as its planet view
replaces UI Overhaul Dynamic's ([decision 72](../decisions.md)). A mod that breaks after a game update can
be switched off in Cold Steel's playset, not removed
([decision 35](../decisions.md)). It keeps its place, so it's one switch
from coming back. Its fixes are left out while it's off. To bring one back:

1. Switch it on in Cold Steel's Cold Steel Mix playset, in the same place.
2. [Build the patch](#build-it). Its fixes come back if the update still
   needs them, and are left out with a reason if not.
3. Play a run and [report on its error log](../game-report.md). For
   Starbase Extended, check its fixes as [Check in game](#check-in-game) lists.
4. At the next upload, add it back to the Workshop page's **Required items**.
   With Starbase Extended, add UI Overhaul Dynamic too: fix 30 ships its
   window, so the build lists it in `dependencies` (`NEEDS` in
   [cold_steel_mix.py](../../src/stellaris_patcher/patchmod/cold_steel_mix.py)).

**Switching a mod off can put another mod's older copy back in use.** With
Ascension Worlds off, Planetary Diversity's Lithoid Budding came back
([three-mods-off report](../reports/cold-steel-mix/2026-10/2026-10-09-three-mods-off.md#planetary-diversitys-lithoid-budding)).
After switching one off, run the [update check](../update-check.md) and read
the copies it lists as new.

## Add a fix

**Only once the user has agreed to it** ([decision 25](../decisions.md)).

1. Write a `fix_…(layers) -> Made` function in
   [cold_steel_mix.py](../../src/stellaris_patcher/patchmod/cold_steel_mix.py),
   under a `# N. …` comment, and add it to `FIXES` with its number, title and
   the mods it patches, and its number to one heading in `FIX_GROUPS`. It
   raises `FixError` when its cause is gone ([decision 14](../decisions.md)).
2. Test it in [test_patchmod.py](../../tests/test_patchmod.py): one test that
   it fixes the problem, one that it's left out once the cause is gone.
3. Add a row to [What each fix does](#what-each-fix-does), and to the
   [Whose work](#uploading-it-to-the-workshop) table if it ships another
   author's file. Mark the fix **Done** in the report it came from.
4. Add a row to [decisions.md](../decisions.md) for any choice the fix makes.
5. `make check`, then [build it](#build-it).

## Drop a fix

**Only once the user has agreed to it**, usually when an update has removed
its cause for good. Its number isn't used again.

1. Take its function, its entry in `FIXES` and its number in `FIX_GROUPS`
   out of [cold_steel_mix.py](../../src/stellaris_patcher/patchmod/cold_steel_mix.py),
   with any name only it used.
2. Take its tests out of [test_patchmod.py](../../tests/test_patchmod.py).
3. Take its rows out of [What each fix does](#what-each-fix-does), the
   [Whose work](#uploading-it-to-the-workshop) table and
   [Check in game](#check-in-game), and its number out of the lists there.
4. Record the drop in its decision's "Changed" column, and bring the
   "Decided" column up to date.
5. `make check`, then [build it](#build-it). The next upload's notes say
   it's gone.

## Uploading it to the Workshop

It's uploaded as `workshop:3812655652`. Each build keeps it ready for the
next upload
([decisions 20 and 21](../decisions.md)):

- `descriptor.mod` has the name, a dated version, tags (`Fixes`,
  `Graphics`), the thumbnail, `supported_version`, and `dependencies`: the
  mods the written fixes patch, by the names their own descriptors give.
- The Workshop description is in
  `~/.local/share/stellaris-patcher/mods/cold_steel_mix_patch.workshop.txt`.
  Paste it into the Workshop page. It lists the fixes under headings, such as
  "Species and traits": `FIX_GROUPS` in
  [cold_steel_mix.py](../../src/stellaris_patcher/patchmod/cold_steel_mix.py).
  A fix in no group is listed last, under "Other".
- The Cold Steel Mix collection's two images are drawn by
  [collection_background.py](../../tools/collection_background.py). The
  background has the patch icon and name on the left, Tron-style lines on the
  right. The branding image, the square one Steam shows in search, has the
  icon and name above the same grid floor, large enough to read at 195 px.
  Render them to `mods/`:

  ```sh
  python3 tools/collection_background.py /tmp/bg.svg
  rsvg-convert -w 1920 -h 1080 /tmp/bg.svg -o ~/.local/share/stellaris-patcher/mods/cold_steel_mix_collection.png
  python3 tools/collection_background.py --square /tmp/brand.svg
  rsvg-convert -w 1024 -h 1024 /tmp/brand.svg -o ~/.local/share/stellaris-patcher/mods/cold_steel_mix_collection_branding.png
  rsvg-convert -w 195 -h 195 /tmp/brand.svg -o ~/.local/share/stellaris-patcher/mods/cold_steel_mix_collection_branding_195.png
  ```

- The collection's description is written by hand, in
  `~/.local/share/stellaris-patcher/mods/cold_steel_mix_collection.workshop.txt`,
  in Steam's BBCode. Its opening line names the game version, and its
  "It has its own patch" line gives the number of fixes and the game versions
  they cover. **Update both when the game updates or the number of fixes
  changes**, then paste the whole file into the collection's description with
  Edit. A collection has no change notes. The number of fixes is the length
  of `FIXES`: 40 for the 10 December, 22:05 upload.
- Write the upload's patch notes as in [patch-notes.md](../patch-notes.md),
  and record the upload in
  [cold-steel-mix-patch-notes.md](cold-steel-mix-patch-notes.md) once it's done.
- Upload it from the Paradox launcher. The launcher saves the Workshop id in
  the `.mod` file, and later builds keep it, so the next upload updates the
  same Workshop item.
- On the Workshop page, add the same mods as **Required items**. Steam doesn't
  read `dependencies`. Remove any it no longer lists. The page matches the
  build today: no mod waits to be added at the next upload.

### Left to the authors

**The list is empty.** The description lists the playset's known
problems that the patch doesn't fix, under "Known issues, waiting for the mod
authors" ([decision 33](../decisions.md)). They're in `LEFT_TO_AUTHORS` in
[cold_steel_mix.py](../../src/stellaris_patcher/patchmod/cold_steel_mix.py),
written by hand, one line per problem.

- Add a line when a report leaves a problem to a mod's author.
- Drop it once the mod fixes it. The [update check](../update-check.md) shows
  when one of these mods changes.
- Not listed, as too small to matter
  ([decision 41](../decisions.md)): More Events Mod's Lost Emperor story
  sometimes can't place its system
  ([pre-upload report](../reports/cold-steel-mix/2026-10/2026-10-07-pre-upload.md#what-to-do-next),
  item 20), Dark UI has no dark versions of 4.5.2's new icons, and Real
  Space's Fallen Empire systems place buildings in 4.5's order, so a few
  miss their zone and are built in another
  ([four years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-four-years-4.6.0.md#the-fallen-empire-building-order)).
  Also More Events Mod's Leviathan parade, whose six "Study it" tooltips
  show their key, and Ascension Worlds' and More Events Mod's overlord
  holdings, which log when a building list opens but are hidden as they
  should be
  ([five years on 4.6.2](../reports/cold-steel-mix/2026-12/2026-12-10-five-years-4.6.2.md#what-to-do-next)).

**Ask the other authors first.** The patch ships work that isn't ours:

| File | Whose work |
|---|---|
| `common/ship_sizes/nsc_starbases.txt` | Starbase Extended 3.0's whole file, with two lines added |
| `common/solar_system_initializers/stellaris_patcher_cold_steel_mix_sol_neighbors.txt` | Three of Real Space 4.0's systems, copied |
| The three `.asset` files | The game's files, with Real Space - System Scale's sizes |
| `gfx/models/planets/_planetary_entities.asset` | Real Space - System Scale's whole file, with 7 of the game's entities added |
| `events/!!_stellaris_patcher_cold_steel_mix_ziaskehorn.txt` | One of More Events Mod's events, with two lines moved |
| `events/!!_stellaris_patcher_cold_steel_mix_stuck_in_glacier.txt` | One of More Events Mod's events, with one word changed |
| `common/component_templates/mutation_weapon_components.csv` | Real Space - Ships in Scaling's whole file, with one range changed |
| `common/traits/!!_stellaris_patcher_cold_steel_mix_lithoid_budding.txt` and its `zz_` twin | Lithoid Budding from Ascension Worlds, or from Planetary Diversity while Ascension Worlds is off, with one line added |
| `common/game_rules/zz_stellaris_patcher_cold_steel_mix_terraform.txt` | Ascension Worlds' terraforming rule, with two of the game's checks added |
| Two `localisation/german/planetarydiversity_…` files | Planetary Diversity's whole files, with one line mended in each |
| `localisation/german/planetarydiversity_aw_tree_of_life_l_german.yml` | Planetary Diversity - Ascension Worlds' whole file, with one line mended |
| `localisation/german/planetarydiversity_more_arcologies_l_german.yml` | Planetary Diversity - More Arcologies' whole file, with one line taken out |
| `events/!!_stellaris_patcher_cold_steel_mix_under_blanket.txt` | Two of More Events Mod's events, with 15 lines added |
| `common/traits/!!_stellaris_patcher_cold_steel_mix_trait_categories.txt` and its `zz_` twin | 13 traits from Planetary Diversity, Ascension Worlds and More Events Mod, with one word changed in each |
| `common/traits/!!_stellaris_patcher_cold_steel_mix_aquatic.txt` and its `zz_` twin | Planetary Diversity's Aquatic trait, with the game's AI weight |
| `common/megastructures/zzzz_stellaris_patcher_cold_steel_mix_hyper_relay.txt` | shrimpAI's Hyper Relay, with the game's waystation clause added |
| `common/starbase_modules/zz_stellaris_patcher_cold_steel_mix_sbx_buildings.txt` | Three of Starbase Extended 3.0's modules, with one building name changed in each check |
| `interface/zzzz_stellaris_patcher_cold_steel_mix_starbase_view.gui` | UI Overhaul Dynamic's starbase window and slot, with Starbase Extended's slot sizes and nine header values changed |
| 19 `gfx/models/ships/starbases/_starbase_entities_SBX_3_0_…` files | Starbase Extended 3.0's whole files, rebuilt: its copies of the game's models are the game's, with its attach points added |
| `gfx/models/ships/starbases/zz_stellaris_patcher_cold_steel_mix_attach_points.asset` | 54 of the game's models, with attach points added |
| `gfx/FX/pdxmesh.shader` | Real Space 4.0's whole file, which is the game's 4.5 file with its own effects, with 7 of the game's 4.6 effects added |
| `common/solar_system_initializers/federations_initializers.txt` | Real Space 4.0's whole file, with 4 of the game's lines added to each of its two Scion systems |
| `common/scripted_triggers/zzzz_stellaris_patcher_cold_steel_mix_trinary.txt` | Real Space 4.0's `is_trinary`, with one line added |
| `common/megastructures/zzzz_stellaris_patcher_cold_steel_mix_dyson_swarm.txt` | Real Space 4.0's first Dyson Swarm, with one of the game's lines added |
| `common/starbase_modules/sbx_3_0_orbital_ring_modules.txt`, `common/starbase_modules/sbx_3_0_starbase_modules.txt` and `common/starbase_buildings/sbx_3_0_starbase_buildings.txt` | Starbase Extended 3.0's whole files, with 7 modules' and 10 buildings' checks mended, the game's 4.5 hangar lines in its hangar bay, and the game's Ideological Push on its Offworld Trading Company |
| `common/section_templates/!!!!_stellaris_patcher_cold_steel_mix_ring_sections.txt` | Starbase Extended 3.0's ring anchorage section, twice, under two new keys |
| `common/ship_sizes/zzzz_stellaris_patcher_cold_steel_mix_starbase_sizes.txt` | 21 of Starbase Extended 3.0's starbase sizes, with the game's 4.5 values for eight fields and its 4.6 Ideological Push |
| `localisation/english/replace/stellaris_patcher_cold_steel_mix_specimens_l_english.yml` | Six of More Events Mod's specimen descriptions, with a planet's name swapped for a few words in each |
| `common/buildings/~~_stellaris_patcher_cold_steel_mix_faculty.txt` | Stellar AI's Archaeostudies Faculty, with More Arcologies' two Archeotech Preserve checks |
| `common/inline_scripts/mem_ancestors_grudge/random_leader.txt` | More Events Mod's whole file, with 4 lines added |
| `events/!!_stellaris_patcher_cold_steel_mix_astral_tales.txt` | One of More Events Mod's events, with one line added |
| `events/!!_stellaris_patcher_cold_steel_mix_surveyor.txt` | One of More Events Mod's events, with one call wrapped in a check |
| `events/!!_stellaris_patcher_cold_steel_mix_rift_rewards.txt` | Four of More Events Mod's War Zone rift events, with one call moved into `explorer = { }` in each |
| `common/buildings/~~_stellaris_patcher_cold_steel_mix_gaia_seeders.txt` | Planetary Diversity's four Gaia Seeders, with Stellar AI's `allow` in each |
| `common/traits/!!_stellaris_patcher_cold_steel_mix_volcanic_climate_mods.txt` and its `zz_` twin | Planetary Diversity's copy of the game's Volcanic Climate Mods, with its ash and magma worlds added |
| `common/scripted_triggers/zzzz_stellaris_patcher_cold_steel_mix_starbase_components.txt` | Starbase Extended 3.0's `ship_uses_starbase_components`, with 21 lines taken out |

The game's own files are fine to ship in a mod. The others need their
authors' permission, or fixes 1, 3, 5, 11, 12, 16, 18, 19, 25–34, 36–38, 40–42, 44, 46–50, 54 left out.

## What each fix does

| # | Problem | What the patch ships |
|---|---|---|
| 1 | System Scale's old `.asset` copies drop 116 game entities. Its planets file also lacks 4.6's 8 Inquisitor ring world and city planet entities | The game's own copies of the three files, sized the way System Scale sizes them. Dyson spheres: `@dyson_scale` 35 → 140. Quantum catapults: every entity ×3, except three lightning effects System Scale leaves alone. System effects: storms 20 → 120, Starlit 4 → 24, Voidspawn 15 → 90 ([decision 18](../decisions.md)). The planets file is System Scale's own, as it changes ring world locators and cull radii there too, with 7 of the game's entities added at its end. An entity that's an older style's renamed is System Scale's copy of that one, renamed. The others are the game's, with the `scale` and `cull_radius` System Scale gives most styles of their part: ring worlds ×6. The ring world's phase-3 construction is left out, as System Scale points that part at its own phase-3 entities, which have no Inquisitor style ([decision 66](../decisions.md)) |
| 2 | The Starlit Starbase design uses citadel slots `MEDIUM_GUN_010`–`013` | The game's `biogenesis_ship_designs.txt`, with that design's slots moved to Starbase Extended's `_10`–`_12`. `_013` has no match, so that gun is dropped: 12 of 13 guns ([decision 16](../decisions.md)) |
| 3 | `nsc_starbases.txt` uses two variables it doesn't define | Starbase Extended's file, with `@build_block_radius_starbase = 20` and `@starbase_formation_priority = 1` at the top |
| 4 | Cinematic Camera's 13 zoom steps meet System Scale's 8 planet scales | A defines file that sorts last, with System Scale's own 8 zoom steps and 8 planet scales, and its own step for entering a system (7) and focusing (3). Cinematic Camera's finer system zoom is lost ([decision 17](../decisions.md)) |
| 5 | Planetary Diversity and More Events Mod use the game's Sol neighbour names | `sol_neighbor_t1`, `sol_neighbor_t1_no_guaranteed_colony` and `sol_neighbor_t1_first_colony`, as copies of Real Space's systems for the same stars. Each only while something that wins uses it, so `sol_neighbor_t2` is left out today |
| 6 | More Events Mod calls Planetary Diversity's trigger by its old name | `is_pd_planet_for_aqua_trait`, which calls `pd_is_planet_for_aqua_trait` |
| 7 | Six text keys are missing. Five while Starbase Extended is off | One English file ([decision 19](../decisions.md)) |
| 10 | Planetary Diversity's text calls `[GetAdministratorPluralWithIcon]`, which the game no longer has | A `localisation/replace/` file. The bureaucrats' unity modifier gets the game's own text. A necro world tooltip that still calls it keeps Planetary Diversity's text, calling the game's `$bureaucrat_type_plural_with_icon$` instead. None of its three does today ([decision 22](../decisions.md)) |
| 11 | More Events Mod's `mem_scfe_ziaskehorn.1` fires the discovery before saving the planet it's about, so the Ziaskehorn dig site is never made | A copy of that one event, with the `save_event_target_as` block moved above the `ship_event` call. It's in an `events/` file whose name starts `!!_`, so it sorts first and wins ([decision 23](../decisions.md)) |
| 12 | More Events Mod's `mem_stuck_in_glacier.22` makes an official with Iron Fist, a commander-only trait since 4.0, so the leader gets no trait | A copy of that one event, the same way as fix 11. That leader is a commander, the one class the game's Iron Fist allows ([decision 24](../decisions.md)) |
| 16 | Ships in Scaling's copy of `mutation_weapon_components.csv` predates 4.5.2, so the Large Mega Bombard keeps a range of 2 | Ships in Scaling's whole file, with each range it missed set to the one it gives every other weapon with the same game range: 100 → 17. A range is only changed when at least two other rows agree ([decision 31](../decisions.md)) |
| 18 | Planetary Diversity's, Ascension Worlds' and More Events Mod's traits file their resources under `planet_pops`, which 4.5.2 keeps for a species' archetype. An `_add` modifier on `planet_pops` applies once per resource table, so Unemployment Benefits and the Shroud-Warped leader's psionic unity count once per trait | A copy of each trait in use with `category = planet_pops`, in one `!!_` file and again in a `zz_` file ([decision 71](../decisions.md)), with the game's `planet_pops_traits` instead. 13 today: 5 from Planetary Diversity (among them Organic, Lithoid, Mechanical and Machine Unit), 5 from Ascension Worlds and 3 from More Events Mod. A trait fix 19 or 27 copies is left to it ([decision 43](../decisions.md)) |
| 19 | Planetary Diversity's and Ascension Worlds' Lithoid Budding lack 4.5.2's `divide_over_pop_groups = no` on the Massive Crater bonus. Ascension Worlds' terraforming rule lacks the game's checks for a consecrated world and a Knights detox in progress | A copy of the trait in use, with the game's line added, in a `!!_` file and a `zz_` file ([decision 71](../decisions.md)). Both mods ship a whole `04_species_traits.txt`, and Ascension Worlds' replaces Planetary Diversity's, so the copy is from whichever is on ([decision 37](../decisions.md)). Only Ascension Worlds has the rule: a copy of it, with the two checks added, in a `zz_` file: game rules go to the last file by name. The legendary leader check Ascension Worlds comments out on purpose stays out ([decision 32](../decisions.md)) |
| 25 | Lines in Planetary Diversity's, Ascension Worlds' and More Arcologies' translations the game can't read: a quote missing or stray, text with no key, or text pasted in after its own key. Today one line in each of four German files: two of Planetary Diversity's, one of Ascension Worlds' and one of More Arcologies' | Each broken file whole, at its own path, with the lines mended. The keyless line takes the key the mod's English file has in its place, or is taken out if the file has that key elsewhere ([decision 39](../decisions.md)). A file whose line no rule mends is skipped |
| 26 | More Events Mod's Under the Blanket story picks its scientist with no check that the game lets them take a normal trait, so an autocracy's ruler or heir loses the trait its ending gives: Substance Abuser, Archaeologist or Adaptable. It also starts for Fallen Empires, on the worlds they own from the start | Copies of `mem_under_blanket.1` and `.2`, in an `events/` file whose name starts `!!_`. Each of `.2`'s 14 scientist picks gets the game's `can_leader_get_normal_trait_trigger`, the trigger its rule calls. `.1` starts only for `is_country_type = default`, as the game's Strange Worlds colony events do ([decision 40](../decisions.md)) |
| 27 | Planetary Diversity's copy of the Aquatic trait predates 4.5.2, so the AI doesn't value it for species with Wet Climate Mods (`trait_cyborg_climate_adjustment_wet`), as the game's AI now does | A copy of Planetary Diversity's trait, in a `!!_` file and a `zz_` file ([decision 71](../decisions.md)), with the game's `ai_weight` in place of its own. Planetary Diversity's planet classes and checks stay. Only while its weight differs from the game's by that trait alone ([decision 42](../decisions.md)) |
| 28 | Smarter Hyper Relays (shrimpAI) replaces the game's Hyper Relay with a copy from before 4.5.2. Its surveyed-system check lacks the game's clause for a system with your own waystation, so a Nomadic empire can't build one at its waystation until it has surveyed every planet there | A copy of shrimpAI's Hyper Relay, in a `zzzz_` file: megastructures go to the last file by name. Each custom tooltip in its `possible` gets the game's clauses it lacks, matched by fail text. Today that's the one waystation clause. It also gets the game's 4.6 `station_modifier` and `triggered_station_modifier`, its Ideological Push, after the block before them in the game's, if it lacks them: shrimpAI 2.0.12 has both. shrimpAI's own changes, such as its wild space clauses and its AI weight, stay ([decisions 45](../decisions.md) and [68](../decisions.md)) |
| 29 | Starbase Extended 3.0's Asteroid Mining checks for a `mining_manager` building, and its Space Foundry and Space Factory for `assembly_line_manufacturing`. Nothing defines either, so their bonuses never apply, and the game logs 5 errors each run | Copies of the three modules, in a `zz_` file: starbase modules go to the last file by name. Each check names Starbase Extended's own building of that kind: Mining Experts, which needs Asteroid Mining, and Chain Manufacturing, which boosts alloys and consumer goods ([decision 46](../decisions.md)). A name that's defined later is left alone |
| 30 | Starbase Extended 3.0's starbase window, from July, replaces UI Overhaul Dynamic's 4.5 copy. It lacks the Orbital Ring → planet button (`open_planet`), the design name, the window's title and two lists' scrollbars, and the game logs 2 errors each run | Starbase Extended's `interface/zzz_sbx_3_0_starbase_view.gui`, emptied, so UI Overhaul Dynamic's windows are used again. Then a copy of UI Overhaul Dynamic's `starbase_view` window and its slot, in a `zzzz_` file that sorts after every file defining them. The slots take Starbase Extended's sizes: 34 px, 7 to a row, icons at 0.6, so all 21 module and building slots fit. Upgrade and Station Details swap places as in Starbase Extended, so Upgrade isn't just above Dismantle. Only while Starbase Extended's window lacks some of UI Overhaul Dynamic's elements. The swap is skipped if UI Overhaul Dynamic's header changes ([decision 47](../decisions.md)) |
| 31 | Starbase Extended 3.0's starbase models are old copies of the game's. 180 of its 397 copies differ from 4.5's, and they win, so starbases lose 79 death explosions, 65 lights and 16 aquatic water surfaces. Its own lines ask for 8 hum sounds, 3 particle effects and 3 `.anim` files nothing defines, and an idle animation 7 synthetic meshes lack. Its larger sizes ask for attach points `part4`–`part7` that many meshes lack. About 30 log entries each run | Its 19 model files, rebuilt at their own paths. A model it copies is the game's 4.5 one, with Starbase Extended's own additions: its gun-slot attach points, and effects and sounds the game's model has none of. Where both have one, on the same node or in the same state, Starbase Extended's is the game's older one, so the game's stays. Its new Stronghold and HQ models on a Citadel's mesh are built on the game's Citadel. A sound, particle or animation nothing defines is left out. Each starbase model gets the attach points its size asks for and its mesh lacks, at its centre, as Starbase Extended places its gun slots. 54 game models need them too, in a `zz_` file that sorts last ([decision 48](../decisions.md)) |
| 32 | Six of Starbase Extended 3.0's modules have two `potential` blocks, and its orbital ring hangar bay two `ai_weight` blocks: the game keeps one, so conditions are lost (6 errors). `financial_space_center`'s `potential` has `category = starbase_buildings`, which isn't a trigger (2). Ten buildings' `potential` scopes to the starbase's system, which an arkship's starbase lacks (3 in play). Its hangar bay predates 4.5: no hangars, energy upkeep for bio-ship empires | Starbase Extended's two module files and its buildings file, whole at their own paths, so the game never reads the duplicate blocks. Each object's checks are mended: the blocks merged into one, the `category` line taken out, `exists = solar_system` first. The hangar bay gets the game's two hangar sets, its tooltips, and its two upkeeps, food for bio-ship empires, in place of Starbase Extended's one, which is the game's for other empires. Its own cost, limit and platforms stay. Any of its copies of the game's objects gets the game's 4.6 Ideological Push blocks it lacks: today the Offworld Trading Company's `station_modifier`. A module fix 29 copies is left to it ([decisions 49](../decisions.md) and [68](../decisions.md)) |
| 33 | Starbase Extended 3.0's orbital ring shield and armour modules name sections nothing defines, so they have no section (2 errors) | `SHIELD_ORBITAL_RING_SECTION` and `ARMOR_ORBITAL_RING_SECTION`, as copies of its ring anchorage section, as its starbase shield and armour modules use its anchorage. Each only while a module uses it and nothing defines it ([decision 50](../decisions.md)) |
| 34 | Starbase Extended 3.0's 19 copies of the game's starbase sizes predate 4.5: their size and combat size are the old values, they have no map icon, the orbital rings lack `is_orbital_ring`, and the Ion Cannon can be built at a waystation or arkship | Copies of its sizes in a `zzzz_` file, with the game's 4.5 values for eight fields, the game's 4.6 `ideological_push_mult` in their `modifier`, and the game's construction conditions they lack. Its own hit points, armour, costs and slots stay. Its Stronghold and HQ take the Citadel's values. A variable its file uses but doesn't define takes the one value the other ship size files give it, as fix 3 does ([decisions 51](../decisions.md) and [68](../decisions.md)) |
| 36 | Six of More Events Mod's specimen descriptions name a planet with `[From.From.GetName]` (`[From.From.From.GetName]` for the datacore). A specimen keeps only its event's scope, the science ship, so the name is blank in the Grand Archive and logs `Unknown promotion From` | A `localisation/english/replace/` file with the six lines, each the winning text with the name swapped for a few words: "a lifeless planetoid", "a world of long-dead civilizations", "alien ruins", "an ancient satellite", "a living asteroid", "a disguised planet". A line More Events Mod has reworded is skipped ([decision 52](../decisions.md)) |
| 37 | Stellar AI and More Arcologies each replace the game's Archaeostudies Faculty, and Stellar AI's `~stellarai_…` file sorts after More Arcologies' `zzz_…` one. Stellar AI raises its AI weight. More Arcologies gives its Relic World bonuses, +0.25 minor artifacts per biologist and +25% archaeostudies research speed, to planets with its Archeotech Preserve zone, and that's lost | Stellar AI's faculty in a `~~_` file, with each block More Arcologies changed from the game's: its two Relic World checks, each an `OR` with the zone. Only while Stellar AI's copy of each such block is still the game's, so neither mod's change is lost ([decision 53](../decisions.md)) |
| 38 | More Events Mod's Ancestors' Grudge picks the leader for a relic's trait with no check that the game lets them take a normal trait. In a gestalt empire it can pick a councilor, and the relic's owner gets no trait | More Events Mod's `common/inline_scripts/mem_ancestors_grudge/random_leader.txt`, whole at its own path: an inline script is replaced as a whole file, and the patch loads last. Each of its 4 picks, the relic planet's governor and `leader_1`–`3`, gets the game's `can_leader_get_normal_trait_trigger`, as fix 26's do ([decision 57](../decisions.md)). Event `mem_ancestors_grudge.45` always keeps a scrap or archeotech option, so the story still ends if no leader is left |
| 40 | More Events Mod's Astral Tales event `mem_astral_tales.8` gives the ruler a 33% chance of Substance Abuser with no check that the game lets them take a normal trait. An autocracy's ruler can't, so the option's tooltip offers a risk that can't happen, and the log has `rules_leader_cannot_get_normal_trait` | A copy of the event in a `!!_` file, with the game's `can_leader_get_normal_trait_trigger` in the `limit` on the ruler before the roll, as fix 26 does. An autocracy's ruler is then offered no roll ([decision 59](../decisions.md)) |
| 41 | Stellar AI adds an AI-only guard to the four Gaia Seeders' `allow`: no new one, or upgrade, while the empire is short of exotic gases. Planetary Diversity's copies add its four extra gaia world types. Whichever mod's file sorts last drops the other's change: Stellar AI's `~stellarai_government_buildings.txt` since 0.14.1, which destroys a Gaia Seeder on Planetary Diversity's extra gaia worlds and stops one being built there | Planetary Diversity's four copies in a `~~_` file, each with every block Stellar AI changed from the game's or added: its `allow`. Fix 37's merge with the mods the other way round, and a block the game lacks is added after the one it follows in Stellar AI's copy. Built whichever of the two mods wins. Each Gaia Seeder is left out on its own if another mod wins it, or both mods change the same block ([decision 60](../decisions.md)) |
| 42 | Planetary Diversity ships a whole copy of the game's `10_species_traits_cyborg.txt`. Its copy of 4.5.3's Volcanic Climate Mods (`trait_cyborg_climate_adjustment_volcanic`) is the game's, bound to `pc_volcanic` alone, so Planetary Diversity's ash and magma worlds aren't covered, as its other three Climate Mods cover its worlds of their climates | Planetary Diversity's trait, or the game's while it has none, in a `!!_` file and a `zz_` file, as for fix 27, also covering the planet classes Planetary Diversity's `pd_is_volcanic` counts: ash and magma worlds. Each of Wet, Dry and Cold Climate Mods in use without it as an opposite is copied with it added. Adapted Habitability stays on `pc_volcanic`, the one class the game's rule names. Left out once another mod ships the trait, or Planetary Diversity's covers its worlds and every opposite lists it ([decision 61](../decisions.md)) |
| 43 | Real Space 4.0 ships a whole copy of the game's `00_star_classes.txt` from before 4.5.3, so 4.5.3's four-star classes, `sc_quaternary_1` and `sc_crisis_quaternary_1`, are missing. Each of the game's `is_quaternary_star` checks, and its Vacuum Flower relic, logs them as unknown at load (53 entries) | The game's two classes, unchanged, in a file of their own. Neither spawns on its own. Fix 48 adds Stewart's Resolve, which uses them. Left out once the playset defines both, or if a planet class they name is missing ([decision 63](../decisions.md)) |
| 44 | Starbase Extended 3.0's copy of the game's `ship_uses_starbase_components` wins over the game's. It names 21 of ACoT's sizes, which no mod in the playset defines, and the game logs each at every one of the trigger's 61 uses: 1,708 entries at load, with 1.3.6's 28. Until 1.3.7 it also named the game's three tier-3 arkships, so a tier-3 arkship was offered the game's starbase combat computers, which lack all 22 arkship actions, and its starbase reactors | A copy of Starbase Extended's trigger, in a `zz_` file: scripted triggers go to the last file by name. Each `is_ship_size` line in its `OR` naming a ship size no ship size file in the playset defines is taken out, and any the game's `is_arkship_ship` lists, should they come back. Its own sizes stay, and ACoT's do with ACoT. Left out once Starbase Extended's trigger isn't the one in use, or names neither ([decision 64](../decisions.md)) |
| 45 | 4.6 renamed the game's scripted triggers `has_megacorp` and `has_not_megacorp` to `has_megacorp_dlc` and `has_not_megacorp_dlc`, without a line in its notes. Real Space's Chors Compass, the Caravaneers' home system, has odds only through `has_megacorp`, so it never spawns. Diverse Rooms' five prescripted empires use both old names for `playable` | A scripted trigger file that defines each old name a mod still uses as a call to the game's new one. Only the game's names, so no mod's work is shipped. Left out once no mod uses an old name, or a mod defines it ([decision 67](../decisions.md)) |
| 46 | Real Space 4.0 ships a whole copy of the game's `gfx/FX/pdxmesh.shader` from before 4.6, with its own effects at the end. It lacks 7 of the game's effects. 4.6's Unbidden ships and anchor stations use four of them, `PdxMeshExtraDimensionalShipUpdated` and its skinned and shadow forms, so they load with no model: the error log has "Failed to create material" for each | Real Space's whole file, at its own path, with each effect the game's file has and it lacks added at its end, unchanged. Real Space's own effects stay. The code they call is in the game's `pdxmesh_ship.fxh` and `standard_vertex.fxh`, which Real Space's file includes. Left out once Real Space's file has every effect the game's has, or if an effect calls code Real Space's file can't reach ([decision 73](../decisions.md)) |
| 47 | Real Space 4.0 ships a whole copy of the game's `federations_initializers.txt` from before 4.6. With Willpower, 4.6 makes the Scion origin's Fallen Empire Absolute Materialist or Absolute Spiritualist, in an `if` at the start of its `create_country` effect. Real Space's `scion_fallen_1` and `scion_fallen_2` lack it | Real Space's whole file, at its own path, with the game's `if` added at the start of the effect of the country with the same country flag in each of the two systems. Nothing else in it changes. Not a copy of the two systems: the game would then reject every system after Real Space's copy of `scion_fallen_1` in its file, five systems in all, among them the Shattered Ring origin's home system ([decision 74](../decisions.md)). A system Real Space no longer wins, or whose copy has the shift, is left out ([decision 73](../decisions.md)) |
| 48 | Real Space 4.0 ships a whole copy of the game's `special_system_initializers.txt` from before 4.5.3, so 4.5.3's Stewart's Resolve, a four-star system with an energy deposit on each star, never spawns. Real Space's Dyson sphere and ring world block multiple-star systems with its own `is_trinary`, which counts three stars at most | The game's `stewarts_resolve_system`, unchanged, in a file of its own: its sizes and orbits are within those Real Space's own trinary systems use. Its star class is the playset's, or the game's that fix 43 adds. Real Space's `is_trinary`, with `is_quaternary_star = yes` added to its `OR`, in a `zzzz_` file: scripted triggers go to the last file by name. Real Space's Dyson swarm checks the game's `is_trinary_star`, which is left alone, so a swarm can still be built there. Left out once the playset defines the system, or a planet class or deposit it names is missing. The trigger part is skipped on its own once Real Space's counts four stars ([decision 62](../decisions.md)) |
| 49 | Real Space 4.0 ships a whole copy of the game's `18_dyson_swarm.txt` from before 4.6.1. Its first Dyson Swarm's `tooltip_system_filter` lacks 4.6.1's `system_has_dyson_sphere = no`, so the swarm's tooltip still lists systems with a Dyson Sphere among the best places to build one. Building there is allowed in the game and in Real Space alike | A copy of Real Space's `dyson_swarm_1`, in a `zzzz_` file: megastructures go to the last file by name. Its filter gets the game's `system_has_dyson_sphere` line, after the game's line before it. Real Space's own star checks stay, such as `is_paired` and its extra star classes, and its other two tiers are left alone: they have no filter. Left out once the swarm isn't Real Space's, or its filter has the line ([decision 75](../decisions.md)) |
| 50 | More Events Mod's `mem_surveyor.3` runs on `on_first_contact` with its Surveyor probe, for any country, and fires the game's first-contact story `story.7`. The game fires that story only for a normal empire. Each of its options needs an ethic or one of two civics, so a pirate who meets the probe has none: `story.7 has no valid options` (2 entries) | A copy of the event in a `!!_` file, with its call to `story.7` wrapped in `if = { limit = { is_country_type = default } }`, as the game's own `action.635` checks. The rest of the event stays, so other country types still flag the probe as seen and can be contacted later, as More Events Mod chose. Left out once the event fires no `story.7`, or checks the country type in its trigger or the call's option ([decision 76](../decisions.md)) |
| 51 | 4.6.2 split the game's `create_ratling_species_effect` into a Ketling effect and `create_racket_species_effect`, and its own Caravaneer system calls the new name. Real Space 4.0 ships a whole copy of that file from before 4.6.2 and still calls the old name, which nothing defines now, so the Caravaneers' third fleet, the Racket, gets no species | A scripted effect file that defines each old name a mod still uses as a call to the game's new one, as fix 45 does for triggers. Only the game's names, so no mod's work is shipped. Left out once no mod uses an old name, or a mod defines it ([decision 77](../decisions.md)) |
| 52 | 4.6.2 raised `tech_housing_2`'s housing on the hive and machine city districts from 100 to 200, so gestalt empires get 300 from the techline, not 200. More Arcologies ships a whole copy of the game's `00_urban_districts.txt` from 4.6.1, with its own names added to `district_city` only. Its `district_hive` and `district_nexus` keep the old 100 | The game's copy of each urban district whose More Arcologies copy differs from it only in a housing tech bonus, unchanged, in a `zz_` file: districts go to the last definition. Today `district_hive` and `district_nexus`. Only the game's text is shipped. A district More Arcologies changes beyond its housing is left to it. Left out once More Arcologies' copies have the game's housing ([decision 77](../decisions.md)) |
| 54 | More Events Mod's War Zone astral rift calls the game's `astral_thread_large_reward` straight in the `after` block of four events, `mem_rift_warzone.60`, `.71`, `.80` and `.81`. An `after` block runs in the rift's scope, and the reward gives a country astral threads, so it does nothing there. The game's own rift events, and More Events Mod's other reward calls, are inside `explorer = { }`. 4.6.2 logs each call at game start (24 entries) | A copy of each such event in a `!!_` file, with each reward call in its `after` block moved into `explorer = { }`. The rest of each event stays. Found by scanning More Events Mod's rift events, so a new one is covered too. Left out once no rift event calls a reward straight in `after` ([decision 78](../decisions.md)) |

### Notes

- **Fix 2 gets back three guns, not four.** Starbase Extended's slots stop
  at `_12`, not `_20` as the third run's report says.
- **Fix 5 matches stars by name.** The game's `sol_neighbor_t2` is Procyon,
  so it becomes Real Space's `procyon_mediumsector`, not Sirius. Before
  copying, the fix checks that both systems have the same `name`.
- A fix that ships a whole file only does so while that file still comes
  from the expected mod or the game. Otherwise it could undo another mod's
  newer copy. A fix that copies one event does the same: More Events Mod's
  copy must be the one the game uses.
- **Fixes 11, 12, 26, 40, 50 and 54 copy whole events**, and the game then has two
  events with one id. More Events Mod's copy is still loaded, but never
  used. Fixes 18, 19, 27, 28, 29, 34, 37, 41, 42, 44, 48, 49 and 52 do the same
  for traits, a rule, megastructures, starbase modules, starbase sizes,
  buildings, scripted triggers and districts.
- **No fix copies a system.** A second copy of a system makes the game reject
  every system after it in its file, so fix 47 ships Real Space's whole file.
  `plan()` leaves out any fix whose files would define a system another file
  defines ([decision 74](../decisions.md)).
- **Fix 18 copies only traits in use.** Three of More Events Mod's six
  are commented out, so it copies the other three.

## Check in game

**Fixes 1–7 cleared every log entry they aimed at**, in the
[fourth run](../reports/cold-steel-mix/2026-10/2026-10-03-errors-run-4.md) and, for
fix 4, the [solid-background run](../reports/cold-steel-mix/2026-10/2026-10-03-solid-background.md).
Later runs found none back.

**Fix 25 cleared every localisation error Cold Steel's health check listed**:
Planetary Diversity's and More Arcologies' 7, and Ascension Worlds' 10.
Cold Steel's health check passes.

These weren't seen in game yet:

- More Events Mod's War Zone rift gives astral threads at the end of
  `mem_rift_warzone.60`, `.71`, `.80` and `.81`, and the log has no
  `Wrong scope for effect 'add_resource'` from `mem_wargames.txt` at game
  start (fix 54). Not yet seen.
- The bureaucrats' unity line in a planet's tooltip names the job, and the
  error log has no `GetAdministratorPluralWithIcon` (fix 10).
- Planets look right at every system zoom step (fix 4).
- A Dyson sphere, quantum catapult, Starlit system and Voidspawn storm in a
  newer style look the right size next to the older styles (fix 1).
- An Inquisitor empire's ring world and city planet have their models, at
  System Scale's size (fix 1). The log has no missing `crusader_01_` planet
  entity: **seen** in the
  [two years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-two-years-4.6.0.md#the-patchs-fixes)
  run.
- The Caravaneers' home system, Chors Compass, spawns with Megacorp, and the
  log has no unknown `has_megacorp` trigger (fix 45). The log half was
  **seen** in the
  [two years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-two-years-4.6.0.md#the-patchs-fixes)
  run, in a galaxy without the Caravaneers.
- A starbase, orbital ring and Offworld Trading Company show Ideological
  Push in their modifiers (fixes 32 and 34). So does a Hyper Relay, from
  shrimpAI's own copy since 2.0.12.
- The game uses the patch's copy of each event, not More Events Mod's
  (fixes 11 and 12). The log has one notice for each, `an event with id
  [mem_scfe_ziaskehorn.1] already exists!` and the same for
  `mem_stuck_in_glacier.22`, naming More Events Mod's file. That's the check
  that the patch's copy won: the
  [4.5.2 first run](../reports/cold-steel-mix/2026-10/2026-10-07-4.5.2-first-run.md#the-patchs-fixes)
  had both. Both events are rare: the Ziaskehorn roll is 1 in 10 on a
  molten or volcanic survey after year 20, and the Iron Fist leader 1 in 4
  when the robot is brought online. A new save with the `discovered_ziaskehorn` flag should have the
  dig site too.
- A Large Mega Bombard on space fauna fires in combat (fix 16).
- A lithoid species with Lithoid Budding on a Massive Crater gets the full
  bonus (fix 19). Which copy of a trait 4.6 keeps hasn't been checked, so
  the patch ships each trait twice, first and last
  ([decision 71](../decisions.md)).
- A consecrated world can't be terraformed (fix 19).
- More Events Mod's Under the Blanket story gives its scientist the trait its
  ending names, even in an autocracy, and a Fallen Empire never starts it
  (fix 26). The log has no `rules_leader_cannot_get_normal_trait` for
  `mem_under_blanket.txt`, and two duplicate event notices name More Events
  Mod's file, for `mem_under_blanket.1` and `.2`, as for fixes 11 and 12.
- In a Megacorp with Unemployment Benefits, an unemployed pop's upkeep is 2
  consumer goods, not 2 per species trait (fix 18). Since 4.6 the log has
  a duplicate notice for each copied trait, naming the copy read last, but
  not which copy won.
- An AI cyborg species with Wet Climate Mods can gain Aquatic when it
  modifies its genes (fix 27). It's rare, and only AI empires' choices
  change. As for fix 18, the log can't show which copy won.
- A Nomadic empire can build a Hyper Relay in a system where it has its own
  waystation and some planets aren't surveyed (fix 28). A system it has
  surveyed already worked without the fix.
- A citadel's starbase window shows all 21 module slots and 21 building
  slots, Upgrade sits bottom-left with the next level's name, and Station
  Details top-right (fix 30). **Seen** on a Starport in the
  [Starbase Extended back](../reports/cold-steel-mix/2026-10/2026-10-10-starbase-extended-back.md)
  run: every slot showed and nothing looked wrong. Still to see on a
  Citadel. An Orbital Ring's window has the button back to its planet, and
  the log has no `open_planet` or `design_name`. Watch a slot under
  construction: Starbase Extended's progress bar keeps its full
  size in the smaller slot, so it may hang into the row below.
- A destroyed starbase explodes, aquatic and toxoid starbases hum with the
  game's sounds, and toxoid starbases' lights glow (fix 31). The log has no
  `amb_aquatic_starbase_hum`, `amb_toxoid_starbase_hum`, `toxoid_01_ship_light_effect`,
  `does not have an animated mesh`, `fallen_empire_0…_citadel_idle.anim` or
  `has no attach point named part…`. Sections on the added attach points sit
  at the starbase's centre, so look at a humanoid Starport for any that
  stick out oddly.
- A bio-ship empire's orbital ring hangar bay costs food, and its tooltip
  lists the scout hangar (fix 32). An arkship's starbase lists its
  buildings, and the log has no `solar_system` error from
  `sbx_3_0_starbase_buildings.txt`, and no `Duplicate trigger` (fix 32). The
  log half was **seen** in the
  [ten years](../reports/cold-steel-mix/2026-10/2026-10-10-ten-years.md) run.
- An orbital ring's shield or armour module shows a section, and the log has
  no `SHIELD_ORBITAL_RING_SECTION` (fix 33).
- Starbases have their map counter icons, and the Ion Cannon can't be built
  at a waystation (fix 34).
- A More Events Mod specimen in the Grand Archive, such as the Hologenerator
  Unit, says where it was found, with no blank (fix 36). The log has no
  `Unknown promotion From` for `From.From.GetName]`.
- An Archaeostudies Faculty on a planet with More Arcologies' Archeotech
  Preserve zone gives its biologists minor artifacts, and the empire's
  archaeostudies research speed from it is +50%, not +25% (fix 37). The log has a third duplicate
  object notice for `building_archaeostudies_faculty`, naming the patch's
  file. That's the check that the patch's copy won. The log half was
  **seen** in the
  [thirty-two years](../reports/cold-steel-mix/2026-10/2026-10-11-thirty-two-years.md#the-patchs-fixes)
  run, in a save started before the fix.
- A More Events Mod Ancestors' Grudge relic gives its leader the relic's
  legendary trait, in a hive mind too (fix 38). The log has no
  `rules_leader_cannot_get_normal_trait` for
  `mem_ancestors_grudge_scripted_effects.txt`. The log has no notice for an
  inline script, so it can't show which copy won.
- More Events Mod's Astral Tales, in an autocracy, offers no Substance Abuser
  roll for the ruler when you take "It's all just a game?!" (fix 40). The log
  has no `rules_leader_cannot_get_normal_trait` for `mem_astral_tales.txt`,
  and a duplicate event notice for `mem_astral_tales.8` names More Events
  Mod's file, so the patch's copy wins.
- The log has no `story.7 has no valid options` after More Events Mod's
  Surveyor probe meets pirates (fix 50), and a duplicate event notice for
  `mem_surveyor.3` names More Events Mod's file. The
  [ten years on 4.6.1](../reports/cold-steel-mix/2026-12/2026-12-05-ten-years-4.6.1.md#the-pirates-first-contact)
  run had 2. The notice was **seen** in the
  [five years on 4.6.2](../reports/cold-steel-mix/2026-12/2026-12-10-five-years-4.6.2.md#the-patchs-fixes)
  run.
- A cybernetic species can take Volcanic Climate Mods, and not beside Wet,
  Dry or Cold Climate Mods. It gets 50% habitability on volcanic, ash and
  magma worlds, and Adapted Habitability on volcanic worlds only (fix 42).
  The log has no unknown `trait_cyborg_climate_adjustment_volcanic` or
  `@cyborg_hab_preference_volcanic`. As for fix 18, the log can't show
  which copy won. The log half was **seen** in the
  [two years on 4.5.3](../reports/cold-steel-mix/2026-11/2026-11-04-two-years-4.5.3.md#the-patchs-fixes)
  run.
- Loading logs no `Failed to deferred read key reference` for
  `sc_quaternary_1` or `sc_crisis_quaternary_1` (fix 43). The
  [two years on 4.5.3](../reports/cold-steel-mix/2026-11/2026-11-04-two-years-4.5.3.md#real-space-and-the-four-star-classes-53)
  run had 53.
- The log has no `acot_` sizes (fix 44). The log's duplicate notice for
  `ship_uses_starbase_components` names the patch's file, so its copy wins.
  The notice was **seen**
  in the [two years as a Nomadic empire](../reports/cold-steel-mix/2026-11/2026-11-21-two-years-nomadic.md#the-patchs-fixes)
  run, and the missing `acot_` sizes in the
  [two years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-two-years-4.6.0.md#the-patchs-fixes)
  run.
- Loading logs no `Failed to create material with shader
  PdxMeshExtraDimensionalShipUpdated` or `Pdx mesh type with no meshes` for
  `extra_dimensional_01`, and the Unbidden's ships and anchor stations show
  when they arrive (fix 46). The log half was **seen** in the
  [four years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-four-years-4.6.0.md#the-patchs-fixes)
  run. A shader that doesn't compile would show as
  black or missing models anywhere Real Space's or the game's mesh effects
  are used, so look at a planet's rings too, which use Real Space's own.
- A Scion empire's Fallen Empire overlord is Absolute Materialist or Absolute
  Spiritualist with Willpower (fix 47). The log has no `An initializer called
  … already exists` and no `Unexpected token` for
  `federations_initializers.txt`: the
  [four years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-four-years-4.6.0.md#fix-47-and-real-spaces-file)
  run, with the fix's first version, had 7. The log half was **seen** in the
  [two years with fix 47's whole file](../reports/cold-steel-mix/2026-11/2026-11-24-two-years-4.6.0-fix-47.md)
  run, where two of the five systems the first version lost spawned.
- Stewart's Resolve can appear in a large galaxy, as four stars with an
  energy deposit each, and a Dyson sphere or ring world can't be built there
  (fix 48). It spawned in the
  [four years on 4.6.0](../reports/cold-steel-mix/2026-11/2026-11-24-four-years-4.6.0.md#the-patchs-fixes)
  run, by the save's `system_initializer_counter`, and wasn't looked at on
  screen.
- A Dyson Swarm's tooltip lists no system that has a Dyson Sphere (fix 49).
  The log's duplicate notice for `dyson_swarm_1` names the patch's file, so
  its copy wins. The log half was **seen** in the
  [ten years on 4.6.1](../reports/cold-steel-mix/2026-12/2026-12-05-ten-years-4.6.1.md#the-patchs-fixes)
  run.
- The Caravaneers' third fleet, the Racket, has its cybernetic Ketling
  species, and the log has no unknown `create_ratling_species_effect`
  (fix 51). Not yet seen.
- A hive mind's or machine empire's city district gives 300 housing with
  both housing techs, not 200 (fix 52). The log's duplicate notices for
  `district_hive` and `district_nexus` name the patch's file, so its copies
  win. The log half was **seen** in the
  [five years on 4.6.2](../reports/cold-steel-mix/2026-12/2026-12-10-five-years-4.6.2.md#the-patchs-fixes)
  run.
