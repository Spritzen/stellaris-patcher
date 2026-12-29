# Cold Steel Mix patch: Workshop patch notes

**Every upload of the patch to the Workshop, newest first, with the notes
shown on its Change Notes tab.** The next notes cover what changed since the
newest upload here. [patch-notes.md](../patch-notes.md) says how to write
them.

- **Uploaded** is Steam's time, in the user's time zone (+0100 in October
  2026, +0000 from 25 October). The container runs in UTC, so the version, the build's UTC date,
  can be the day before.
- **Built from** is the commit on `main` the build came from: the last merge
  before the upload.
- The text is as pasted into Steam, plain text with no BBCode
  ([patch-notes.md](../patch-notes.md#the-steps), step 5). The notes up to
  10 October, 15:57 were rewritten in this shape on 11 October and pasted
  again with Steam's Edit.
- The history starts at the 4.5.2 update. Earlier uploads weren't copied.

## 29 December 2026, 21:53

Built from `4f30813`, with the change to fix 26 after the thirty years
report, which wasn't merged yet: the new scientist's species, and when the
option is offered. The patch has 69 files.

```text
2026.12.29

Checked with Stellar AI 0.21.9. One fix improved: More Events Mod's Under the Blanket story.

More Events Mod
In Under the Blanket, the option to send a new scientist now gives that scientist your empire's main species. Without a species, the game refused to create them.
That option now appears only when you have no suitable scientist of your own to send. Before, it was nearly always offered.
```

## 20 December 2026, 12:02

Built from `6fe4803`, with the changes after the Real Space 4.0.13 update
check, which weren't merged yet: fixes 43, 46, 47, 49 and 51 dropped after
Real Space 4.0.13, fix 1's Inquisitor models dropped after System Scale
1.8.10, fix 45's Real Space part dropped, and fix 55 for Ships in Scaling
1.20. The patch has 69 files.

```text
2026.12.20

Checked with Real Space 4.0.13, System Scale 1.8.10, Ships in Scaling 1.20 and Stellar AI 0.21.6. Real Space and System Scale now carry six of the patch's changes themselves, so the patch drops them. One new fix: Ships in Scaling's titan ranges.

Real Space - Ships in Scaling
Ships in Scaling 1.20 shrinks the collateral damage of titans, Ion Cannons and arkships to about a sixth of the game's range. The game's ranges won over its values, and now its values apply.

Real Space 4.0
Real Space 4.0.13 now does these itself, so the patch no longer changes them:
Four-star systems have their star classes, as in 4.5.3.
The Unbidden's ships and anchor stations have models, as in 4.6.
The two Scion Fallen Empires get their Absolute ethic with Willpower, as in 4.6.
The Caravaneers' home system can spawn, and their third fleet, the Racket, gets its species, as in 4.6.2.
The Dyson Swarm no longer lists systems with a Dyson Sphere among the best places to build one, as in 4.6.1.

Real Space - System Scale
System Scale 1.8.10 now has models for the Inquisitor style's ring worlds and city planet, so the patch no longer adds them.
```

## 10 December 2026, 22:05

Built from `43a2abe`: fix 54, fix 53 and the Stellar AI trade policy line
dropped after Stellar AI 0.21.3, and fix 52's variable defined once. The
patch has 75 files.

```text
2026.12.10

Checked with Stellar AI 0.21.3, which now carries two 4.6.2 changes itself. One new fix: More Events Mod's War Zone astral rift.

More Events Mod
The War Zone astral rift gives its astral thread rewards at four of its steps. They went to the rift, not to the empire exploring it, so those steps gave nothing.

Stellar AI
Stellar AI 0.21.3 gives volcanic worlds the exotic gas zone in their mining district itself, so the patch no longer adds it.

Known issues
None. Stellar AI 0.21.3 lets an empire that adopts Expanding the Dialectic pick Mutual Aid, as in 4.6.2.
```

## 10 December 2026, 07:00

Built from `080be00`: fixes 51, 52 and 53 for Stellaris 4.6.2, and the
Stellar AI trade policy line in Known issues. The patch has 75 files.

```text
2026.12.10

Updated for Stellaris 4.6.2, and checked with Stellar AI 0.21.2. Three new fixes bring back 4.6.2 changes that older copies in Real Space, More Arcologies and Stellar AI undo.

Real Space 4.0
The Caravaneers' third fleet, the Racket, gets its species again. Real Space calls the game's species effect by its name before 4.6.2.

Planetary Diversity - More Arcologies
Hive and machine city districts get 300 housing from the housing techs, not 200, as in 4.6.2.

Stellar AI
Volcanic worlds can take the exotic gas zone in their mining district, as in 4.6.2.

Known issues
Stellar AI's trade policy predates 4.6.2, so an empire that adopts Expanding the Dialectic can pick Mutual Aid only as a Worker Cooperative. Gestalt adopters keep the game's logistics option.
This is left to its author.
```

## 5 December 2026, 17:54

Built from the work merged as `0fb40cb`: fixes 49 and 50, and fixes 28
and 44 reworded after Smarter Hyper Relays 2.0.12 and Starbase Extended
1.3.7. The build came before the merge, from the same files. The patch has
72 files.

```text
2026.12.05

Updated for Stellaris 4.6.1, and checked with Stellar AI 0.21.1, Starbase Extended 1.3.7, Smarter Hyper Relays 2.0.12, More Events Mod and Planetary Diversity's updates of 29 November. Two new fixes: Real Space's Dyson Swarm and More Events Mod's Surveyor probe.

Real Space 4.0
The Dyson Swarm no longer lists systems with a Dyson Sphere among the best places to build one, as in 4.6.1.

More Events Mod
The Surveyor probe no longer starts the game's first-contact story for pirates, who have no option to pick in it.

Starbase Extended 3.0
Starbase Extended 1.3.7 now keeps tier-3 arkships' own combat computer and reactor itself, so the patch no longer changes them. The patch still keeps its ACoT ship sizes from filling the error log when ACoT isn't loaded.

Smarter Hyper Relays (shrimpAI)
Smarter Hyper Relays 2.0.12 now gives Hyper Relays 4.6's Ideological Push itself. The patch still lets Nomadic empires build one at their own waystation before surveying the whole system.
```

## 25 November 2026, 18:56

Built from `89e6ef7`, with the Left to the authors line dropped. That
change wasn't merged yet. The patch's 69 files are the same as the 24
November, 22:20 upload's. Only the version and the description changed.

```text
2026.11.25

No change in game. UI Overhaul Dynamic's update of 25 November added the Ideological Border Mode toggle to its bottom bar, so the patch's one known issue is gone.
```

## 24 November 2026, 22:20

Built from the work merged as `204db90`: fixes 46, 47 and 48, with fix 47
shipping Real Space's whole file. The build came before the merge, from the
same files.

```text
2026.11.24

Three more fixes for Real Space 4.0 on Stellaris 4.6.0: the Unbidden have their models again, the Scion Fallen Empires get their Absolute ethic, and Stewart's Resolve can spawn.

Real Space 4.0
The Unbidden's ships and anchor stations have their models again. Real Space's graphics file lacked the shader 4.6 gave them.
With Willpower, the Fallen Empire of a Scion empire is Absolute Materialist or Absolute Spiritualist, as in 4.6.0.
Stewart's Resolve, 4.5.3's four-star system, can spawn, as in 4.5.3. Dyson spheres and ring worlds can't be built there, as in the game.

Known issues
UI Overhaul Dynamic's bottom bar has no toggle for 4.6's Ideological Border Mode. The ideology map mode itself is there.
This is left to its author.
```

## 24 November 2026, 20:30

Built from `64ed2f4`.

```text
2026.11.24

Updated for Stellaris 4.6.0 "Corona Borealis" and Willpower, and checked with Stellar AI 0.21, UI Overhaul Dynamic's 4.6 update, Planetary Diversity's 4.6 updates and More Events Mod 2.20.0. Starbases and Hyper Relays give 4.6's Ideological Push again, and the Caravaneers' home system can spawn with Real Space.

Starbase Extended 3.0
Starbases and orbital rings give 4.6's Ideological Push, as in 4.6.0. The Stronghold and HQ give the Citadel's.
The Offworld Trading Company gives 4.6's Ideological Push, as in 4.6.0.

Smarter Hyper Relays (shrimpAI)
Hyper Relays give 4.6's Ideological Push, and more with the Networked Movement edict, as in 4.6.0.

Real Space 4.0 and Diverse Rooms
The Caravaneers' home system, Chors Compass, can spawn again. 4.6 renamed the game's Megacorp check that Real Space uses for it.
Diverse Rooms' prescripted empires are offered with or without Megacorp, as they were made to be, under the same renamed check.

Real Space - System Scale
Inquisitor ring worlds and the Inquisitor city planet have models, at System Scale's size. The Inquisitor ring world's last construction stage still has none.

Planetary Diversity
Volcanic Climate Mods also covers Planetary Diversity's ash and magma worlds, as its other Climate Mods cover its worlds of their climates. Planetary Diversity now ships the trait itself.
Sol starts from Planetary Diversity's habitat origin and More Events Mod's Eden Protocol get Alpha Centauri as their first colony neighbour with Real Space.
The patch's changes to Planetary Diversity's, Ascension Worlds' and More Events Mod's traits still apply in 4.6.

Other mods
More Events Mod: its three Progenitor shields cost upkeep again on their own, so the patch no longer needs to.
Planetary Diversity - More Arcologies: its German translation reads again. A line its update left behind is taken out.

Required mods
The patch now also needs Diverse Rooms (All in One). Load this patch last, after every other mod.

Known issues
UI Overhaul Dynamic's bottom bar has no button for 4.6's ideology map mode.
The Unbidden's ships and anchor stations lack the shader their models now use with Real Space 4.0.
Real Space 4.0's two Scion Fallen Empires don't get their Absolute ethic with Willpower, and Fallen Empire homeworlds may get other buildings.
These are left to their authors.
```

## 21 November 2026, 22:23

Built from `edf3554`.

```text
2026.11.21

Updated for Stellaris 4.5.4, and checked with Stellar AI 0.14.4 and Starbase Extended 1.3.6. Tier-3 arkships keep all their actions with Starbase Extended.

Starbase Extended 3.0
Tier-3 arkships keep their own combat computer and reactor, as in 4.5.4. Starbase Extended 1.3.6 offers them starbase combat computers, which have none of an arkship's actions, such as settle, survey or build megastructures, and starbase reactors at half the power.
The game no longer logs about 1,700 errors while loading for the Ancient Cache of Technologies ship sizes Starbase Extended 1.3.6 names. They only exist with that mod, so nothing changes in game.
```

## 4 November 2026, 22:29

Built from `9bf38b8`.

```text
2026.11.04

Updated for Stellaris 4.5.3, and checked with Stellar AI 0.14.3 and Real Space 4.0.12. Cybernetic species can take the new Volcanic Climate Mods with Planetary Diversity.

Planetary Diversity
Cybernetic species can take 4.5.3's new Volcanic Climate Mods. It gives habitability on volcanic worlds, and on Planetary Diversity's ash and magma worlds too, with Adapted Habitability on volcanic worlds. It can't be taken with Wet, Dry or Cold Climate Mods.

Real Space 4.0
4.5.3's four-star star classes exist again, so the game no longer logs errors for them while loading. Nothing changes in game.
Fleets with a jump drive can still enter the Surveillance Supercomputer system. Real Space 4.0.12 fixed this itself, so the patch no longer needs to.

Known issues
Stewart's Resolve, 4.5.3's new four-star system, doesn't appear with Real Space 4.0. Real Space's copies of the game's star and system files predate 4.5.3. This is left to Real Space's author.
```

## 2 November 2026, 18:44

Built from `c420de4`.

```text
2026.11.02

Checked with Stellar AI 0.14.1. Nothing changes in game.

Stellar AI and Planetary Diversity
Gaia Seeders still work on Planetary Diversity's cave, wet, dry and cold gaia worlds with Stellar AI 0.14.1: they aren't destroyed there, and can still be built there. AI empires still don't build or upgrade one while short of exotic gases.
```

## 13 October 2026, 19:38

Built from `165992a`.

```text
2026.10.13

Two new fixes, for More Events Mod's Astral Tales and for Stellar AI's Gaia Seeders.

Stellar AI and Planetary Diversity
AI empires no longer build or upgrade a Gaia Seeder while short of exotic gases. Stellar AI's rule for this is kept with Planetary Diversity's Gaia Seeders, which carry its gaia worlds.

More Events Mod
Astral Tales no longer offers an autocracy's ruler a chance of Substance Abuser. The game never gives them the trait, so the option's risk couldn't happen.
```

## 11 October 2026, 10:41

Built from `1d0a3db`. The notes were added afterwards with Steam's Edit.

```text
2026.10.11

More Events Mod's Ancestors' Grudge gives a relic's leader their trait.

More Events Mod
When an Ancestors' Grudge relic is used, the leader it picks gets the relic's legendary trait. It no longer picks a hive mind's or machine empire's councilor, or an autocracy's heir, who can't take the trait and so got nothing.
```

## 11 October 2026, 00:47

Built from `6ff00aa`. The notes were added afterwards with Steam's Edit.

```text
2026.10.10

The Archaeostudies Faculty keeps its Relic World bonuses with Stellar AI.

Stellar AI and More Arcologies
Planets with More Arcologies' Archeotech Preserve zone get the Archaeostudies Faculty's Relic World bonuses again: +0.25 minor artifacts per biologist and +25% archaeostudies research speed. The faculty keeps Stellar AI's AI weight too.

Required mods
This patch now also needs Stellar AI. Load this patch last, after every other mod.
```

## 10 October 2026, 15:57

Built from `65e2420`.

```text
2026.10.10

More Events Mod specimens name where they were found.

More Events Mod
Six specimens in the Grand Archive no longer show a blank where a planet's name should be: the Weathered Laser Rifle, Mecha Wreckage, Psionic Debris, Time Capsule Datacore, Celestial Ascomycota and Hologenerator Unit. The archive can't reach the planet they were found on, so each now says what kind of place it was, such as "found in orbit of a disguised planet".
```

## 10 October 2026, 11:07

Built from `f9100fe`.

```text
2026.10.10

Starbase Extended 3.0 works with Stellaris 4.5.2 again.

Starbase Extended 3.0
The starbase window is UI Overhaul Dynamic's 4.5 window again, with smaller slots so all 21 module and building slots fit. The Orbital Ring button back to its planet, the design name and the missing scrollbars are back. Upgrade sits away from Dismantle, as in Starbase Extended.
Destroyed starbases explode again, and starbases get back their 4.5 lights, sounds and animated water. Sounds, effects and animations that didn't exist are gone.
Every starbase model has the attach points its sections need.
Asteroid Mining, Space Foundry and Space Factory get their bonuses from Mining Experts and Chain Manufacturing.
Modules and buildings keep all their conditions, and buildings no longer break at arkships.
The orbital ring hangar bay gets 4.5's hangars, and costs food for bio-ship empires.
The orbital ring shield and armour modules have a section.
Starbase sizes count, and show on the map, as in 4.5. The Ion Cannon can't be built at a waystation or arkship. The Stronghold and HQ count as the Citadel.

Other mods
Smarter Hyper Relays: Nomadic empires can build a Hyper Relay at their own waystation before surveying the whole system, as in 4.5.2.
Planetary Diversity, Ascension Worlds and More Events Mod: Unemployment Benefits and the Shroud-Warped leader's psionic unity count once per pop again, not once per species trait, as in 4.5.2.
Planetary Diversity: the AI values the Aquatic trait for species with Wet Climate Mods, as in 4.5.2.
Planetary Diversity, Ascension Worlds and More Arcologies: broken lines in several translations are mended, so the game reads them.
More Events Mod: the Under the Blanket story gives its leader their trait, and Fallen Empires don't start it.

Required mods
This patch now also needs UI Overhaul Dynamic, Smarter Hyper Relays: Improved AI (shrimpAI) and Planetary Diversity - More Arcologies. Load this patch last, after every other mod.
```

## 10 October 2026, 00:45

Built from `99da9ad`.

```text
2026.10.09

Two known issues are fixed.

Planetary Diversity, Ascension Worlds and More Events Mod
Unemployment Benefits and the Shroud-Warped leader's psionic unity count once per pop again, not once per species trait, as in 4.5.2.

Planetary Diversity
The AI values Planetary Diversity's Aquatic trait for species with Wet Climate Mods, as in 4.5.2.

Workshop page
The page now lists the fixes under headings. The known issues section is gone: these two are fixed, and the last two were too small to list. The mods switched off for now are no longer listed either.
```

## 10 October 2026, 00:18

Built from `0ebf30d`.

```text
2026.10.09

More Events Mod's Under the Blanket story gives its leader their trait.

More Events Mod
The Under the Blanket story gives its leader their trait. It no longer picks an autocracy's ruler or heir, and Fallen Empires don't start it.
```

## 9 October 2026, 23:29

Built from `729c624`.

```text
2026.10.09

Planetary Diversity - Ascension Worlds is back in the playset.

Planetary Diversity - Ascension Worlds
Lithoid Budding is mended from Ascension Worlds' copy again, so it gets its full bonus on a Massive Crater, as in 4.5.2.
Its terraforming rule gets the game's checks for consecrated worlds and Knights detox again.
The translation fix now also mends its flooded world tooltip, in all nine translations.

Required mods
This patch needs Planetary Diversity - Ascension Worlds again. Load this patch last, after every other mod.
```

## 9 October 2026, 23:06

Built from `13c2178`.

```text
2026.10.09

Broken lines in Planetary Diversity's and More Arcologies' translations are mended.

Planetary Diversity and More Arcologies
Broken lines in several translations are mended, so the game reads them: missing quotes in German, Russian and Polish, a German line with no key, and German obsidian world text pasted in after its own key (also in Japanese, Korean and Russian).

Required mods
This patch now also needs Planetary Diversity - More Arcologies. Load this patch last, after every other mod.
```

## 9 October 2026, 22:32

Built from `4324786`.

```text
2026.10.09

Lithoid Budding gets its full bonus on a Massive Crater again, with Ascension Worlds off.

Planetary Diversity
With Ascension Worlds off, Planetary Diversity's own Lithoid Budding is back in use, and it has the same 4.5.2 gap. The fix now mends whichever copy is in use, so the trait gets its full bonus on a Massive Crater, as in 4.5.2.
```

## 8 October 2026, 17:57

Built from `ae84bca`.

```text
2026.10.08

Three mods are switched off in the Cold Steel Mix playset until they're updated for 4.5.2.

Switched off
Starbase Extended 3.0
Planetary Diversity - Ascension Worlds
Smarter Hyper Relays: Improved AI (shrimpAI)

The patch's fixes for them are left out while they're off: the Starlit Starbase guns, the two starbase sizes, Starbase Extended's missing name, and Ascension Worlds' Lithoid Budding and terraforming. They come back when the mods do.

Required mods
This patch no longer needs these three mods while they're off. Load this patch last, after every other mod.
```

## 7 October 2026, 19:03

Built from `1f213af`.

```text
2026.10.07

Updated for Stellaris 4.5.2, with four new fixes.

More Events Mod
The three Progenitor shields cost upkeep again, at the game's 4.5.2 rates.

Real Space - Ships in Scaling
Space fauna's Large Mega Bombard gets its 4.5.2 range, at Ships in Scaling's scale.

Real Space 4.0
Fleets with a jump drive can enter the Surveillance Supercomputer system, as in 4.5.2.

Planetary Diversity - Ascension Worlds
Lithoid Budding gets its full bonus on a Massive Crater, as in 4.5.2.
Consecrated worlds and worlds being detoxified can't be terraformed, as in 4.5.2.

Workshop page
The page now lists known issues the patch leaves to the mods' authors, whose next updates should fix them.
```
