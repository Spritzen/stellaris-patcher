# Update check: Cold Steel Mix, Diverse Rooms, 31 December 2026

**Diverse Rooms updated for 4.6.2 on 31 December, and Stellar AI uploaded
0.21.9 again on 29 December, after the last check. No fix is needed. All 36
fixes build, and a fresh build is the written patch. The game is still
4.6.2, with no new patch notes. Cold Steel's build predates the Diverse
Rooms update, so rebuild it before play.**

- **Diverse Rooms gives two more of the game's empires its own rooms.** They
  are the Force of Will DLC's two prescripted empires. Nothing else about
  them changes.
- **Stellar AI's AIs attack distant empires more often after 80 years.** It
  dropped the rule that made such targets a quarter as likely.

## What to do next

1. **Rebuild Cold Steel Mix in Cold Steel** before playing. The patch itself
   needs no new write or upload.
2. **No fix to add or drop.** Fix 45 stays: Diverse Rooms still uses
   `has_megacorp` and `has_not_megacorp`, the names from before 4.6, in five
   empires.
3. **Done** with this report: **accept the check** with
   `check-update --accept`.

## The changed mods

Compared with their baselines of 29 December.

| Mod | Change | Result |
|---|---|---|
| Diverse Rooms | New `prescripted_countries/81_willpower_prescripted_countries.txt`, which replaces the game's file. It is the game's 4.6.2 text with two rooms changed: `warmongers` gets `cityscape15_room`, not `crusader_room`, and `open_stars` gets `cityscape24_room`, not `synthetics_room` | Both rooms have a texture and an entry in the mod's room selector. No other playset mod has prescripted empires. Ok |
| Diverse Rooms | `supported_version` from v4.5.2 to v4.6.2 | Ok |
| Stellar AI | From year 80, a target 12 or more jumps away is no longer a quarter as likely to be attacked. Before year 80 it still never is. Three files: `war_goal_strength_gate.txt`, `stellarai_strategy_triggers.txt` (a comment) and `stellarai_vars_diplomacy.txt` | Nothing still uses the variable it removed. No other mod has these files. Ok |

Stellar AI's version is still 0.21.9. Cold Steel's build of 29 December,
21:51, already has these three files. The
[thirty years run](2026-12-29-thirty-years-stellar-ai-0.21.9.md) used the
build before it, without them.

## Diverse Rooms' older empires

The check no longer lists Diverse Rooms under "Older mod copies", because
the mod's update is now newer than the game's. Its other files didn't change,
so what was reviewed before still holds:

- Its `99_prescripted_countries.txt` lacks the game's `trait_organic` line in
  eight empires, and the `empire_blorg` flag. No game or mod script in
  `common/` or `events/` checks that flag.
- Its Megacorp and default empires use the old Megacorp names, which fix 45
  defines.

## How it was worked out

- `check-update --notes`, in `~/.cache/stellaris-patcher/checks/2026-12-31_2014/`.
  No finding was marked new, and no fix was left out.
- Both mods' snapshots were unpacked and diffed with the installed files.
- Each of Diverse Rooms' prescripted files was diffed with the game's, and
  every room they name was matched to a texture.
- The patch was built in memory and compared with the written patch: 69
  files built, all the same.
- Steam's update times came from `appworkshop_281990.acf`: Stellar AI
  29 December at 20:30, Diverse Rooms 31 December at 09:51.

## Limits

- **Nothing about play.** The rooms and the AI's distant wars weren't seen
  in game.
