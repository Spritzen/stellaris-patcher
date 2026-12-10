"""The Cold Steel Mix patch. What each fix does, and the report it comes from,
is in docs/patches/cold-steel-mix.md.

    outcomes = plan(layers)        # one per fix: its files, or why it was left out

Each fix is worked out from the files on disk every time (decision 14). Each
first checks that its cause is still there, and is left out with a reason when
an update has changed it. A fix that copies a file only does so when that file
still comes from the mod or game it expects, so it can't undo another mod's
newer copy.
"""

import math
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field

from stellaris_patcher.paradox.game import Game
from stellaris_patcher.paradox.localisation import keys, language
from stellaris_patcher.paradox.script import Entry, Node, children, scan, value_of
from stellaris_patcher.patchmod.layers import (
    GAME,
    LayerError,
    Layers,
    find_define,
    numbers,
    parse_file,
)
from stellaris_patcher.patchmod.write import BOM, mods_dir, winning_name, workshop_id

NAME = "Cold Steel Mix patch"
FOLDER = "cold_steel_mix_patch"  # in ~/.local/share/stellaris-patcher/mods/
LINK = "stellaris_patcher_cold_steel_mix"  # in the game's mod folder
KEY = f"local:{LINK}"  # Cold Steel's key for it
PLAYSET = "Cold Steel Mix"
TAIL = "stellaris_patcher_cold_steel_mix"  # the end of our own files' names

SYSTEM_SCALE = "workshop:1887282318"
STARBASE_EXTENDED = "workshop:3250900527"
REAL_SPACE = "workshop:937289339"
SHIPS_IN_SCALING = "workshop:1915620447"
CINEMATIC_CAMERA = "workshop:703156866"
PLANETARY_DIVERSITY = "workshop:819148835"
ASCENSION_WORLDS = "workshop:3241119393"  # Planetary Diversity - Ascension Worlds
MORE_EVENTS = "workshop:727000451"
MORE_ARCOLOGIES = "workshop:1732447147"  # Planetary Diversity - More Arcologies
SHRIMPAI = "workshop:2815767345"  # Smarter Hyper Relays: Improved AI (shrimpAI)
UI_OVERHAUL = "workshop:1623423360"  # UI Overhaul Dynamic
STELLAR_AI = "workshop:3610149307"
DIVERSE_ROOMS = "workshop:3811388854"  # Diverse Rooms (All in One)


class FixError(Exception):
    """A fix doesn't apply any more, or its cause has changed."""


@dataclass(frozen=True)
class Outcome:
    number: int  # its number in the report that proposed it
    title: str
    files: dict[str, bytes] = field(default_factory=dict)
    notes: tuple[str, ...] = ()  # what it did, or parts it skipped
    left_out: str = ""  # why nothing was written, if so
    mods: tuple[str, ...] = ()  # the mods it patches, and once written those it NEEDS


type Made = tuple[dict[str, bytes], list[str]]


def workshop_key(game: Game) -> str:
    """The patch's Workshop copy, as Cold Steel keys it, or "" if it isn't
    uploaded. The id is the one the launcher saved after the upload."""
    found = workshop_id(mods_dir() / FOLDER / "descriptor.mod", game.mod_dir / f"{LINK}.mod")
    return f"workshop:{found}" if found else ""


def own_keys(game: Game) -> list[str]:
    """Every key the patch can have in a playset: local, and Workshop once uploaded.
    Building skips them all, or the patch would see its own files as another mod's."""
    return [k for k in (KEY, workshop_key(game)) if k]


def plan(layers: Layers) -> list[Outcome]:
    """A fix whose mods are all out of the playset is left out without looking:
    its cause went with them, and its files may be gone."""
    present = {layer.key for layer in layers.layers}
    outcomes: list[Outcome] = []
    for number, title, make, mods in FIXES:
        try:
            if not present.intersection(mods):
                raise FixError(f"The playset has none of its mods now: {', '.join(mods)}.")
            files, notes = make(layers)
            if clashes := initializer_clashes(layers, files):
                raise FixError(
                    f"It would define systems another file defines: {', '.join(clashes)}."
                )
        except FixError as why:
            outcomes.append(Outcome(number, title, left_out=str(why), mods=mods))
            continue
        needs = mods + NEEDS.get(number, ())
        outcomes.append(Outcome(number, title, files, tuple(notes), mods=needs))
    return outcomes


def initializer_clashes(layers: Layers, files: dict[str, bytes]) -> list[str]:
    """The systems `files` define that a file they don't replace defines too.
    The game keeps a system's first copy, and rejects every system after the
    second copy in its file. A fix replaces a mod's whole file instead."""
    folder = "common/solar_system_initializers/"
    ours = {p.casefold(): d for p, d in files.items() if p.casefold().startswith(folder)}
    if not ours:
        return []
    keys = {e.key.decode() for data in ours.values() for e in scan(data) if e.block}
    others: set[str] = set()
    for layer, path in layers.ordered(folder.rstrip("/")):
        if path.casefold() not in ours:
            others.update(e.key.decode() for e in scan(layers.read(layer, path)) if e.block)
    return sorted(keys & others)


def patched_mods(outcomes: list[Outcome], order: Sequence[str]) -> list[str]:
    """The mods the written fixes patch, each once, in the playset's load order
    (`order`: its mod keys, as `Layers.layers` lists them)."""
    keys = {k for o in outcomes if not o.left_out for k in o.mods}
    return [k for k in order if k in keys]


def workshop_description(outcomes: list[Outcome], names: dict[str, str], version: str) -> str:
    """The Steam Workshop description, in Steam's BBCode: what's fixed and what's
    needed. `names` gives the required mods, in the order they're listed."""
    written = [o for o in outcomes if not o.left_out]
    required = "".join(f"[*]{name}\n" for name in names.values())
    grouped = {n for _, members in FIX_GROUPS for n in members}
    groups = [*FIX_GROUPS, ("Other", tuple(o.number for o in written if o.number not in grouped))]
    fixes = ""
    for heading, members in groups:
        titles = "".join(f"[*]{o.title}\n" for o in written if o.number in members)
        if titles:
            fixes += f"[h3]{heading}[/h3]\n[list]\n{titles}[/list]\n"
    waiting = "".join(f"[*]{problem}\n" for problem in LEFT_TO_AUTHORS)
    left = (
        "\n[h2]Known issues, waiting for the mod authors[/h2]\n"
        "These come from the mods themselves. The patch leaves them to their authors, "
        "whose next updates should fix them.\n"
        f"[list]\n{waiting}[/list]\n"
        if LEFT_TO_AUTHORS
        else ""
    )
    return (
        f"[h1]{NAME}[/h1]\n"
        f"Fixes clashes and breakages between the mods of the {PLAYSET} playset, "
        f"for Stellaris {version}.\n\n"
        "[h2]Load order[/h2]\n"
        "Load it last, after every mod below.\n\n"
        f"[h2]Required mods[/h2]\n[list]\n{required}[/list]\n\n"
        f"[h2]What it fixes[/h2]\n{fixes}"
        f"{left}"
    )


def _expect_winner(layers: Layers, path: str, layer: str, who: str) -> None:
    winner = layers.winner(path)
    if winner != layer:
        raise FixError(f"{path} now comes from {winner}, not {who}. Check it again.")


# 1. System Scale's old .asset copies


ASSETS = (
    "gfx/models/ships/megastructures/dyson_sphere/_dyson_sphere_entities.asset",
    "gfx/models/ships/megastructures/quantum_catapult/quantum_catapult_01.asset",
    "gfx/models/effects/_system_effects_entities.asset",
)


# System Scale changes more than sizes in these: ring world locators and cull
# radii. So the fix keeps its whole file and adds only the entities it lacks.
ADDED_ASSETS = ("gfx/models/planets/_planetary_entities.asset",)


def fix_system_scale_assets(layers: Layers) -> Made:
    files: dict[str, bytes] = {}
    notes: list[str] = []
    for path in ADDED_ASSETS:
        _expect_winner(layers, path, SYSTEM_SCALE, "Real Space - System Scale")
        data, added, skipped = add_missing_entities(
            layers.read(GAME, path), layers.read(SYSTEM_SCALE, path)
        )
        if added:
            files[path] = data
            notes.append(f"{path}: {len(added)} entities back, as System Scale sizes their parts")
        else:
            notes.append(f"{path}: System Scale's copy has every game entity it can take now.")
        notes += [
            f"{path}: {name}: System Scale changes more than its size in most styles. Skipped."
            for name in skipped
        ]
    for path in ASSETS:
        _expect_winner(layers, path, SYSTEM_SCALE, "Real Space - System Scale")
        game, mod = layers.read(GAME, path), layers.read(SYSTEM_SCALE, path)
        dropped = {e.name for e in _entities(game)} - {e.name for e in _entities(mod)}
        if not dropped:
            notes.append(f"{path}: System Scale's copy has every game entity now. Skipped.")
            continue
        files[path], factor = mirror_scale(game, mod)
        notes.append(f"{path}: {len(dropped)} entities back, newer ones scaled by {factor:g}")
    if not files:
        raise FixError("System Scale's copies have every game entity now.")
    return files, notes


def add_missing_entities(game: bytes, mod: bytes) -> tuple[bytes, list[str], list[str]]:
    """The mod's copy of a graphics file, with each entity the game has and it
    lacks added at the end. Returns it, the names added, and those skipped.

    A newer style's entity that's an older style's with the style renamed is
    the mod's copy of that older one, renamed. Any other is the game's, with the
    one-line values the mod changes in most styles of the same part, so long as
    it changes no block in them. Otherwise it's skipped.
    """
    theirs = {e.name: e for e in _entities(mod)}
    entities = _entities(game)
    blocks: list[bytes] = []
    added: list[str] = []
    skipped: list[str] = []
    for entity in entities:
        if entity.name in theirs:
            continue
        part = _part(entity.name)
        style = entity.name[: len(entity.name) - len(part)].encode()
        older = [e for e in entities if e.name in theirs and _part(e.name) == part]
        block = None
        for other in older:
            was = other.name[: len(other.name) - len(part)].encode()
            if was and _words(game, other.entry).replace(was, style) == _words(game, entity.entry):
                copy = theirs[other.name]
                block = mod[copy.entry.start : copy.entry.end].replace(was, style)
                break
        if block is None:
            block = _changed_like(game, mod, entity, [(e, theirs[e.name]) for e in older])
        if block is None:
            skipped.append(entity.name)
            continue
        blocks.append(block)
        added.append(entity.name)
    eol = b"\r\n" if b"\r\n" in mod else b"\n"
    tail = b"".join(eol + eol + b.replace(b"\r\n", b"\n").replace(b"\n", eol) for b in blocks)
    return mod.rstrip() + tail + eol, added, skipped


def _words(data: bytes, entry: Entry) -> bytes:
    """An entry's text without comments, whitespace as single spaces."""
    return b" ".join(_COMMENT.sub(b"", data[entry.start : entry.end]).split())


def _changed_like(
    game: bytes, mod: bytes, entity: _Entity, older: list[tuple[_Entity, _Entity]]
) -> bytes | None:
    """The game's `entity`, with the one-line values (`scale`, `cull_radius`)
    the mod changes in most of `older`, the same part in other styles: (the
    game's, the mod's). None if most of them don't share one change, or the mod
    changes a block in them."""

    def values(data: bytes, e: _Entity) -> dict[bytes, Entry]:
        return {c.key: c for c in children(data, e.entry) if not c.block}

    def blocks(data: bytes, e: _Entity) -> list[bytes]:
        return [_words(data, c) for c in children(data, e.entry) if c.block]

    def text(data: bytes, found: dict[bytes, Entry], key: bytes) -> bytes:
        return data[found[key].value : found[key].end].strip() if key in found else b""

    changes: list[frozenset[tuple[bytes, bytes, bytes]]] = []
    for ours, theirs in older:
        if blocks(game, ours) != blocks(mod, theirs):
            continue
        before, after = values(game, ours), values(mod, theirs)
        changes.append(
            frozenset(
                (k, text(game, before, k), text(mod, after, k))
                for k in before.keys() | after.keys()
                if text(game, before, k) != text(mod, after, k)
            )
        )
    if not changes:
        return None
    change = max(set(changes), key=changes.count)
    if changes.count(change) * 2 <= len(older):
        return None
    own = values(game, entity)
    at = entity.entry.start
    edits: list[tuple[int, int, bytes]] = []
    for key, was, now in sorted(change):
        if text(game, own, key) != was or not now:  # a value taken out: not a size
            return None
        if key in own:
            spaced = game[own[key].value : own[key].value + 1].isspace()
            edits.append((own[key].value - at, own[key].end - at, b" " * spaced + now))
        else:
            end = entity.name_entry.end - at
            edits.append((end, end, b"\n\t" + key + b" = " + now))
    return _edit(game[entity.entry.start : entity.entry.end], edits)


@dataclass(frozen=True)
class _Entity:
    name: str
    entry: Entry
    name_entry: Entry
    scale: Entry | None  # its own `scale = ...`
    attaches: frozenset[str]  # the entities it attaches


def _entities(data: bytes) -> list[_Entity]:
    found: list[_Entity] = []
    for entry in scan(data):
        if entry.key != b"entity" or not entry.block:
            continue
        inner = children(data, entry)
        names = [c for c in inner if c.key == b"name" and not c.block]
        if not names:
            continue
        scale = next((c for c in inner if c.key == b"scale" and not c.block), None)
        attaches = frozenset(
            _text(data, a).strip('"')
            for block in inner
            if block.key == b"attach" and block.block
            for a in children(data, block)
        )
        found.append(_Entity(_text(data, names[0]).strip('"'), entry, names[0], scale, attaches))
    return found


def _part(name: str) -> str:
    """An entity's name without its style: humanoid_01_x_entity -> x_entity."""
    return re.sub(r"^[a-z]+_\d\d_", "", name)


def _variables(data: bytes) -> dict[str, Entry]:
    return {e.key.decode(): e for e in scan(data) if e.key.startswith(b"@") and not e.block}


def _text(data: bytes, entry: Entry) -> str:
    return data[entry.value : entry.end].decode("utf-8", "replace")


def _value(text: str | None, variables: dict[str, float]) -> float:
    if text is None:
        return 1.0
    if text.startswith("@"):
        if text not in variables:
            raise FixError(f"{text} isn't defined in the file.")
        return variables[text]
    return float(text)


def _number(value: float) -> str:
    return f"{value:.6g}"


def mirror_scale(game: bytes, mod: bytes) -> tuple[bytes, float]:
    """The game's copy of a graphics file, with the mod's sizes applied. Returns
    it and the factor the mod scales by.

    An entity the mod has takes the mod's scale. One it doesn't have, because
    the game added it later, follows the same part in the older styles:
    `toxoid_01_x_entity` is scaled when the mod scaled `humanoid_01_x_entity`.
    With no older style to follow, it's scaled unless another entity attaches
    it, as the mod leaves those alone. Raises FixError if the mod doesn't scale
    by one factor.
    """
    game_vars = {k: float(_text(game, e)) for k, e in _variables(game).items()}
    mod_vars = {k: float(_text(mod, e)) for k, e in _variables(mod).items()}
    ours = game_vars | mod_vars
    theirs = {e.name: e for e in _entities(mod)}
    entities = _entities(game)
    attached = frozenset().union(*(e.attaches for e in entities))

    def scale_text(data: bytes, entity: _Entity) -> str | None:
        return None if entity.scale is None else _text(data, entity.scale)

    ratios: set[float] = set()
    scaled: dict[str, set[bool]] = {}  # each part's name without its style: was it scaled?
    for entity in entities:
        if (other := theirs.get(entity.name)) is not None:
            was = _value(scale_text(game, entity), game_vars)
            now = _value(scale_text(mod, other), mod_vars)
            changed = not math.isclose(was, now)
            if changed:
                ratios.add(round(now / was, 6))
            scaled.setdefault(_part(entity.name), set()).add(changed)
    if len(ratios) != 1:
        raise FixError(f"The mod doesn't scale by one factor: {sorted(ratios)}.")
    factor = ratios.pop()

    edits: list[tuple[int, int, bytes]] = []
    for name, entry in _variables(game).items():
        if name in mod_vars and not math.isclose(mod_vars[name], game_vars[name]):
            edits.append((entry.value, entry.end, _text(mod, _variables(mod)[name]).encode()))
    header = "".join(f"{k} = {_number(v)}\n" for k, v in mod_vars.items() if k not in game_vars)

    for entity in entities:
        other = theirs.get(entity.name)
        follow = scaled.get(_part(entity.name), set())
        if other is not None:
            want = _value(scale_text(mod, other), mod_vars)
        elif follow == {False} or (not follow and entity.name in attached):
            continue
        elif follow == {True} or not follow:
            want = _value(scale_text(game, entity), game_vars) * factor
        else:
            raise FixError(f"The mod scales some {_part(entity.name)} but not others.")
        if math.isclose(_value(scale_text(game, entity), ours), want):
            continue
        named = [k for k, v in mod_vars.items() if math.isclose(v, want)]
        new = (named[0] if named else _number(want)).encode()
        if entity.scale is not None:
            edits.append((entity.scale.value, entity.scale.end, new))
        else:
            at = entity.name_entry.end
            edits.append((at, at, b"\n\tscale = " + new))

    out = bytearray(game)
    for start, end, new in sorted(edits, reverse=True):
        out[start:end] = new
    start = len(BOM) if game.startswith(BOM) else 0
    out[start:start] = header.encode()
    return bytes(out), factor


# 2. The Starlit Starbase design's citadel slots


DESIGNS = "common/global_ship_designs/biogenesis_ship_designs.txt"
STARLIT = "NAME_Starlit_Starbase"
CITADEL = "CITADEL_STARBASE_SECTION"


def fix_starlit_slots(layers: Layers) -> Made:
    _expect_winner(layers, DESIGNS, GAME, "the game")
    slots = section_slots(layers, CITADEL)
    data, notes = repoint_slots(layers.read(GAME, DESIGNS), STARLIT, CITADEL, slots)
    return {DESIGNS: data}, notes


def section_slots(layers: Layers, template: str) -> set[str]:
    """The component slots of a section template, as the game uses it: the
    first file by name that defines it wins."""
    for layer, path in layers.ordered("common/section_templates"):
        data = layers.read(layer, path)
        for entry in scan(data):
            if entry.block and value_of(data, entry, b"key") == template.encode():
                return _slots(data, entry)
    raise FixError(f"No section template is called {template}.")


def _slots(data: bytes, template: Entry) -> set[str]:
    """A template's named component slots, plus the utility slots it only
    counts: `large_utility_slots = 3` makes LARGE_UTILITY_1 to _3."""
    slots: set[str] = set()
    for child in children(data, template):
        if child.key == b"component_slot":
            if (name := value_of(data, child, b"name")) is not None:
                slots.add(name.decode().strip('"'))
        elif child.key.endswith(b"_utility_slots") and not child.block:
            kind = child.key.decode().removesuffix("_slots").upper()
            slots.update(f"{kind}_{i}" for i in range(1, int(_text(data, child)) + 1))
    return slots


def repoint_slots(
    data: bytes, design: str, template: str, slots: set[str]
) -> tuple[bytes, list[str]]:
    """The designs file with one design's components moved to slots the
    section has. A slot written with a leading zero, like MEDIUM_GUN_010, moves
    to MEDIUM_GUN_10, or is removed when there's no such slot. Any other slot
    the section lacks raises FixError."""
    found = [e for e in scan(data) if e.block and value_of(data, e, b"name") == design.encode()]
    if len(found) != 1:
        raise FixError(f"Found {len(found)} designs called {design}, not 1.")
    edits: list[tuple[int, int, bytes]] = []
    moved: list[str] = []
    removed: list[str] = []
    for section in children(data, found[0]):
        if section.key != b"section" or value_of(data, section, b"template") != template.encode():
            continue
        components = [c for c in children(data, section) if c.key == b"component"]
        used = {(value_of(data, c, b"slot") or b"").decode() for c in components}
        for component in components:
            slot = (value_of(data, component, b"slot") or b"").decode()
            if slot in slots:
                continue
            renamed = re.sub(r"_0(\d{2})$", r"_\1", slot)
            if renamed == slot:
                raise FixError(f"{design} uses {slot}, which {template} doesn't have.")
            if renamed in slots and renamed not in used:
                place = next(c for c in children(data, component) if c.key == b"slot")
                edits.append((place.value, place.end, f'"{renamed}"'.encode()))
                used.add(renamed)
                moved.append(f"{slot} → {renamed}")
            else:
                line_start = data.rfind(b"\n", 0, component.start) + 1
                line_end = data.find(b"\n", component.end)
                edits.append((line_start, len(data) if line_end == -1 else line_end + 1, b""))
                removed.append(slot)
    if not edits:
        raise FixError(f"Every slot {design} uses is in {template}. Nothing to fix.")
    out = bytearray(data)
    for start, end, new in sorted(edits, reverse=True):
        out[start:end] = new
    moves, drops = ", ".join(moved) or "none", ", ".join(removed) or "none"
    notes = [f"{design}: moved {moves}; removed {drops}"]
    return bytes(out), notes


# 3. nsc_starbases.txt's missing variables


NSC_STARBASES = "common/ship_sizes/nsc_starbases.txt"
_VARIABLE = re.compile(rb"@(\w+)")
_COMMENT = re.compile(rb"#[^\n]*")


def fix_nsc_variables(layers: Layers) -> Made:
    _expect_winner(layers, NSC_STARBASES, STARBASE_EXTENDED, "Starbase Extended")
    data = layers.read(STARBASE_EXTENDED, NSC_STARBASES)
    used = {"@" + m.decode() for m in _VARIABLE.findall(_COMMENT.sub(b"", data))}
    missing = used - set(_variables(data)) - set(layers.defined("common/scripted_variables"))
    if not missing:
        raise FixError(f"{NSC_STARBASES} defines every variable it uses now.")
    lines = [f"{name} = {_ship_size_value(layers, name)}\n" for name in sorted(missing)]
    header = "# Defined here by the Cold Steel Mix patch: the game sets these per file.\n"
    body = data[len(BOM) :] if data.startswith(BOM) else data
    notes = [f"{NSC_STARBASES}: defined {', '.join(sorted(missing))}"]
    return {NSC_STARBASES: (header + "".join(lines) + "\n").encode() + body}, notes


# 4. System Scale's own zoom steps, beside its planet scales


def fix_planet_scales(layers: Layers) -> Made:
    """System Scale's own zoom steps and planet scales, in a file that sorts
    last. The game doesn't match Cinematic Camera's 13 steps to 13 planet
    scales (the fourth report), but takes 8 and 8 (decision 17). Settings that
    name a step by number follow System Scale too, or a step past the end
    breaks entering a system (the solid-background report)."""
    steps, zoom, planet, own = _zoom_mismatch(layers)
    lines = {
        "NCamera": [f"ZOOM_STEPS_SYSTEM_PERCENTAGES = {{ {' '.join(map(_number, own))} }}"],
        "NGraphics": [f"PLANET_SCALE_SYSTEM = {{ {' '.join(map(_number, planet))} }}"],
    }
    notes = [f"Zoom steps: {steps}'s {len(zoom)} → System Scale's {len(own)}"]
    for category, name, value in _step_settings(layers, len(own)):
        lines[category].append(f"{name} = {value}")
        notes.append(f"{name}: System Scale's {value}")
    text = "".join(
        f"{category} = {{\n" + "".join(f"\t{line}\n" for line in block) + "}\n"
        for category, block in lines.items()
    )
    return {_last_file(layers, "common/defines"): text.encode()}, notes


# Settings that name a system zoom step by number, counting from 0.
STEP_SETTINGS = (
    ("NCamera", "ENTER_SYSTEM_ZOOM_STEP"),
    ("NCamera", "FOCUS_START_ZOOM_STEP"),
    ("NCamera", "SYSTEM_FOCUS_PLANET_STEP"),
    ("NCamera", "ZOOM_STEPS_SHOW_FLEET_HEALTH_BARS"),
    ("NGraphics", "SYSTEM_LINE_ALPHA_FADE_STEP"),
)


def _step_settings(layers: Layers, count: int) -> list[tuple[str, str, str]]:
    """(category, name, value) for each step setting another mod overrides
    where System Scale sets its own. Raises FixError if a setting the game
    ends up with names a step past System Scale's `count`."""
    out: list[tuple[str, str, str]] = []
    for category, name in STEP_SETTINGS:
        found = layers.define(category, name)
        if found is None:
            continue
        layer, node = found
        own = _system_scale_define(layers, category, name)
        if own is not None and layer != SYSTEM_SCALE:
            node = own
            out.append((category, name, _value_text(own)))
        values = numbers(node) if isinstance(node.value, tuple) else [float(node.value)]
        if not all(0 <= v < count for v in values):
            raise FixError(f"{name} names step {_value_text(node)}, but there are {count} steps.")
    return out


def _system_scale_define(layers: Layers, category: str, name: str) -> Node | None:
    own = None
    for layer, path in layers.ordered("common/defines"):
        if layer == SYSTEM_SCALE:
            own = find_define(parse_file(layers.read(layer, path)), category, name) or own
    return own


def _value_text(node: Node) -> str:
    if isinstance(node.value, tuple):
        return "{ " + " ".join(n.value for n in node.value if isinstance(n.value, str)) + " }"
    return node.value


def _zoom_mismatch(layers: Layers) -> tuple[str, list[float], list[float], list[float]]:
    """Who sets the zoom steps, the steps, System Scale's planet scales and
    System Scale's own zoom steps. Raises FixError unless they still clash."""
    steps = layers.define("NCamera", "ZOOM_STEPS_SYSTEM_PERCENTAGES")
    scales = layers.define("NGraphics", "PLANET_SCALE_SYSTEM")
    if steps is None or scales is None:
        raise FixError("The zoom steps or the planet scales aren't defined.")
    zoom, planet = numbers(steps[1]), numbers(scales[1])
    if len(zoom) == len(planet):
        raise FixError("The zoom steps and the planet scales match now.")
    if scales[0] != SYSTEM_SCALE:
        raise FixError(f"The planet scales now come from {scales[0]}, not System Scale.")
    own = _system_scale_define(layers, "NCamera", "ZOOM_STEPS_SYSTEM_PERCENTAGES")
    if own is None or len(numbers(own)) != len(planet):
        raise FixError("System Scale's own zoom steps don't match its planet scales.")
    return steps[0], zoom, planet, numbers(own)


def _last_file(layers: Layers, folder: str, what: str = "") -> str:
    """A path in `folder` whose file name sorts after every other there."""
    rivals = [p.rpartition("/")[2] for _, p in layers.ordered(folder)]
    name = winning_name(rivals, f"{TAIL}_{what}.txt" if what else f"{TAIL}.txt", first=False)
    if name is None:
        raise FixError(f"No file name sorts after the other {folder} files.")
    return f"{folder}/{name}"


# 5. The game's Sol neighbours, by Real Space's names


INITIALIZERS = "common/solar_system_initializers"
# The game's name -> Real Space's system for the same star.
SOL_NEIGHBOURS = {
    "sol_neighbor_t1": "bernards_star_mediumsector",
    "sol_neighbor_t2": "procyon_mediumsector",
    "sol_neighbor_t1_no_guaranteed_colony": "alpha_centauri_mediumsector_no_col",
    # Planetary Diversity's habitat start and More Events Mod's Eden Protocol name it.
    # Real Space's system has its neighbor_t1_first_colony flag too.
    "sol_neighbor_t1_first_colony": "alpha_centauri_mediumsector",
}
_INITIALIZER = re.compile(rb'\binitializer\s*=\s*"?(\w+)')


def fix_sol_neighbours(layers: Layers) -> Made:
    defined = layers.defined(INITIALIZERS)
    used: set[str] = set()
    for layer, path in layers.ordered(INITIALIZERS):
        data = _COMMENT.sub(b"", layers.read(layer, path))
        used.update(m.decode() for m in _INITIALIZER.findall(data))
    game = {  # the game's own definitions, even where a mod replaced their file
        e.key.decode(): (path, e)
        for path in layers.paths(GAME, INITIALIZERS)
        for e in scan(layers.read(GAME, path))
    }
    blocks: list[str] = []
    variables: dict[str, str] = {}
    notes: list[str] = []
    for old, new in SOL_NEIGHBOURS.items():
        if old in defined or old not in used:
            notes.append(f"{old}: defined, or not used, now. Skipped.")
            continue
        if new not in defined or defined[new][0] != REAL_SPACE:
            raise FixError(f"Real Space no longer defines {new}.")
        layer, path = defined[new]
        data = layers.read(layer, path)
        entry = next(e for e in scan(data) if e.key == new.encode())
        star = value_of(data, entry, b"name")
        game_path, game_entry = game[old]
        if star != value_of(layers.read(GAME, game_path), game_entry, b"name"):
            raise FixError(f"{new} isn't the same star as the game's {old} any more.")
        body = data[entry.value : entry.end]
        file_vars = _variables(data)
        for name in sorted({"@" + m.decode() for m in _VARIABLE.findall(_COMMENT.sub(b"", body))}):
            if name not in file_vars:
                raise FixError(f"{new} uses {name}, which its file doesn't define.")
            variables[name] = _text(data, file_vars[name])
        comment = f"# The game's {old}: a copy of Real Space's {new}"
        blocks.append(f"{comment}\n{old} = {body.decode()}\n")
        notes.append(f"{old} = Real Space's {new}")
    if not blocks:
        raise FixError("Every Sol neighbour is defined now, or not used.")
    header = "".join(f"{k} = {v}\n" for k, v in variables.items())
    text = header + "\n" + "\n".join(blocks)
    return {f"{INITIALIZERS}/{TAIL}_sol_neighbors.txt": text.encode()}, notes


# 6. More Events Mod's old name for Planetary Diversity's trigger


OLD_TRIGGER, NEW_TRIGGER = "is_pd_planet_for_aqua_trait", "pd_is_planet_for_aqua_trait"


def fix_pd_trigger(layers: Layers) -> Made:
    defined = layers.defined("common/scripted_triggers")
    if OLD_TRIGGER in defined:
        raise FixError(f"{OLD_TRIGGER} is defined now.")
    if NEW_TRIGGER not in defined:
        raise FixError(f"{NEW_TRIGGER} isn't defined any more.")
    text = (
        f"# More Events Mod still uses Planetary Diversity's old name.\n"
        f"{OLD_TRIGGER} = {{\n\t{NEW_TRIGGER} = yes\n}}\n"
    )
    notes = [f"{OLD_TRIGGER} calls {NEW_TRIGGER}"]
    return {f"common/scripted_triggers/{TAIL}.txt": text.encode()}, notes


# 7. Missing text


DEPOSITS = tuple(f"rs_d_dark_matter_deposit_{n}" for n in (1, 2, 3))
# key -> (text, the folder whose files must still name the key)
TEXT = {
    "fire_rate_reduction": ("Reduced Fire Rate", "common/static_modifiers"),
    "hp_increased": ("Increased Durability", "common/static_modifiers"),
    "nsc.requires.asteroid": ("Requires an asteroid in the system", "common/starbase_modules"),
}


def fix_text(layers: Layers) -> Made:
    have = layers.localisation()
    deposits = layers.defined("common/deposits")
    lines: dict[str, str] = {}
    for key in DEPOSITS:
        if key in deposits:
            data = layers.read(*deposits[key])
            entry = next(e for e in scan(data) if e.key == key.encode())
            amount = re.search(rb"sr_dark_matter\s*=\s*([\d.]+)", data[entry.value : entry.end])
            if amount:
                lines[key] = f"£sr_dark_matter£ +{amount.group(1).decode()}"
    for key, (text, folder) in TEXT.items():
        if _named(layers, folder, key):
            lines[key] = text
    notes = [f"{k}: already has text, skipped" for k in lines if k in have]
    lines = {k: v for k, v in lines.items() if k not in have}
    if not lines:
        raise FixError("Every key has text now, or nothing uses it.")
    body = "".join(f' {k}:0 "{v}"\n' for k, v in lines.items())
    notes.append(f"{len(lines)} keys: {', '.join(lines)}")
    path = f"localisation/english/{TAIL}_l_english.yml"
    return {path: BOM + b"l_english:\n" + body.encode()}, notes


def _named(layers: Layers, folder: str, key: str) -> bool:
    """`folder` defines `key`, or one of its files names it in quotes."""
    if key in layers.defined(folder):
        return True
    quoted = f'"{key}"'.encode()
    return any(quoted in layers.read(*found) for found in layers.ordered(folder))


# 10. Planetary Diversity's text calls a function the game no longer has


OLD_CALL = "[GetAdministratorPluralWithIcon]"
BUREAUCRATS = "bureaucrat_type_plural_with_icon"  # the game's own name for them
# The modifier gets the game's own text. The tooltips keep Planetary Diversity's,
# with the old call swapped for the game's key.
MODIFIER = "mod_planet_bureaucrats_unity_produces_mult"
NECRO_TOOLTIPS = (
    "pd_necro_planet_tooltip",
    "pd_aw_necro_planet_tooltip",
    "pd_aw_necro_city_planet_tooltip",
)


def fix_pd_bureaucrats(layers: Layers) -> Made:
    """A replace/ file, which beats text outside replace/ whatever its name.
    Each key is fixed when any English text outside replace/ still calls the
    old function, whichever wins. The long-session log shows Planetary
    Diversity's modifier text in play, though merge_rules.json says the game's
    file wins by sorting first."""
    texts, replaced = _english_texts(layers)
    game = {k: v[0][1] for k, v in _english_texts(layers, GAME)[0].items()}
    if BUREAUCRATS not in game:
        raise FixError(f"The game no longer has {BUREAUCRATS}.")
    lines: dict[str, str] = {}
    notes: list[str] = []
    for key in (MODIFIER, *NECRO_TOOLTIPS):
        if key in replaced:
            raise FixError(f"{key} is in a replace/ file now. Check it again.")
        broken = [text for _, text in texts.get(key, []) if OLD_CALL in text]
        if not broken:
            notes.append(f"{key}: doesn't call {OLD_CALL} now. Skipped.")
            continue
        if key == MODIFIER:
            if key not in game:
                raise FixError(f"The game has no text for {key} any more.")
            lines[key] = game[key]
            notes.append(f"{key}: the game's own text")
        else:
            lines[key] = broken[0].replace(OLD_CALL, f"${BUREAUCRATS}$")
            notes.append(f"{key}: {OLD_CALL} → ${BUREAUCRATS}$")
    if not lines:
        raise FixError(f"No text calls {OLD_CALL} now.")
    body = "".join(f' {k}:0 "{v}"\n' for k, v in lines.items())
    path = f"localisation/replace/{TAIL}_l_english.yml"
    return {path: BOM + b"l_english:\n" + body.encode()}, notes


def _english_texts(
    layers: Layers, only: str = ""
) -> tuple[dict[str, list[tuple[str, str]]], set[str]]:
    """Each English key outside replace/ to its (layer, text) definitions, by
    file name. Also every key some replace/ file defines. `only` limits both
    to one layer."""
    texts: dict[str, list[tuple[str, str]]] = {}
    replaced: set[str] = set()
    for layer, path in layers.ordered("localisation", ".yml"):
        if only and layer != only:
            continue
        data = layers.read(layer, path)
        if language(data) != "l_english":
            continue
        in_replace = "/replace/" in path.casefold()
        for entry in keys(data):
            key = entry.key.decode("utf-8", "replace")
            if in_replace:
                replaced.add(key)
                continue
            text = data[entry.value + 1 : entry.end].decode("utf-8", "replace")
            texts.setdefault(key, []).append((layer, text[: text.rfind('"')]))
    return texts, replaced


# 11 and 12. More Events Mod's own event bugs. Each ships a mended copy of one
# event in a file that sorts first, as the first event with an id wins.


ZIASKEHORN = "mem_scfe_ziaskehorn.1"  # fires .2 before saving the planet .2 uses
GLACIER = "mem_stuck_in_glacier.22"  # makes an official with a commander trait
_EVENT_TARGET = re.compile(rb"event_target:(\w+)")


def fix_ziaskehorn(layers: Layers) -> Made:
    """Moves the planet's `save_event_target_as` above the call that fires the
    discovery event, so the discovery finds the planet and makes the dig site."""
    event = _event(layers, ZIASKEHORN)
    entry = next(e for e in scan(event) if e.block)
    moved: list[str] = []
    for block in (entry, *_blocks(event, entry)):
        inner = children(event, block)
        for i, fire in enumerate(inner):
            fired = value_of(event, fire, b"id") if fire.key.endswith(b"_event") else None
            if fired is None:
                continue
            needs = set(_EVENT_TARGET.findall(_event(layers, fired.decode())))
            late = [s for s in inner[i + 1 :] if _saves(event, s) & needs]
            if late:
                names = ", ".join(sorted(n.decode() for s in late for n in _saves(event, s)))
                event = _move_above(event, late, fire)
                moved.append(f"{ZIASKEHORN}: saves {names} before firing {fired.decode()}")
                break
        if moved:
            break
    if not moved:
        raise FixError(f"{ZIASKEHORN} saves its targets before firing the next event now.")
    return {_first_file(layers, "events", "ziaskehorn"): event}, moved


def fix_glacier_leader(layers: Layers) -> Made:
    """A leader made with a trait its class can't have gets the one class the
    trait allows, so it keeps the trait the mod gave it."""
    event = _event(layers, GLACIER)
    entry = next(e for e in scan(event) if e.block)
    traits = layers.defined("common/traits")
    edits: list[tuple[int, int, bytes]] = []
    notes: list[str] = []
    for leader in _blocks(event, entry):
        if leader.key != b"create_leader":
            continue
        inner = children(event, leader)
        cls = next((c for c in inner if c.key.lower() == b"class" and not c.block), None)
        given = [
            _text(event, t)
            for block in inner
            if block.key == b"traits" and block.block
            for t in children(event, block)
            if t.key == b"trait" and not t.block
        ]
        if cls is None or not given:
            continue
        now = _text(event, cls)
        allowed = set.intersection(*(_leader_classes(layers, traits, t) for t in given))
        if now in allowed:
            continue
        if len(allowed) != 1:
            raise FixError(f"{GLACIER}: no one class can have {', '.join(given)}.")
        new = allowed.pop()
        edits.append((cls.value, cls.end, new.encode()))
        notes.append(f"{GLACIER}: the {now} with {', '.join(given)} is a {new} now")
    if not edits:
        raise FixError(f"Every leader {GLACIER} makes can have its traits now.")
    out = bytearray(event)
    for start, end, new_value in sorted(edits, reverse=True):
        out[start:end] = new_value
    return {_first_file(layers, "events", "stuck_in_glacier"): bytes(out)}, notes


def _event(layers: Layers, event_id: str) -> bytes:
    """The event the game uses, the first by file name, with its namespace
    line before it and Unix line ends. Raises FixError
    unless More Events Mod's copy is the one used."""
    data, entry = _event_entry(layers, event_id)
    namespace = event_id.rpartition(".")[0]
    text = f"namespace = {namespace}\n\n".encode() + data[entry.start : entry.end]
    return text.replace(b"\r\n", b"\n") + b"\n"


def _event_entry(layers: Layers, event_id: str) -> tuple[bytes, Entry]:
    """The event the game uses, in the file it's in. Raises FixError unless
    More Events Mod's copy is the one used."""
    wanted = event_id.encode()
    for layer, path in layers.ordered("events"):
        data = layers.read(layer, path)
        if wanted not in data:
            continue
        for entry in scan(data):
            if entry.block and value_of(data, entry, b"id") == wanted:
                if layer != MORE_EVENTS:
                    raise FixError(f"{event_id} now comes from {layer}, not More Events Mod.")
                return data, entry
    raise FixError(f"No event is called {event_id} any more.")


def _first_file(layers: Layers, folder: str, what: str) -> str:
    """A path in `folder` whose file name sorts before every other there."""
    rivals = [p.rpartition("/")[2] for _, p in layers.ordered(folder)]
    name = winning_name(rivals, f"{TAIL}_{what}.txt", first=True)
    if name is None:
        raise FixError(f"No file name sorts before the other {folder} files.")
    return f"{folder}/{name}"


TRAITS = "common/traits"


def _trait_files(layers: Layers, what: str, text: bytes) -> dict[str, bytes]:
    """`text`, trait copies, in a file that sorts first and in one that sorts
    last. Up to 4.5.4 the first copy of a trait won. 4.6 logs a duplicate trait
    the way it does a building, where the last wins. Which rule it follows is
    unknown, so a patch copy wins under either (decision 71)."""
    return {
        _first_file(layers, TRAITS, what): text,
        _last_file(layers, TRAITS, what): text,
    }


def _blocks(data: bytes, entry: Entry) -> list[Entry]:
    """Every named block inside `entry`, at any depth, in order."""
    found: list[Entry] = []
    for child in children(data, entry):
        if child.block:
            found += [child, *_blocks(data, child)]
    return found


def _saves(data: bytes, entry: Entry) -> set[bytes]:
    """The event targets `entry` saves, directly or in a block inside it."""
    saves = [entry] if not entry.block else [*children(data, entry), *_blocks(data, entry)]
    return {
        data[s.value : s.end].strip(b'"')
        for s in saves
        if s.key == b"save_event_target_as" and not s.block
    }


def _move_above(data: bytes, moving: list[Entry], above: Entry) -> bytes:
    """`data` with the whole lines of `moving` moved to just above `above`'s line.
    Each of `moving` comes after `above`."""
    at = data.rfind(b"\n", 0, above.start) + 1
    spans = []
    for entry in moving:
        start = data.rfind(b"\n", 0, entry.start) + 1
        end = data.find(b"\n", entry.end)
        spans.append((start, len(data) if end == -1 else end + 1))
    lifted = b"".join(data[s:e] for s, e in spans)
    out = bytearray(data)
    for start, end in sorted(spans, reverse=True):
        del out[start:end]
    out[at:at] = lifted
    return bytes(out)


def _leader_classes(layers: Layers, traits: dict[str, tuple[str, str]], trait: str) -> set[str]:
    """The leader classes the game lets have `trait`."""
    if trait not in traits:
        raise FixError(f"No trait is called {trait} any more.")
    data = layers.read(*traits[trait])
    entry = next(e for e in scan(data) if e.key == trait.encode())
    found = next((c for c in children(data, entry) if c.key == b"leader_class" and c.block), None)
    if found is None:
        raise FixError(f"{trait} doesn't say which leaders can have it.")
    start, end = found.inside
    return {w.decode() for w in _COMMENT.sub(b"", data[start:end]).split()}


def _copy(layers: Layers, data: bytes, entry: Entry, body: bytes) -> bytes:
    """`body`, a mended copy of `entry` from `data`, ready for a file of its
    own: Unix line ends, and the variables of `entry`'s file that it uses
    defined above it. Raises FixError for a variable nothing defines."""
    header = "".join(f"{n} = {v}\n" for n, v in _copied_variables(layers, data, entry, body))
    text = (header + "\n" if header else "").encode() + body
    return text.replace(b"\r\n", b"\n") + b"\n"


def _joined(copies: list[bytes]) -> bytes:
    """Copies made by `_copy`, in one file, with each variable they define
    there once, at the top. Raises FixError if two copies give a variable
    different values."""
    header: dict[bytes, bytes] = {}
    bodies: list[bytes] = []
    for copy in copies:
        entries = scan(copy)
        for e in entries:
            if e.key.startswith(b"@") and not e.block:
                value = copy[e.value : e.end].strip()
                if header.setdefault(e.key, value) != value:
                    name, first = e.key.decode(), header[e.key].decode()
                    raise FixError(f"Two copies set {name}, to {first} and {value.decode()}.")
        start = next((e.start for e in entries if e.block or not e.key.startswith(b"@")), 0)
        bodies.append(copy[start:])
    top = b"".join(name + b" = " + value + b"\n" for name, value in header.items())
    return (top + b"\n" if top else b"") + b"\n".join(bodies)


def _copied_variables(
    layers: Layers, data: bytes, entry: Entry, body: bytes
) -> list[tuple[str, str]]:
    """The variables of `entry`'s file that `body`, a copy of it, uses, with
    their values. Raises FixError for a variable nothing defines."""
    file_vars = _variables(data)
    shared = layers.defined("common/scripted_variables")
    found: list[tuple[str, str]] = []
    for name in sorted({"@" + m.decode() for m in _VARIABLE.findall(_COMMENT.sub(b"", body))}):
        if name in file_vars:
            found.append((name, _text(data, file_vars[name])))
        elif name not in shared:
            raise FixError(f"{entry.key.decode()} uses {name}, which nothing defines.")
    return found


def _game_entry(layers: Layers, folder: str, key: str) -> tuple[bytes, Entry]:
    """The game's own definition of `key`, even where a mod replaced its file."""
    for path in layers.paths(GAME, folder):
        data = layers.read(GAME, path)
        for entry in scan(data):
            if entry.key == key.encode() and entry.block:
                return data, entry
    raise FixError(f"The game has no {key} any more.")


def _edit(data: bytes, edits: list[tuple[int, int, bytes]]) -> bytes:
    out = bytearray(data)
    for start, end, new in sorted(edits, reverse=True):
        out[start:end] = new
    return bytes(out)


def _mended(data: bytes, entry: Entry, edits: list[tuple[int, int, bytes]]) -> bytes:
    """`entry`, key and all, with `edits` made inside it."""
    grown = sum(len(new) - (end - start) for start, end, new in edits)
    return _edit(data, edits)[entry.start : entry.end + grown]


# 16. Ships in Scaling's range for the Large Mega Bombard


MUTATION_WEAPONS = "common/component_templates/mutation_weapon_components.csv"


def fix_mutation_ranges(layers: Layers) -> Made:
    """Ships in Scaling's whole file, as a .csv is replaced only whole, with
    each range it missed set the way it scales the rest: to the range it gives
    every other weapon with the same game range, when at least two others
    agree. 4.5.2 gave the Large Mega Bombard its range, and Ships in Scaling's
    copy is older."""
    _expect_winner(layers, MUTATION_WEAPONS, SHIPS_IN_SCALING, "Ships in Scaling")
    data = layers.read(SHIPS_IN_SCALING, MUTATION_WEAPONS)
    mod, game = _csv(data), _csv(layers.read(GAME, MUTATION_WEAPONS))
    column = _csv_column(mod, "range")
    if _csv_column(game, "range") != column:
        raise FixError(f"{MUTATION_WEAPONS}'s columns differ from the game's.")
    pairs = [  # (key, the game's range, Ships in Scaling's range, its row)
        (key, game[key][0][column], cells[column], (cells, span))
        for key, (cells, span) in mod.items()
        if key in game and key != "key" and len(cells) > column and len(game[key][0]) > column
    ]
    edits: list[tuple[int, int, bytes]] = []
    notes: list[str] = []
    for key, was, now, (cells, (start, end)) in pairs:
        others = [n for k, w, n, _ in pairs if w == was and k != key]
        if len(others) < 2 or len(set(others)) != 1 or now == others[0]:
            continue
        want = others[0]
        line = b";".join(want if i == column else c for i, c in enumerate(cells))
        edits.append((start, end, line))
        notes.append(
            f"{key}: range {now.decode()} → {want.decode()}, as for the game's {was.decode()}"
        )
    if not edits:
        raise FixError("Every range in Ships in Scaling's copy follows its own scaling now.")
    return {MUTATION_WEAPONS: _edit(data, edits)}, notes


def _csv(data: bytes) -> dict[str, tuple[list[bytes], tuple[int, int]]]:
    """A component .csv's rows: the first cell to the cells and where the row
    is, without its line end. Comment lines are left out."""
    rows: dict[str, tuple[list[bytes], tuple[int, int]]] = {}
    at = 0
    for line in data.splitlines(keepends=True):
        text = line.rstrip(b"\r\n")
        if text.strip() and not text.lstrip(BOM).startswith(b"#"):
            cells = text.split(b";")
            rows.setdefault(
                cells[0].lstrip(BOM).decode("utf-8", "replace"), (cells, (at, at + len(text)))
            )
        at += len(line)
    return rows


def _csv_column(rows: dict[str, tuple[list[bytes], tuple[int, int]]], name: str) -> int:
    header = rows.get("key")
    if header is None or name.encode() not in header[0]:
        raise FixError(f"{MUTATION_WEAPONS} has no {name} column.")
    return header[0].index(name.encode())


# 18. Trait resources still filed under planet_pops, which 4.5.2 keeps for species


POPS = b"planet_pops"
POPS_TRAITS = b"planet_pops_traits"
TRAIT_MODS = {
    PLANETARY_DIVERSITY: "Planetary Diversity",
    ASCENSION_WORLDS: "Ascension Worlds",
    MORE_EVENTS: "More Events Mod",
}
# 4.5.2: "The Shroud-Warped leader trait and the Unemployment Benefits modifier no
# longer scale with the number of traits a species has." An _add modifier applies
# once per resource table under its category, so each trait's table moved to
# planet_pops_traits. The archetype's stays on planet_pops.


def fix_trait_categories(layers: Layers) -> Made:
    """Copies of each trait in use that files its resources under planet_pops,
    with the game's planet_pops_traits instead, in a file that sorts first and
    one that sorts last. A trait another fix copies is left to it."""
    if POPS_TRAITS.decode() not in layers.defined("common/economic_categories"):
        raise FixError(f"The game has no {POPS_TRAITS.decode()} category now.")
    copied_elsewhere = {BUDDING, AQUATIC}
    bodies: list[bytes] = []
    header: dict[str, str] = {}
    counts: dict[str, int] = {}  # mod name -> traits mended
    notes: list[str] = []
    for trait, (layer, path) in layers.defined("common/traits").items():
        data = layers.read(layer, path)
        entry = next((e for e in scan(data) if e.key == trait.encode() and e.block), None)
        if entry is None:
            continue
        edits = [
            (c.value, c.end, POPS_TRAITS)
            for table in children(data, entry)
            if table.key == b"resources" and table.block
            for c in children(data, table)
            if c.key == b"category" and data[c.value : c.end] == POPS
        ]
        if not edits:
            continue
        if trait in copied_elsewhere:
            notes.append(f"{trait} is copied by another fix. Skipped.")
            continue
        body = _mended(data, entry, edits)
        found = _copied_variables(layers, data, entry, body)
        if any(header.get(name, value) != value for name, value in found):
            notes.append(f"{trait} uses a variable another trait defines differently. Skipped.")
            continue
        header.update(found)
        bodies.append(body)
        mod = TRAIT_MODS.get(layer, layer)
        counts[mod] = counts.get(mod, 0) + 1
    if not bodies:
        raise FixError(f"No trait in use files its resources under {POPS.decode()} now.")
    top = "".join(f"{name} = {value}\n" for name, value in sorted(header.items()))
    text = ((top + "\n" if top else "").encode() + b"\n\n".join(bodies)).replace(b"\r\n", b"\n")
    mended = ", ".join(f"{n} from {mod}" for mod, n in counts.items())
    notes.insert(0, f"{sum(counts.values())} traits ({mended}) use {POPS_TRAITS.decode()}")
    return _trait_files(layers, "trait_categories", text + b"\n"), notes


# 19. Planetary Diversity's and Ascension Worlds' copies miss two of the game's fixes


BUDDING = "trait_lithoid_budding"
# Both ship a whole 04_species_traits.txt. Ascension Worlds' replaces Planetary Diversity's.
BUDDING_MODS = {PLANETARY_DIVERSITY: "Planetary Diversity", ASCENSION_WORLDS: "Ascension Worlds"}
POP_MODIFIER = b"triggered_planet_pop_group_modifier_for_species"
DIVIDE = b"divide_over_pop_groups"
GAME_RULES = "common/game_rules"
TERRAFORM = "can_terraform_planet"


def fix_ascension_worlds(layers: Layers) -> Made:
    """Lithoid Budding, from Planetary Diversity or Ascension Worlds, and
    Ascension Worlds' terraforming rule, with the game's lines they lack. A
    check Ascension Worlds comments out on purpose stays out."""
    files: dict[str, bytes] = {}
    notes: list[str] = []
    for part in (_budding, _terraform):
        try:
            made, note = part(layers)
        except FixError as why:
            notes.append(f"{why} Skipped.")
            continue
        files |= made
        notes.append(note)
    if not files:
        raise FixError("The trait and rule match the game's now.")
    return files, notes


def _budding(layers: Layers) -> tuple[dict[str, bytes], str]:
    """Each of the trait's pop modifiers gets the game's `divide_over_pop_groups`
    where it lacks one. 4.5.2 gave the Massive Crater's its full bonus."""
    traits = layers.defined("common/traits")
    owner = traits.get(BUDDING, ("",))[0]
    if owner not in BUDDING_MODS:
        raise FixError(f"{BUDDING} doesn't come from Planetary Diversity or Ascension Worlds now.")
    data = layers.read(*traits[BUDDING])
    entry = next(e for e in scan(data) if e.key == BUDDING.encode() and e.block)
    game_data, game_entry = _game_entry(layers, "common/traits", BUDDING)
    theirs = [c for c in children(data, entry) if c.key == POP_MODIFIER and c.block]
    ours = [c for c in children(game_data, game_entry) if c.key == POP_MODIFIER and c.block]
    if len(theirs) != len(ours):
        raise FixError(f"{BUDDING} has {len(theirs)} pop modifiers, the game's {len(ours)}.")
    edits: list[tuple[int, int, bytes]] = []
    for mod, game in zip(theirs, ours, strict=True):
        want = next((c for c in children(game_data, game) if c.key == DIVIDE), None)
        if want is None or any(c.key == DIVIDE for c in children(data, mod)):
            continue
        after = next((c for c in children(data, mod) if c.key == b"potential"), None)
        at = after.end if after is not None else mod.inside[0]
        edits.append((at, at, b"\n\t\t" + game_data[want.start : want.end]))
    if not edits:
        raise FixError(f"{BUDDING}'s pop modifiers divide as the game's do now.")
    text = _copy(layers, data, entry, _mended(data, entry, edits))
    note = (
        f"{BUDDING}, from {BUDDING_MODS[owner]}: {len(edits)} pop modifier gets the game's "
        f"{DIVIDE.decode()}"
    )
    return _trait_files(layers, "lithoid_budding", text), note


def _terraform(layers: Layers) -> tuple[dict[str, bytes], str]:
    """The rule gets each of the game's custom tooltips it lacks, by fail
    text. One it has in a comment was taken out on purpose, and stays out."""
    found = _game_rule(layers, TERRAFORM)
    if found is None or found[0] != ASCENSION_WORLDS:
        raise FixError(f"{TERRAFORM} doesn't come from Ascension Worlds now.")
    _, data, entry = found
    game_data, game_entry = _game_entry(layers, GAME_RULES, TERRAFORM)
    have = {_fail_text(data, c) for c in children(data, entry)}
    written = data[entry.start : entry.end]  # comments included
    added: dict[str, bytes] = {}  # fail text -> the game's check
    kept_out: list[str] = []
    for check in children(game_data, game_entry):
        text = _fail_text(game_data, check)
        if not text or text in have:
            continue
        if text.encode() in written:
            kept_out.append(text)
            continue
        added[text] = game_data[check.start : check.end]
    if not added:
        raise FixError(f"{TERRAFORM} has every game check it doesn't leave out on purpose now.")
    at = entry.inside[0]
    insert = b"".join(b"\n\t" + check + b"\n" for check in added.values())
    body = _mended(data, entry, [(at, at, insert)])
    note = f"{TERRAFORM}: adds {', '.join(added)}"
    if kept_out:
        note += f"; keeps out {', '.join(kept_out)}, as Ascension Worlds chose"
    return {_last_file(layers, GAME_RULES, "terraform"): _copy(layers, data, entry, body)}, note


def _game_rule(layers: Layers, rule: str) -> tuple[str, bytes, Entry] | None:
    return _last_definition(layers, GAME_RULES, rule)


def _last_definition(layers: Layers, folder: str, key: str) -> tuple[str, bytes, Entry] | None:
    """The definition the game uses in a folder where the last by file name
    wins, with its layer and the file it's in."""
    found: tuple[str, bytes, Entry] | None = None
    for layer, path in layers.ordered(folder):
        data = layers.read(layer, path)
        for entry in scan(data):
            if entry.key == key.encode() and entry.block:
                found = (layer, data, entry)
    return found


def _fail_text(data: bytes, check: Entry) -> str:
    if check.key != b"custom_tooltip" or not check.block:
        return ""
    return (value_of(data, check, b"fail_text") or b"").decode().strip('"')


# 25. Lines in Planetary Diversity's, Ascension Worlds' and More Arcologies'
# translations the game can't read


TEXT_MODS = {
    PLANETARY_DIVERSITY: "Planetary Diversity",
    ASCENSION_WORLDS: "Ascension Worlds",
    MORE_ARCOLOGIES: "More Arcologies",
}
_LINE = re.compile(r'^\s*([^\s:#"]+)\s*:\s*\d*\s*"(.*)"\s*(?:#.*)?$')
_NO_CLOSE = re.compile(r'^\s*([^\s:#"]+)\s*:\s*\d*\s*"[^"]*$')
_NO_OPEN = re.compile(r'^\s*([^\s:#"]+)\s*:\s*\d*\s*()[^"\s][^"]*"$')


def fix_broken_text(layers: Layers) -> Made:
    """Each of the mods' localisation files with a line the game can't read,
    whole, with the line mended. A whole file at the same path replaces the
    mod's. A replace/ file couldn't: the mod's broken line would still be read."""
    present = {layer.key for layer in layers.layers}
    files: dict[str, bytes] = {}
    notes: list[str] = []
    for mod, name in TEXT_MODS.items():
        if mod not in present:
            continue
        english = [
            [e.key.decode("utf-8", "replace") for e in keys(layers.read(mod, path))]
            for path in layers.paths(mod, "localisation", ".yml")
            if language(layers.read(mod, path)) == "l_english"
        ]
        for path in layers.paths(mod, "localisation", ".yml"):
            data = layers.read(mod, path)
            if not language(data):
                continue
            try:
                mended, changes = mend_text(data, english)
            except FixError as why:
                notes.append(f"{path}: {why} Skipped.")
                continue
            if not changes:
                continue
            if (winner := layers.winner(path)) != mod:
                notes.append(f"{path} now comes from {winner}, not {name}. Skipped.")
                continue
            files[path] = mended
            notes += [f"{path}: {change}" for change in changes]
    if not files:
        raise FixError("The game can read every line of their text files now.")
    return files, notes


def mend_text(data: bytes, english: Sequence[list[str]]) -> tuple[bytes, list[str]]:
    """A localisation file with each line the game can't read mended, and what
    was done. Text that starts with its own key again, as a bad paste left in
    several of Planetary Diversity's translations, loses the copy. `english` is
    the mod's English keys, file by file, in order: a line of text with no key
    gets the key the English file has in its place, or is taken out if the file
    has that key elsewhere. Raises FixError for a line no rule mends."""
    start = len(BOM) if data.startswith(BOM) else 0
    try:
        lines = data[start:].decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError as error:
        raise FixError(f"Isn't UTF-8 at byte {error.start}.") from error
    bodies = [line.rstrip("\r\n") for line in lines]
    named = [
        found.group(1)
        if (found := _LINE.match(b) or _NO_CLOSE.match(b) or _NO_OPEN.match(b))
        else None
        for b in bodies
    ]
    have = {key for key in named if key}
    out: list[str] = []
    changes: list[str] = []
    header = False
    for i, (line, body) in enumerate(zip(lines, bodies, strict=True)):
        end, stripped, n = line[len(body) :], body.strip(), i + 1
        if not stripped or stripped.startswith("#"):
            out.append(line)
        elif not header:  # the language line
            header = True
            out.append(line)
        elif found := _LINE.match(body):
            key, value = found.group(1), found.group(2)
            doubled = re.match(rf'\s*{re.escape(key)}\s*:\s*\d*\s*"', value)
            if doubled:
                at = found.start(2)
                out.append(body[:at] + value[doubled.end() :] + body[found.end(2) :] + end)
                changes.append(f"line {n}: {key}'s text no longer starts with its own key")
            else:
                out.append(line)
        elif stripped == '"':
            changes.append(f"line {n}: a stray quote taken out")
        elif found := _NO_CLOSE.match(body):
            out.append(body.rstrip() + '"' + end)
            changes.append(f"line {n}: {found.group(1)}'s closing quote added")
        elif found := _NO_OPEN.match(body):
            at = found.start(2)
            out.append(body[:at] + '"' + body[at:] + end)
            changes.append(f"line {n}: {found.group(1)}'s opening quote added")
        else:
            before = next((k for k in reversed(named[:i]) if k), None)
            after = next((k for k in named[i + 1 :] if k), None)
            key = _english_key(english, before, after)
            if key is None:
                raise FixError(f"Line {n} has no key, and the English text doesn't say which.")
            if key in have:  # the mod added the key elsewhere, and left this line
                changes.append(
                    f"line {n}: text with no key taken out, as {key} is on line "
                    f"{named.index(key) + 1}"
                )
                continue
            indent, text = body[: len(body) - len(body.lstrip())], stripped.strip('"')
            out.append(f'{indent}{key}: "{text}"{end}')
            changes.append(f"line {n}: the text gets its key, {key}, from the English file")
    return data[:start] + "".join(out).encode(), changes


def _english_key(english: Sequence[list[str]], before: str | None, after: str | None) -> str | None:
    """The key an English file has between `before` and `after`."""
    for order in english:
        if before is None or before not in order:
            continue
        at = order.index(before) + 1
        if at < len(order) and order[at + 1 : at + 2] in ([after], []):
            return order[at]
    return None


# 26. More Events Mod's Under the Blanket story picks leaders the game won't give
# its traits, and starts for Fallen Empires


BLANKET_START = "mem_under_blanket.1"  # starts the story for any empire but a homicidal one
BLANKET_PICKS = "mem_under_blanket.2"  # picks its scientists, an autocracy's ruler and heir too
NORMAL_TRAIT = "can_leader_get_normal_trait"  # the game rule that refuses those two normal traits
NORMAL_TRAIT_CHECK = b"can_leader_get_normal_trait_trigger"  # the trigger the rule calls
NORMAL_EMPIRE = b"Root.Owner = { is_country_type = default }"  # as the game's Strange Worlds


def fix_under_blanket(layers: Layers) -> Made:
    """Copies of the story's first two events, in a file that sorts first. Its
    scientist picks leave out leaders the game won't give a normal trait, so the
    traits its endings give stick. It starts only for normal empires."""
    events: list[bytes] = []
    notes: list[str] = []
    for part in (_blanket_start, _blanket_picks):
        try:
            event, note = part(layers)
        except FixError as why:
            notes.append(f"{why} Skipped.")
            continue
        events.append(event)
        notes.append(note)
    if not events:
        raise FixError(
            "The story starts only for normal empires, and picks leaders who can take "
            "its traits, now."
        )
    namespace = BLANKET_PICKS.rpartition(".")[0]
    text = f"namespace = {namespace}\n\n".encode() + _joined(events)
    return {_first_file(layers, "events", "under_blanket"): text}, notes


def _blanket_start(layers: Layers) -> tuple[bytes, str]:
    data, entry = _event_entry(layers, BLANKET_START)
    trigger = next((c for c in children(data, entry) if c.key == b"trigger" and c.block), None)
    if trigger is None:
        raise FixError(f"{BLANKET_START} has no trigger now.")
    if b"is_country_type" in _COMMENT.sub(b"", data[trigger.start : trigger.end]):
        raise FixError(f"{BLANKET_START} checks the empire's type now.")
    at = trigger.inside[0]
    body = _mended(data, entry, [(at, at, b"\n\t\t" + NORMAL_EMPIRE)])
    return _copy(layers, data, entry, body), f"{BLANKET_START}: starts only for normal empires"


def _blanket_picks(layers: Layers) -> tuple[bytes, str]:
    """Each block that picks a scientist gets the game's check beside it."""
    _check_normal_trait_rule(layers)
    data, entry = _event_entry(layers, BLANKET_PICKS)
    immediate = next((c for c in children(data, entry) if c.key == b"immediate" and c.block), None)
    if immediate is None:
        raise FixError(f"{BLANKET_PICKS} has no immediate block now.")
    edits = _normal_trait_edits(data, _blocks(data, immediate), "scientist")
    if not edits:
        raise FixError(f"{BLANKET_PICKS} picks only leaders who can take normal traits now.")
    body = _mended(data, entry, edits)
    note = (
        f"{BLANKET_PICKS}: {len(edits)} scientist picks leave out an autocracy's ruler "
        f"and heir, who can't take normal traits ({NORMAL_TRAIT})"
    )
    return _copy(layers, data, entry, body), note


def _check_normal_trait_rule(layers: Layers) -> None:
    """Raises FixError unless the game's rule still calls the trigger the fixes add."""
    rule = _game_rule(layers, NORMAL_TRAIT)
    if rule is None or NORMAL_TRAIT_CHECK not in _COMMENT.sub(
        b"", rule[1][rule[2].start : rule[2].end]
    ):
        raise FixError(
            f"The game rule {NORMAL_TRAIT} doesn't call {NORMAL_TRAIT_CHECK.decode()} now."
        )
    if NORMAL_TRAIT_CHECK.decode() not in layers.defined("common/scripted_triggers"):
        raise FixError(f"Nothing defines {NORMAL_TRAIT_CHECK.decode()} now.")


def _normal_trait_edits(
    data: bytes, blocks: list[Entry], leader_class: str | None = None
) -> list[tuple[int, int, bytes]]:
    """The game's check after each `leader_class = …` line in `blocks`, of
    `leader_class` or any, where the block doesn't have it already."""
    edits: list[tuple[int, int, bytes]] = []
    for block in blocks:
        inner = children(data, block)
        if any(c.key == NORMAL_TRAIT_CHECK for c in inner):
            continue
        for c in inner:
            if c.key != b"leader_class" or c.block:
                continue
            if leader_class is not None and _text(data, c) != leader_class:
                continue
            before = data[data.rfind(b"\n", 0, c.start) + 1 : c.start]
            gap = b" " if before.strip() else b"\n" + before  # on its own line, or not
            edits.append((c.end, c.end, gap + NORMAL_TRAIT_CHECK + b" = yes"))
    return edits


# 27. Planetary Diversity's Aquatic trait misses the game's 4.5.2 AI weight


AQUATIC = "trait_aquatic"
# 4.5.2: "The AI now values the Aquatic trait on species that use the Wet Climate
# Mods planet preference."
_HAS_TRAIT = re.compile(rb"has_trait\s*=\s*(\w+)")


def fix_aquatic(layers: Layers) -> Made:
    """A copy of Planetary Diversity's Aquatic trait with the game's AI weight,
    in a file that sorts first and one that sorts last. Only while the two
    weights differ by the traits the game's checks and nothing else, so no
    choice of theirs is undone."""
    traits = layers.defined("common/traits")
    if traits.get(AQUATIC, ("",))[0] != PLANETARY_DIVERSITY:
        raise FixError(f"{AQUATIC} doesn't come from Planetary Diversity now.")
    data = layers.read(*traits[AQUATIC])
    entry = next(e for e in scan(data) if e.key == AQUATIC.encode() and e.block)
    game_data, game_entry = _game_entry(layers, "common/traits", AQUATIC)
    theirs = _ai_weight(data, entry)
    ours = _ai_weight(game_data, game_entry)
    their_text = _COMMENT.sub(b"", data[theirs.start : theirs.end])
    game_text = _COMMENT.sub(b"", game_data[ours.start : ours.end])
    added = sorted(set(_HAS_TRAIT.findall(game_text)) - set(_HAS_TRAIT.findall(their_text)))
    if not added:
        raise FixError(f"{AQUATIC}'s ai_weight checks every trait the game's does now.")
    without = _HAS_TRAIT.sub(lambda m: b"" if m[1] in added else m[0], game_text)
    if _weight_words(without) != _weight_words(their_text):
        raise FixError(f"{AQUATIC}'s ai_weight differs from the game's in more than its traits.")
    body = _mended(data, entry, [(theirs.start, theirs.end, game_data[ours.start : ours.end])])
    named = ", ".join(t.decode() for t in added)
    note = f"{AQUATIC}, from Planetary Diversity: its ai_weight gets the game's {named}"
    return _trait_files(layers, "aquatic", _copy(layers, data, entry, body)), [note]


def _weight_words(text: bytes) -> list[bytes]:
    """`text`'s words, with NOT read as NOR: the game reads a NOT of several
    checks as NOR, and Planetary Diversity's copy has NOT of one."""
    return [b"NOR" if w == b"NOT" else w for w in text.split()]


def _ai_weight(data: bytes, entry: Entry) -> Entry:
    found = next((c for c in children(data, entry) if c.key == b"ai_weight" and c.block), None)
    if found is None:
        raise FixError(f"{AQUATIC} has no ai_weight in one of its copies now.")
    return found


# 28. shrimpAI's Hyper Relay misses the game's 4.5.2 clause for Nomadic empires


MEGASTRUCTURES = "common/megastructures"
HYPER_RELAY = "hyper_relay"
# 4.5.2: "Fixed Gateways, Hyper-Relays and the Grand Archive not being buildable by
# Nomadic empires in some cases." The game's surveyed-system check lets an empire
# build at its own waystation. shrimpAI's copy, from 4.5.1, doesn't.
# 4.6: "Starbases and some megastructures now provide Ideological Push." The game's
# Hyper Relay has it in these blocks, and Networked Movement's edict raises it.
# shrimpAI 2.0.12 has both blocks. The check stays in case a later copy lacks them.
STATION_MODIFIERS = (b"station_modifier", b"triggered_station_modifier")


def fix_hyper_relay(layers: Layers) -> Made:
    """A copy of shrimpAI's Hyper Relay, in a file that sorts last, with each
    clause it lacks from the game's own `possible` checks: in each custom
    tooltip's OR, matched by fail text. shrimpAI's own clauses stay. It also
    gets the game's STATION_MODIFIERS blocks it lacks."""
    found = _last_definition(layers, MEGASTRUCTURES, HYPER_RELAY)
    if found is None or found[0] != SHRIMPAI:
        raise FixError(f"{HYPER_RELAY} doesn't come from shrimpAI now.")
    _, data, entry = found
    game_data, game_entry = _game_entry(layers, MEGASTRUCTURES, HYPER_RELAY)
    theirs = _tooltip_ors(data, entry)
    edits: list[tuple[int, int, bytes]] = []
    added: list[str] = []
    for text, game_or in _tooltip_ors(game_data, game_entry).items():
        if text not in theirs:
            continue
        their_or = theirs[text]
        have = {_clause(data, c) for c in children(data, their_or)}
        anchor: Entry | None = None  # shrimpAI's copy of the game clause before it
        for clause in children(game_data, game_or):
            words = _clause(game_data, clause)
            if words in have:
                anchor = next(c for c in children(data, their_or) if _clause(data, c) == words)
                continue
            first = anchor or next(iter(children(data, their_or)), None)
            at = _line_end(data, anchor, their_or) if anchor else their_or.inside[0]
            indent = _indent(data, first) if first else b"\t"
            edits.append((at, at, b"\n" + indent + game_data[clause.start : clause.end]))
            added.append(text)
    blocks, names = _lacked_blocks(data, entry, game_data, game_entry, STATION_MODIFIERS)
    if not edits and not blocks:
        raise FixError(f"{HYPER_RELAY} has every clause and block of the game's it needs now.")
    body = _mended(data, entry, edits + blocks)
    path = _last_file(layers, MEGASTRUCTURES, "hyper_relay")
    notes = []
    if added:
        tooltips = ", ".join(sorted(set(added)))
        notes.append(f"{HYPER_RELAY}, from shrimpAI: adds the game's clause to {tooltips}")
    if names:
        notes.append(f"{HYPER_RELAY}, from shrimpAI: gets the game's {', '.join(names)}")
    return {path: _copy(layers, data, entry, body)}, notes


def _lacked_blocks(
    data: bytes,
    entry: Entry,
    game_data: bytes,
    game_entry: Entry,
    keys: Sequence[bytes],
    gap: bytes = b"\n\n",
) -> tuple[list[tuple[int, int, bytes]], list[str]]:
    """Edits adding the game's blocks named in `keys` that a mod's copy lacks, each
    after the last block before it in the game's that the copy has, `gap` before
    each, and their names."""
    mine = children(data, entry)
    have = {c.key for c in mine}
    inserts: dict[int, list[bytes]] = {}
    names: list[str] = []
    anchor: Entry | None = None
    for block in children(game_data, game_entry):
        if block.key in have:
            anchor = next(c for c in mine if c.key == block.key)
        elif block.key in keys:
            at = anchor.end if anchor else entry.inside[0]
            inserts.setdefault(at, []).append(game_data[block.start : block.end])
            names.append(block.key.decode())
    if not inserts:
        return [], []
    indent = _indent(data, mine[0]) if mine else b"\t"
    edits = [
        (at, at, b"".join(gap + indent + text for text in texts)) for at, texts in inserts.items()
    ]
    return edits, names


def _tooltip_ors(data: bytes, entry: Entry) -> dict[str, Entry]:
    """Each custom tooltip's OR in `entry`'s `possible`, at any depth, by fail text."""
    possible = next((c for c in children(data, entry) if c.key == b"possible" and c.block), None)
    if possible is None:
        return {}
    found: dict[str, Entry] = {}
    for tooltip in _blocks(data, possible):
        text = _fail_text(data, tooltip)
        either = next((c for c in children(data, tooltip) if c.key == b"OR" and c.block), None)
        if text and either is not None:
            found[text] = either
    return found


def _clause(data: bytes, entry: Entry) -> bytes:
    """`entry`'s text without comments or spacing, to compare two copies."""
    return b"".join(_COMMENT.sub(b"", data[entry.start : entry.end]).split())


def _indent(data: bytes, entry: Entry) -> bytes:
    line = data.rfind(b"\n", 0, entry.start) + 1
    return data[line : entry.start]


def _line_end(data: bytes, entry: Entry, inside: Entry) -> int:
    """The end of `entry`'s line, past any comment on it, or `entry`'s own end
    when `inside` closes on that line."""
    end = data.find(b"\n", entry.end)
    if end == -1 or end > inside.inside[1]:
        return entry.end
    return end - 1 if data[end - 1 : end] == b"\r" else end


# 29. Starbase Extended's module bonuses check buildings nothing defines


STARBASE_MODULES = "common/starbase_modules"
STARBASE_BUILDINGS = "common/starbase_buildings"
# Each missing building, to Starbase Extended's own building of its kind (decision 46).
# Its Asteroid Mining checks mining_manager, and its Space Foundry and Space Factory
# check assembly_line_manufacturing. Mining Experts needs Asteroid Mining, and Chain
# Manufacturing boosts alloys and consumer goods.
SBX_BUILDINGS = {
    "mining_manager": "mining_experts",
    "assembly_line_manufacturing": "chain_manufacturing",
}
_HAS_BUILDING = re.compile(rb"\bhas_starbase_building\s*=\s*(\w+)")


def fix_sbx_bonus_buildings(layers: Layers) -> Made:
    """Copies of Starbase Extended's modules whose bonuses check a building
    nothing defines, checking its own building of that kind instead, in a file
    that sorts last. A missing building that's defined now is left alone."""
    buildings = layers.defined(STARBASE_BUILDINGS)
    swaps: dict[bytes, bytes] = {}
    skipped: list[str] = []
    for old, new in SBX_BUILDINGS.items():
        if old in buildings:
            skipped.append(f"{old} is defined now.")
        elif new not in buildings:
            skipped.append(f"Nothing defines {new} now.")
        else:
            swaps[old.encode()] = new.encode()
    if not swaps:
        raise FixError(" ".join(skipped))
    used: dict[bytes, tuple[str, bytes, Entry]] = {}  # the definition the game uses
    for layer, path in layers.ordered(STARBASE_MODULES):
        data = layers.read(layer, path)
        for entry in scan(data):
            if entry.block:
                used[entry.key] = (layer, data, entry)
    bodies: list[bytes] = []
    header: dict[str, str] = {}
    notes = [f"{why} Skipped." for why in skipped]
    for key, (layer, data, entry) in used.items():
        if layer != STARBASE_EXTENDED:
            continue
        found = [
            m
            for m in _HAS_BUILDING.finditer(data, entry.start, entry.end)
            if m[1] in swaps and b"#" not in data[data.rfind(b"\n", 0, m.start()) + 1 : m.start()]
        ]
        if not found:
            continue
        body = _mended(data, entry, [(m.start(1), m.end(1), swaps[m[1]]) for m in found])
        variables = _copied_variables(layers, data, entry, body)
        if any(header.get(name, value) != value for name, value in variables):
            notes.append(f"{key.decode()} uses a variable another module defines differently.")
            continue
        header.update(variables)
        bodies.append(body)
        olds = sorted({m[1].decode() for m in found})
        checks = ", ".join(f"{swaps[o.encode()].decode()} for {o}" for o in olds)
        notes.append(f"{key.decode()}, from Starbase Extended: checks {checks}")
    if not bodies:
        names = " or ".join(o.decode() for o in swaps)
        raise FixError(f"No Starbase Extended module in use checks {names} now.")
    top = "".join(f"{name} = {value}\n" for name, value in sorted(header.items()))
    text = ((top + "\n" if top else "").encode() + b"\n\n".join(bodies)).replace(b"\r\n", b"\n")
    return {_last_file(layers, STARBASE_MODULES, "sbx_buildings"): text + b"\n"}, notes


# 30. Starbase Extended's starbase window predates 4.5


SBX_VIEW = "interface/zzz_sbx_3_0_starbase_view.gui"
UIOD_VIEW = "interface/starbase_view.gui"
VIEW = b"starbase_view"
SLOT = b"starbase_view_current_component_grid_entry"  # one module or building slot
SLOT_GRIDS = (b"modules_grid", b"buildings_grid")
GRID_FIELDS = (b"slotSize", b"max_slots_horizontal")
# Starbase Extended swaps Upgrade and Station Details, so Upgrade isn't just above
# Dismantle (decision 47). The same swap in UI Overhaul Dynamic's header, worked out
# against its 4.5.2 window. Each element by the box it's directly in, its type and
# name: {field: (its value, ours)}.
_BOX, _TEXT, _BUTTON = b"containerWindowType", b"instantTextBoxType", b"buttonType"
BUTTON_SWAP: dict[tuple[bytes, bytes, bytes], dict[bytes, tuple[bytes, bytes]]] = {
    (b"starbase_tab", _BOX, b"upgrade_info"): {
        b"position": (b"{ x = -10 y = 40 }", b"{ x = 10 y = 75 }"),
        b"orientation": (b"upper_right", b"upper_left"),
        b"origo": (b"upper_right", b"upper_left"),
    },
    (b"upgrade_info", _TEXT, b"next_class_name"): {
        b"position": (b"{ x = 0 y = 4 }", b"{ x = 44 y = 4 }"),
        b"format": (b"right", b"left"),
    },
    (b"upgrade_info", _BUTTON, b"upgrade"): {
        b"position": (b"{ x = -35 y = 4 }", b"{ x = 4 y = 4 }"),
        b"orientation": (b"upper_right", b"upper_left"),
    },
    (b"class_info", _BUTTON, b"details"): {
        b"position": (b"{ x = 4 y = -35 }", b"{ x = -45 y = 4 }"),
        b"orientation": (b"lower_left", b"upper_right"),
    },
}
EMPTIED = (
    b"# Emptied by the Cold Steel Mix patch (fix 30): the game uses UI Overhaul Dynamic's\n"
    b"# starbase window, with Starbase Extended's slot sizes, from the patch's own file.\n"
)


def fix_starbase_view(layers: Layers) -> Made:
    """Starbase Extended's window file emptied, so UI Overhaul Dynamic's 4.5
    windows are used again, and a copy of its starbase window and slot, in a
    file that sorts last, with Starbase Extended's slot sizes and its swap of
    Upgrade and Station Details. Only while Starbase Extended's window lacks
    some of UI Overhaul Dynamic's elements."""
    definers = _gui_definers(layers, (VIEW, SLOT))
    if not definers or definers[-1] != (STARBASE_EXTENDED, SBX_VIEW):
        raise FixError(f"{VIEW.decode()} doesn't come from Starbase Extended's {SBX_VIEW} now.")
    _expect_winner(layers, UIOD_VIEW, UI_OVERHAUL, "UI Overhaul Dynamic")
    sbx = layers.read(STARBASE_EXTENDED, SBX_VIEW)
    sbx_view, sbx_slot = _gui_window(sbx, VIEW), _gui_window(sbx, SLOT)
    data = layers.read(UI_OVERHAUL, UIOD_VIEW)
    view, slot = _gui_window(data, VIEW), _gui_window(data, SLOT)
    if sbx_view is None or sbx_slot is None or view is None or slot is None:
        raise FixError(f"{SBX_VIEW} or {UIOD_VIEW} lacks {VIEW.decode()} or its slot now.")
    missing = sorted(_gui_names(data, view) - _gui_names(sbx, sbx_view))
    if not missing:
        raise FixError(
            f"Starbase Extended's {VIEW.decode()} has every element UI Overhaul's has now."
        )
    notes = [f"Starbase Extended's window lacks {', '.join(n.decode() for n in missing)}"]
    edits: list[tuple[int, int, bytes]] = []
    for grid in SLOT_GRIDS:
        theirs = _gui_element(sbx, sbx_view, b"gridBoxType", grid)
        ours = _gui_element(data, view, b"gridBoxType", grid)
        for setting in GRID_FIELDS:
            edits.append(_field_edit(data, ours, setting, _field_value(sbx, theirs, setting)))
    try:
        swap = _button_swap(data, view)
        notes.append("Upgrade and Station Details swap places, as in Starbase Extended")
    except FixError as why:
        swap = []
        notes.append(f"{why} The button swap is skipped.")
    view_body = _mended(data, view, edits + swap)
    slot_edits = [_field_edit(data, slot, b"size", _field_value(sbx, sbx_slot, b"size"))]
    for theirs in children(sbx, sbx_slot):
        scale = value_of(sbx, theirs, b"scale")
        named = value_of(sbx, theirs, b"name")
        if scale is None or named is None:
            continue
        ours = _gui_element(data, slot, theirs.key, named, deep=False)
        if any(c.key == b"scale" for c in children(data, ours)):
            slot_edits.append(_field_edit(data, ours, b"scale", scale))
            continue
        name_line = next(c for c in children(data, ours) if c.key == b"name")
        slot_edits.append(
            (name_line.end, name_line.end, b"\n" + _indent(data, name_line) + b"scale = " + scale)
        )
    slot_body = _mended(data, slot, slot_edits)
    file_vars = _variables(data)
    used = sorted({"@" + m.decode() for m in _VARIABLE.findall(view_body + slot_body)})
    header = b"".join(
        data[file_vars[n].start : file_vars[n].end] + b"\n" for n in used if n in file_vars
    )
    text = header + b"guiTypes = {\n\t" + view_body + b"\n\t" + slot_body + b"\n}\n"
    rivals = [p.rpartition("/")[2] for _, p in definers]
    file_name = winning_name(rivals, f"{TAIL}_starbase_view.gui", first=False)
    if file_name is None:
        raise FixError(f"No file name sorts after the other files with {VIEW.decode()}.")
    notes.append("Module and building slots take Starbase Extended's sizes")
    return {SBX_VIEW: EMPTIED, f"interface/{file_name}": text.replace(b"\r\n", b"\n")}, notes


def _button_swap(data: bytes, view: Entry) -> list[tuple[int, int, bytes]]:
    """`BUTTON_SWAP`'s edits to `view`. FixError if a value it changes isn't
    the one it was worked out against."""
    edits: list[tuple[int, int, bytes]] = []
    for (box, kind, name), fields in BUTTON_SWAP.items():
        element = _gui_element(data, _gui_element(data, view, _BOX, box), kind, name, deep=False)
        for key, (was, now) in fields.items():
            found = next((c for c in children(data, element) if c.key == key), None)
            if found is None or b" ".join(data[found.value : found.end].split()) != was:
                raise FixError(f"{name.decode()}'s {key.decode()} has changed.")
            edits.append((found.value, found.end, now))
    return edits


def _gui_definers(layers: Layers, names: Sequence[bytes]) -> list[tuple[str, str]]:
    """Each (layer, path) whose file defines a top-level window in `names`, in
    the order the game reads them: the last wins."""
    return [
        (layer, path)
        for layer, path in layers.ordered("interface", ".gui")
        if any(_gui_window(layers.read(layer, path), name) for name in names)
    ]


def _gui_window(data: bytes, name: bytes) -> Entry | None:
    return next(
        (
            w
            for types in scan(data)
            if types.key == b"guiTypes"
            for w in children(data, types)
            if w.block and value_of(data, w, b"name") == name
        ),
        None,
    )


def _gui_names(data: bytes, window: Entry) -> set[bytes]:
    return {n for b in _blocks(data, window) if (n := value_of(data, b, b"name")) is not None}


def _gui_element(data: bytes, window: Entry, kind: bytes, name: bytes, deep: bool = True) -> Entry:
    """The one element of type `kind` named `name` inside `window`: at any depth,
    or only directly inside it."""
    inside = _blocks(data, window) if deep else children(data, window)
    found = [e for e in inside if e.key == kind and value_of(data, e, b"name") == name]
    if len(found) != 1:
        raise FixError(
            f"{window.key.decode()} has {len(found)} {kind.decode()} {name.decode()} now."
        )
    return found[0]


def _field_value(data: bytes, element: Entry, field: bytes) -> bytes:
    found = next((c for c in children(data, element) if c.key == field), None)
    if found is None:
        raise FixError(f"An element has no {field.decode()} now.")
    return data[found.value : found.end]


def _field_edit(data: bytes, element: Entry, field: bytes, value: bytes) -> tuple[int, int, bytes]:
    found = next((c for c in children(data, element) if c.key == field), None)
    if found is None:
        raise FixError(f"An element has no {field.decode()} now.")
    return found.value, found.end, value


# 31. Starbase Extended's starbase models are old copies of the game's


SBX_MODELS = "gfx/models/ships/starbases"
_SOUND = re.compile(rb'\bsoundeffect\s*=\s*"?(\w+)')
_PARTICLE = re.compile(rb'\bparticle\s*=\s*"?(\w+)')
_NODE = re.compile(rb'\bnode\s*=\s*"?(\w+)')
_SOUND_NAME = re.compile(rb'\bsoundeffect\s*=\s*\{\s*name\s*=\s*"?(\w+)')
_PARTICLE_NAME = re.compile(rb'\bpdxparticle\s*=\s*\{\s*name\s*=\s*"?(\w+)')
_MESH_OBJECT = re.compile(rb"(?<!\[)\[([A-Za-z_]\w*)\x00")
_MESH_LOCATOR = re.compile(rb"(?<!\[)\[\[([A-Za-z_]\w*)\x00")
# SBX's new tiers sound like the game's tier they grow from.
NEW_TIERS = {b"stronghold": b"citadel", b"headquarters": b"citadel"}


@dataclass
class _Models:
    """What the game resolves for a starbase model, by name."""

    game: dict[bytes, tuple[bytes, Entry]]  # the game's own entities
    game_vars: dict[bytes, dict[str, Entry]]  # each game file's variables, by its data
    sounds: set[bytes]
    particles: set[bytes]
    meshes: dict[bytes, tuple[str, set[bytes]]]  # mesh -> its file, its animation ids
    slots: dict[str, set[bytes]]  # Starbase Extended's starbase sizes -> locators asked for
    others: set[bytes]  # entities a mod other than Starbase Extended defines
    dropped: dict[str, int] = field(default_factory=dict)  # what was left out, by kind
    older: dict[str, int] = field(default_factory=dict)  # the game's older lines, left out
    attached: int = 0  # attach points added


def fix_starbase_models(layers: Layers) -> Made:
    """Starbase Extended's model files, rebuilt at their own paths. Each copy of
    a game model is the game's 4.5 one with Starbase Extended's own additions
    that resolve: attach points, lights and sounds. References that don't
    resolve are left out, and a sound its new tiers lack comes from the
    Citadel's. Every starbase model gets the attach points Starbase Extended's
    sizes ask for and its mesh lacks, at its centre: game models in a file of
    their own that sorts last."""
    paths = [p for p in layers.paths(STARBASE_EXTENDED, SBX_MODELS, ".asset")]
    paths = [p for p in paths if layers.winner(p) == STARBASE_EXTENDED]
    if not paths:
        raise FixError(f"No {SBX_MODELS} file comes from Starbase Extended now.")
    models = _models(layers)
    files: dict[str, bytes] = {}
    rebuilt = 0
    sbx_names: set[bytes] = set()
    for path in paths:
        text, entities, changed, names = _rebuild_models(layers, models, path)
        sbx_names |= names
        rebuilt += entities
        if changed:
            files[path] = text
    copies: list[bytes] = []
    header: dict[str, bytes] = {}
    for name, (data, entry) in sorted(models.game.items()):
        if name in sbx_names or name in models.others:
            continue
        edits = _attach_points(layers, models, data, entry)
        if edits:
            copies.append(_mended(data, entry, edits))
            header.update(_used_vars(models, data, copies[-1]))
    if copies:
        rivals = [p.rpartition("/")[2] for _, p in layers.ordered(SBX_MODELS, ".asset")]
        file_name = winning_name(rivals, f"{TAIL}_attach_points.asset", first=False)
        if file_name is None:
            raise FixError(f"No file name sorts after the other {SBX_MODELS} files.")
        top = b"".join(f"{k} = ".encode() + v + b"\n" for k, v in sorted(header.items()))
        text = (top + b"\n" if top else b"") + b"\n\n".join(copies) + b"\n"
        files[f"{SBX_MODELS}/{file_name}"] = text.replace(b"\r\n", b"\n")
    if not files:
        raise FixError("Starbase Extended's models match the game's and resolve every name now.")
    left = ", ".join(f"{n} {kind}" for kind, n in sorted(models.dropped.items()))
    older = ", ".join(f"{n} {kind}" for kind, n in sorted(models.older.items()))
    notes = [
        f"{rebuilt} of Starbase Extended's models rebuilt, from the game's where it copies one",
        f"Left out, as nothing defines them: {left or 'nothing'}",
        f"Left out, as the game's model has its own: {older or 'nothing'}",
        f"{models.attached} attach points added. "
        f"{len(copies)} game models are copied to get theirs",
    ]
    return files, notes


def _models(layers: Layers) -> _Models:
    game: dict[bytes, tuple[bytes, Entry]] = {}
    game_vars: dict[bytes, dict[str, Entry]] = {}
    for path in layers.paths(GAME, "gfx/models", ".asset"):
        data = layers.read(GAME, path)
        for entry in scan(data):
            name = value_of(data, entry, b"name") if entry.key == b"entity" else None
            if name is not None:
                game.setdefault(name, (data, entry))
    sounds: set[bytes] = set()
    for layer, path in layers.files("sound", ".asset").values():
        sounds.update(_SOUND_NAME.findall(layers.read(layer, path)))
    particles: set[bytes] = set()
    meshes: dict[bytes, tuple[str, set[bytes]]] = {}
    for layer, path in layers.files("gfx", ".gfx").values():
        data = layers.read(layer, path)
        particles.update(_PARTICLE_NAME.findall(data))
        if b"pdxmesh" not in data:
            continue
        for types in scan(data):
            for mesh in children(data, types):
                name, file = value_of(data, mesh, b"name"), value_of(data, mesh, b"file")
                if mesh.key != b"pdxmesh" or name is None or file is None:
                    continue
                ids = {
                    value_of(data, a, b"id") or b""
                    for a in children(data, mesh)
                    if a.key == b"animation"
                }
                meshes[name] = (file.decode(), ids)
    sizes: dict[str, tuple[str, bytes, Entry]] = {}
    for layer, path in layers.ordered("common/ship_sizes"):
        data = layers.read(layer, path)
        for entry in scan(data):
            if entry.block:
                sizes[entry.key.decode()] = (layer, data, entry)
    slots: dict[str, set[bytes]] = {}
    for size, (layer, data, entry) in sizes.items():
        found = next((c for c in children(data, entry) if c.key == b"section_slots"), None)
        if layer == STARBASE_EXTENDED and found is not None:
            slots[size] = {v for s in children(data, found) if (v := value_of(data, s, b"locator"))}
    others: set[bytes] = set()
    for mod in [m.key for m in layers.layers[1:] if m.key != STARBASE_EXTENDED]:
        for path in layers.paths(mod, "gfx/models", ".asset"):
            data = layers.read(mod, path)
            others.update(
                n for e in scan(data) if e.key == b"entity" and (n := value_of(data, e, b"name"))
            )
    return _Models(game, game_vars, sounds, particles, meshes, slots, others)


def _rebuild_models(
    layers: Layers, models: _Models, path: str
) -> tuple[bytes, int, bool, set[bytes]]:
    """One of Starbase Extended's model files, rebuilt: its text, how many of
    its entities changed, whether the file did, and the entities it defines."""
    data = layers.read(STARBASE_EXTENDED, path)
    folder = path.rpartition("/")[0]
    header: dict[str, bytes] = {}
    bodies: list[bytes] = []
    names: set[bytes] = set()
    changed = 0
    dropped = False
    for entry in scan(data):
        if entry.key.startswith(b"@") and not entry.block:
            header[entry.key.decode()] = data[entry.value : entry.end]
        elif entry.key == b"animation" and entry.block:
            file = (value_of(data, entry, b"file") or b"").decode()
            if not any(layers.has(layer.key, f"{folder}/{file}") for layer in layers.layers):
                _count(models, "animation files")
                dropped = True
                continue
            bodies.append(data[entry.start : entry.end])
        elif entry.key == b"entity" and entry.block:
            name = value_of(data, entry, b"name") or b""
            names.add(name)
            body, game_data = _rebuilt_entity(layers, models, data, entry, name)
            if b"".join(_COMMENT.sub(b"", body).split()) != _clause(data, entry):
                changed += 1
            if game_data is not None:
                for key, value in _used_vars(models, game_data, body).items():
                    if header.setdefault(key, value).split() != value.split():
                        raise FixError(f"{path} defines {key} unlike the game's file.")
            bodies.append(body)
        else:
            bodies.append(data[entry.start : entry.end])
    top = b"".join(f"{k} = ".encode() + v.strip() + b"\n" for k, v in header.items())
    text = (top + b"\n" if top else b"") + b"\n\n".join(bodies) + b"\n"
    return text.replace(b"\r\n", b"\n"), changed, bool(changed) or dropped, names


def _rebuilt_entity(
    layers: Layers, models: _Models, data: bytes, entry: Entry, name: bytes
) -> tuple[bytes, bytes | None]:
    """The entity's new text, and the game file it's built on, if any. A new
    tier's model on the same mesh as the game's tier it grows from is built on
    that one, keeping its own name."""
    found = models.game.get(name)
    tier = next((name.replace(n, old) for n, old in NEW_TIERS.items() if n in name), b"")
    if found is None and tier in models.game and _mesh(*models.game[tier]) == _mesh(data, entry):
        found = models.game[tier]
    if found is None:
        sounds_from = models.game.get(tier)
        edits = _merge_block(models, _mesh(data, entry), data, entry, None, sounds_from)
        edits += _attach_points(layers, models, data, entry, edits)
        return _mended(data, entry, edits), None
    game_data, game_entry = found
    mesh = _mesh(game_data, game_entry) or _mesh(data, entry)
    edits = _merge_block(models, mesh, game_data, game_entry, (data, entry), None)
    edits += _attach_points(layers, models, game_data, game_entry, edits, (data, entry), name)
    return _mended(game_data, game_entry, edits), game_data


def _mesh(data: bytes, entity: Entry) -> bytes:
    return value_of(data, entity, b"pdxmesh") or b""


def _merge_block(
    models: _Models,
    mesh: bytes,
    data: bytes,
    block: Entry,
    extra: tuple[bytes, Entry] | None,
    sounds_from: tuple[bytes, Entry] | None,
) -> list[tuple[int, int, bytes]]:
    """Edits to `block`, the game's entity or one of its states (or Starbase
    Extended's own, when `extra` is None). `extra`'s children that resolve and
    `block` lacks are added, and its own values replace `block`'s. But its
    effects on a node `block`'s effects use, and its sounds where `block` has
    some, are the game's older ones: the game's stay. Children of `block` that
    don't resolve are left out. A state that loses its sounds gets
    `sounds_from`'s, from the same state."""
    edits: list[tuple[int, int, bytes]] = []
    own = children(data, block)
    for child in own:
        if kind := _broken(models, mesh, data, child):
            _count(models, kind)
            edits.append(_drop(data, child))
        elif child.key == b"state" and child.block and extra is None:
            twin = _twin(sounds_from, child, data) if sounds_from else None
            edits += _merge_block(models, mesh, data, child, None, None)
            if twin is not None and _lost_sounds(models, mesh, data, child):
                twin_data, twin_state = twin
                edits += _added(
                    data,
                    child,
                    [twin_data[e.start : e.end] for e in _start_events(twin_data, twin_state)],
                )
    if extra is None:
        return edits
    extra_data, extra_block = extra
    added: list[bytes] = []
    nodes = {n for c in own if c.key == b"event" for n in _NODE.findall(data[c.start : c.end])}
    sounds = any(c.key == b"start_event" for c in own)
    for child in children(extra_data, extra_block):
        if kind := _broken(models, mesh, extra_data, child):
            _count(models, kind)
            continue
        match = _match(data, own, extra_data, child)
        text = extra_data[child.start : child.end]
        if match is not None and _clause(data, match) == _clause(extra_data, child):
            continue
        if child.key == b"event" and nodes.intersection(_NODE.findall(text)):
            models.older["effects"] = models.older.get("effects", 0) + 1
        elif child.key == b"start_event" and sounds:
            models.older["sounds"] = models.older.get("sounds", 0) + 1
        elif match is None or child.key in (b"event", b"start_event"):
            added.append(_mended_child(models, mesh, extra_data, child))
        elif child.key == b"state" and child.block:
            edits += _merge_block(models, mesh, data, match, (extra_data, child), None)
        else:
            edits.append((match.start, match.end, text))
    return edits + _added(data, block, added)


def _mended_child(models: _Models, mesh: bytes, data: bytes, child: Entry) -> bytes:
    """`child`'s text, a block without the children inside it that don't resolve."""
    if not child.block:
        return data[child.start : child.end]
    return _mended(data, child, _merge_block(models, mesh, data, child, None, None))


def _twin(
    sounds_from: tuple[bytes, Entry], state: Entry, data: bytes
) -> tuple[bytes, Entry] | None:
    twin_data, twin_entity = sounds_from
    name = value_of(data, state, b"name")
    for child in children(twin_data, twin_entity):
        if child.key == b"state" and value_of(twin_data, child, b"name") == name:
            return twin_data, child
    return None


def _start_events(data: bytes, state: Entry) -> list[Entry]:
    return [c for c in children(data, state) if c.key == b"start_event" and c.block]


def _lost_sounds(models: _Models, mesh: bytes, data: bytes, state: Entry) -> bool:
    """`state` has sounds, and none of them resolve."""
    found = [e for e in _start_events(data, state) if _SOUND.search(data[e.start : e.end])]
    return bool(found) and all(_broken(models, mesh, data, e) == "sounds" for e in found)


def _match(data: bytes, own: list[Entry], extra_data: bytes, child: Entry) -> Entry | None:
    """`child`'s counterpart among `own`: by key and name for a named block,
    by key for a value, by text for any other block."""
    name = value_of(extra_data, child, b"name") if child.block else None
    for mine in own:
        if mine.key != child.key or mine.block != child.block:
            continue
        if not child.block or (name is not None and value_of(data, mine, b"name") == name):
            return mine
        if name is None and _clause(data, mine) == _clause(extra_data, child):
            return mine
    return None


def _broken(models: _Models, mesh: bytes, data: bytes, child: Entry) -> str:
    """What `child` asks for that nothing defines: "sounds", "particles" or
    "mesh animations", or "" if it all resolves."""
    text = data[child.start : child.end]
    if child.block and child.key in (b"event", b"start_event"):
        if any(s not in models.sounds for s in _SOUND.findall(text)):
            return "sounds"
        if any(p not in models.particles for p in _PARTICLE.findall(text)):
            return "particles"
        return ""
    ids = models.meshes.get(mesh, ("", set()))[1]
    if (
        child.key == b"animation"
        and not child.block
        and text.split(b"=", 1)[1].strip(b' \t"') not in ids
    ):
        return "mesh animations"
    return ""


def _count(models: _Models, kind: str) -> None:
    models.dropped[kind] = models.dropped.get(kind, 0) + 1


def _drop(data: bytes, child: Entry) -> tuple[int, int, bytes]:
    """An edit that takes `child` out, with its line if it has one to itself."""
    start = data.rfind(b"\n", 0, child.start) + 1
    end = data.find(b"\n", child.end)
    if data[start : child.start].strip() or (end != -1 and data[child.end : end].strip(b" \t\r")):
        return child.start, child.end, b""
    return start, len(data) if end == -1 else end + 1, b""


def _added(data: bytes, block: Entry, texts: list[bytes]) -> list[tuple[int, int, bytes]]:
    """An edit that adds `texts`, a line each, at the end of `block`."""
    if not texts:
        return []
    close = block.end - 1
    line = data.rfind(b"\n", 0, close) + 1
    if data[line:close].strip():  # the closing brace shares its line
        return [(close, close, b" " + b" ".join(texts) + b" ")]
    # A child on a line of its own shows the indent. Otherwise, one more than the block's line.
    own_line = (_indent(data, c) for c in children(data, block) if not _indent(data, c).strip())
    block_line = _indent(data, block)
    indent = next(own_line, block_line[: len(block_line) - len(block_line.lstrip())] + b"\t")
    return [(line, line, b"".join(indent + t + b"\n" for t in texts))]


def _attach_points(
    layers: Layers,
    models: _Models,
    data: bytes,
    entity: Entry,
    edits: Sequence[tuple[int, int, bytes]] = (),
    extra: tuple[bytes, Entry] | None = None,
    named: bytes = b"",
) -> list[tuple[int, int, bytes]]:
    """An edit that adds, at the model's centre, each locator Starbase
    Extended's size for this model asks for that its mesh and entity lack.
    `named` is the model's name, if not `entity`'s own."""
    name = (named or value_of(data, entity, b"name") or b"").decode()
    size = next((s for s in models.slots if name.endswith(f"_{s}_entity")), None)
    mesh = models.meshes.get(_mesh(data, entity))
    if size is None or mesh is None:
        return []
    have = {b"root", *_mesh_locators(layers, mesh[0])}
    texts = [data[e.start : e.end] for e in children(data, entity)] + [t for _, _, t in edits]
    if extra is not None:
        texts.append(extra[0][extra[1].start : extra[1].end])
    for text in texts:
        have.update(re.findall(rb'locator\s*=\s*\{\s*name\s*=\s*"?(\w+)', text))
    missing = sorted(models.slots[size] - have, key=lambda n: (len(n), n))
    models.attached += len(missing)
    lines = [b'locator = { name = "' + n + b'" position = { 0 0 0 } }' for n in missing]
    return _added(data, entity, lines)


def _mesh_locators(layers: Layers, path: str) -> set[bytes]:
    """The locators in a binary .mesh file: the `[[name` objects in its `[locator` object."""
    try:
        data = layers.read(layers.winner(path), path)
    except LayerError:
        return set()
    starts = [(m.start(), m[1]) for m in _MESH_OBJECT.finditer(data)]
    for i, (start, name) in enumerate(starts):
        if name == b"locator":
            end = starts[i + 1][0] if i + 1 < len(starts) else len(data)
            return set(_MESH_LOCATOR.findall(data, start, end))
    return set()


def _used_vars(models: _Models, data: bytes, body: bytes) -> dict[str, bytes]:
    """The variables of the game file `data` that `body` uses, with their values."""
    if data not in models.game_vars:  # only a few files are copied from
        models.game_vars[data] = _variables(data)
    file_vars = models.game_vars[data]
    used = {"@" + m.decode() for m in _VARIABLE.findall(_COMMENT.sub(b"", body))}
    return {n: data[e.value : e.end].strip() for n, e in file_vars.items() if n in used}


# 32. Starbase Extended's modules and buildings: duplicate blocks, broken checks, its hangar bay


SINGLE_BLOCKS = (b"potential", b"ai_weight")  # the game keeps one of each
HANGAR_BAY = "orbital_ring_hangar_bay"
# 4.5's lines Starbase Extended's copy of the hangar bay lacks: its hangars, by the
# kind of ships an empire uses, and its tooltips.
HANGAR_LINES = (
    b"triggered_component_set",
    b"show_component_tooltips",
    b"custom_tooltip_with_modifiers",
    b"show_tech_unlock_if",
)
_SYSTEM_SCOPE = re.compile(rb"\bsolar_system\s*=\s*\{")
_SYSTEM_EXISTS = re.compile(rb"\bexists\s*=\s*solar_system\b")


def fix_sbx_checks(layers: Layers) -> Made:
    """Starbase Extended's module and building files, whole at their own paths,
    with each object's checks mended: a second `potential` or `ai_weight`
    merged into the first, a `category` line taken out of a `potential`, and
    `exists = solar_system` before a `potential` scopes to the system, which
    an arkship's starbase lacks. Its hangar bay gets 4.5's hangars, bio-ship
    upkeep and tooltips, and a copy of the game's object gets the game's 4.6
    Ideological Push blocks it lacks. Whole files, so the game never reads the
    duplicate blocks (item 35 of the Starbase Extended back report). A module
    fix 29 copies is left to it."""
    files: dict[str, bytes] = {}
    notes: list[str] = []
    for folder in (STARBASE_MODULES, STARBASE_BUILDINGS):
        game = {
            e.key: (data, e)
            for game_path in layers.paths(GAME, folder)
            for data in [layers.read(GAME, game_path)]
            for e in scan(data)
            if e.block
        }
        for path in layers.paths(STARBASE_EXTENDED, folder):
            if layers.winner(path) != STARBASE_EXTENDED:
                continue
            data = layers.read(STARBASE_EXTENDED, path)
            edits: list[tuple[int, int, bytes]] = []
            for entry in scan(data):
                if not entry.block:
                    continue
                if any(old.encode() in data[entry.start : entry.end] for old in SBX_BUILDINGS):
                    notes.append(f"{entry.key.decode()} is copied by fix 29. Skipped.")
                    continue
                mends, done = _check_edits(data, entry)
                if entry.key.decode() == HANGAR_BAY:
                    more, hangar = _hangar_edits(layers, data, entry)
                    mends += more
                    done += hangar
                if entry.key in game:
                    more, names = _lacked_blocks(data, entry, *game[entry.key], STATION_MODIFIERS)
                    mends += more
                    done += [f"gets the game's {', '.join(names)}"] if names else []
                if mends:
                    edits += mends
                    notes.append(f"{entry.key.decode()}: {', '.join(done)}")
            if edits:
                files[path] = _edit(data, edits).replace(b"\r\n", b"\n")
    if not files:
        raise FixError("Starbase Extended's modules and buildings have no checks to mend now.")
    return files, notes


def _used_definitions(layers: Layers, folder: str) -> dict[bytes, tuple[str, bytes, Entry]]:
    """Each object in a folder where the last definition by file name wins, as the game uses it."""
    used: dict[bytes, tuple[str, bytes, Entry]] = {}
    for layer, path in layers.ordered(folder):
        data = layers.read(layer, path)
        for entry in scan(data):
            if entry.block:
                used[entry.key] = (layer, data, entry)
    return used


def _check_edits(data: bytes, entry: Entry) -> tuple[list[tuple[int, int, bytes]], list[str]]:
    """The edits that mend one object's checks, and what each did."""
    edits: list[tuple[int, int, bytes]] = []
    done: list[str] = []
    for key in SINGLE_BLOCKS:
        blocks = [c for c in children(data, entry) if c.key == key and c.block]
        if not blocks:
            continue
        first, rest = blocks[0], blocks[1:]
        weights = {value_of(data, b, b"weight") for b in blocks} - {None}
        if len(weights) > 1:
            done.append(f"keeps its {len(blocks)} {key.decode()} blocks, whose weights differ")
            continue
        moved: list[bytes] = []
        stray = [c for c in children(data, first) if c.key == b"category"]
        for block in rest:
            for child in children(data, block):
                if child.key == b"category" and key == b"potential":
                    stray.append(child)
                elif child.key != b"weight":
                    moved.append(data[child.start : child.end])
            edits.append(_drop(data, block))
        if rest:
            done.append(f"merges its {len(blocks)} {key.decode()} blocks")
        if key != b"potential":
            edits += _added(data, first, moved)
            continue
        edits += [_drop(data, c) for c in stray if c.start > first.start and c.end < first.end]
        if stray:
            done.append("drops `category` from its potential, which isn't a trigger")
        checks = b"".join(data[b.start : b.end] for b in blocks)
        if _SYSTEM_SCOPE.search(checks) and not _SYSTEM_EXISTS.search(checks):
            at = first.inside[0]
            edits.append((at, at, b" exists = solar_system"))
            done.append("checks the starbase has a system first")
        edits += _added(data, first, moved)
    return edits, done


def _hangar_edits(
    layers: Layers, data: bytes, entry: Entry
) -> tuple[list[tuple[int, int, bytes]], list[str]]:
    """The game's 4.5 lines Starbase Extended's hangar bay lacks, and its bio-ship
    upkeep: the game's upkeeps in place of Starbase Extended's, when its one
    upkeep is the game's for other empires."""
    game_data, game_entry = _game_entry(layers, STARBASE_MODULES, HANGAR_BAY)
    theirs = children(game_data, game_entry)
    mine = {c.key for c in children(data, entry)}
    lacked = [c for c in theirs if c.key in HANGAR_LINES and c.key not in mine]
    edits = _added(data, entry, [game_data[c.start : c.end] for c in lacked])
    names = sorted({c.key.decode() for c in lacked})
    done = [f"gets the game's {', '.join(names)}"] if names else []
    resources = next((c for c in children(data, entry) if c.key == b"resources"), None)
    game_resources = next((c for c in theirs if c.key == b"resources"), None)
    if resources is None or game_resources is None:
        return edits, done
    upkeeps = [c for c in children(data, resources) if c.key == b"upkeep"]
    game_upkeeps = [c for c in children(game_data, game_resources) if c.key == b"upkeep"]
    untriggered = [u for u in upkeeps if not any(c.key == b"trigger" for c in children(data, u))]
    plain = [
        b"".join(_clause(game_data, c) for c in children(game_data, u) if c.key != b"trigger")
        for u in game_upkeeps
    ]
    if len(upkeeps) == 1 and len(untriggered) == 1 and len(game_upkeeps) > 1:
        body = b"".join(_clause(data, c) for c in children(data, upkeeps[0]))
        if body in plain:
            text = b"\n\t\t".join(game_data[u.start : u.end] for u in game_upkeeps)
            edits.append((upkeeps[0].start, upkeeps[0].end, text))
            done.append("costs the game's upkeep, food for bio-ship empires")
    return edits, done


# 33. Starbase Extended's orbital ring shield and armour modules have no sections


SECTION_TEMPLATES = "common/section_templates"
# Each section its modules name and nothing defines, to the one to copy: its ring
# anchorage section, as its starbase shield and armour modules use its anchorage.
RING_SECTIONS = {
    b"SHIELD_ORBITAL_RING_SECTION": b"ANCHORAGE_ORBITAL_RING_SECTION",
    b"ARMOR_ORBITAL_RING_SECTION": b"ANCHORAGE_ORBITAL_RING_SECTION",
}


def fix_ring_sections(layers: Layers) -> Made:
    """Each section in RING_SECTIONS a module uses and nothing defines, as a copy
    of Starbase Extended's ring anchorage section under its own key."""
    templates: dict[bytes, tuple[bytes, Entry]] = {}
    for layer, path in layers.ordered(SECTION_TEMPLATES):
        data = layers.read(layer, path)
        for entry in scan(data):
            key = value_of(data, entry, b"key") if entry.block else None
            if key is not None:
                templates.setdefault(key, (data, entry))  # the first definition wins
    used = {
        value_of(data, entry, b"section") or b""
        for _, data, entry in _used_definitions(layers, STARBASE_MODULES).values()
    }
    bodies: list[bytes] = []
    notes: list[str] = []
    for missing, model in RING_SECTIONS.items():
        if missing in templates or missing not in used or model not in templates:
            continue
        data, entry = templates[model]
        found = next(c for c in children(data, entry) if c.key == b"key")
        body = _mended(data, entry, [(found.value, found.end, b'"' + missing + b'"')])
        bodies.append(body.replace(b"\r\n", b"\n"))
        notes.append(f"{missing.decode()}, as a copy of {model.decode()}")
    if not bodies:
        raise FixError("Every orbital ring section a module uses is defined now.")
    return {
        _first_file(layers, SECTION_TEMPLATES, "ring_sections"): b"\n\n".join(bodies) + b"\n"
    }, notes


# 34. Starbase Extended's starbase sizes predate 4.5


SHIP_SIZES = "common/ship_sizes"
# Values 4.5 changed or added on every starbase size: how big each counts for, its map
# icon, and the flags the game reads. Starbase Extended's own balance (hit points,
# armour, costs, slots) stays. Its swarm and marauder sizes, which it doesn't
# rebalance, differ from the game's in these alone.
SIZE_FIELDS = (
    b"size_multiplier",
    b"combat_size_multiplier",
    b"fleet_slot_size",
    b"map_counter_icon",
    b"is_orbital_ring",
    b"flip_control_on_disable",
)
# Lines in a size's `modifier` that a later version added. Starbase Extended's copy
# gets those it lacks. 4.6: "Starbases and orbital rings now provide Ideological Push."
SIZE_MODIFIERS = (b"ideological_push_mult",)
# The game's conditions for building a size, such as 4.5's "not at a waystation or an
# arkship" on the Ion Cannon. Those Starbase Extended's copy lacks are added.
CONSTRUCTION = b"potential_construction"
# Starbase Extended's sizes above the Citadel take the Citadel's values.
NEW_SIZES = {
    b"starbase_stronghold": "starbase_citadel",
    b"starbase_headquarters": "starbase_citadel",
}


def fix_starbase_sizes(layers: Layers) -> Made:
    """Copies of Starbase Extended's starbase sizes with the game's 4.5 values for
    SIZE_FIELDS, in a file that sorts last. Its new sizes take the Citadel's."""
    bodies: list[bytes] = []
    header: dict[str, str] = {}
    changed: list[str] = []
    for key, (layer, data, entry) in _used_definitions(layers, SHIP_SIZES).items():
        if layer != STARBASE_EXTENDED:
            continue
        try:
            game_data, game_entry = _game_entry(
                layers, SHIP_SIZES, NEW_SIZES.get(key, key.decode())
            )
        except FixError:
            continue
        game_vars = _variables(game_data)
        edits: list[tuple[int, int, bytes]] = []
        added: list[bytes] = []
        for field_name in SIZE_FIELDS:
            want = next((c for c in children(game_data, game_entry) if c.key == field_name), None)
            if want is None or want.block:
                continue
            value = game_data[want.value : want.end].strip()
            if value.startswith(b"@") and value.decode() in game_vars:
                value = game_data[
                    game_vars[value.decode()].value : game_vars[value.decode()].end
                ].strip()
            have = next((c for c in children(data, entry) if c.key == field_name), None)
            if have is None:
                added.append(field_name + b" = " + value)
            elif data[have.value : have.end].strip() != value:
                edits.append((have.value, have.end, value))
        edits += _modifier_edits(data, entry, game_data, game_entry, added)
        if key not in NEW_SIZES:
            edits += _construction_edits(data, entry, game_data, game_entry)
        if not edits and not added:
            continue
        body = _mended(data, entry, edits + _added(data, entry, added))
        for name, number in _size_variables(layers, data, entry, body):
            if header.setdefault(name, number) != number:
                raise FixError(f"{name} has two values in Starbase Extended's sizes.")
        bodies.append(body)
        changed.append(key.decode())
    if not bodies:
        raise FixError("Starbase Extended's starbase sizes have the game's values now.")
    top = "".join(f"{n} = {v}\n" for n, v in sorted(header.items()))
    text = ((top + "\n" if top else "").encode() + b"\n\n".join(bodies)).replace(b"\r\n", b"\n")
    note = (
        f"{len(changed)} sizes get the game's 4.5 values, 4.6's Ideological Push and the "
        "game's construction conditions, the new tiers the Citadel's values"
    )
    return {_last_file(layers, SHIP_SIZES, "starbase_sizes"): text + b"\n"}, [note]


def _modifier_edits(
    data: bytes, entry: Entry, game_data: bytes, game_entry: Entry, added: list[bytes]
) -> list[tuple[int, int, bytes]]:
    """An edit adding the game's SIZE_MODIFIERS lines Starbase Extended's size lacks
    to its `modifier`. With no `modifier`, one is added to `added`."""
    theirs = next((c for c in children(game_data, game_entry) if c.key == b"modifier"), None)
    if theirs is None or not theirs.block:
        return []
    mine = next((c for c in children(data, entry) if c.key == b"modifier" and c.block), None)
    have = set() if mine is None else {c.key for c in children(data, mine)}
    lacked = [
        b" ".join(game_data[c.start : c.end].split())
        for c in children(game_data, theirs)
        if c.key in SIZE_MODIFIERS and c.key not in have and not c.block
    ]
    if mine is None:
        if lacked:
            added.append(b"modifier = { " + b" ".join(lacked) + b" }")
        return []
    return _added(data, mine, lacked)


def _construction_edits(
    data: bytes, entry: Entry, game_data: bytes, game_entry: Entry
) -> list[tuple[int, int, bytes]]:
    """An edit adding the game's construction conditions Starbase Extended's size lacks."""
    mine = next((c for c in children(data, entry) if c.key == CONSTRUCTION and c.block), None)
    theirs = next((c for c in children(game_data, game_entry) if c.key == CONSTRUCTION), None)
    if mine is None or theirs is None or not theirs.block:
        return []
    have = {_clause(data, c) for c in children(data, mine)}
    lacked = [c for c in children(game_data, theirs) if _clause(game_data, c) not in have]
    return _added(data, mine, [game_data[c.start : c.end] for c in lacked])


def _size_variables(
    layers: Layers, data: bytes, entry: Entry, body: bytes
) -> list[tuple[str, str]]:
    """The variables `body`, a copy of a ship size, uses, with their values: from
    its own file, or the one value the other ship size files give it."""
    file_vars = _variables(data)
    shared = layers.defined("common/scripted_variables")
    found: list[tuple[str, str]] = []
    for name in sorted({"@" + m.decode() for m in _VARIABLE.findall(_COMMENT.sub(b"", body))}):
        if name in file_vars:
            found.append((name, _text(data, file_vars[name])))
        elif name not in shared:
            found.append((name, _ship_size_value(layers, name)))
    return found


def _ship_size_value(layers: Layers, name: str) -> str:
    """The one value the ship size files give a variable. The game sets these per file."""
    values = {
        _text(data, entry)
        for layer, path in layers.ordered(SHIP_SIZES)
        for data in [layers.read(layer, path)]
        for entry in [_variables(data).get(name)]
        if entry is not None
    }
    if len(values) != 1:
        raise FixError(f"{name} has {len(values)} values in other ship sizes, not 1.")
    return values.pop()


# 36. More Events Mod's specimen texts name a planet the Grand Archive can't reach


# A specimen keeps one target for its text, EVENT_TARGET_0. With the event's own
# `specimen = …` line, that's the event's scope: the science ship, not the planet
# at From.From. So each line swaps the planet's name for a few words about it.
SPECIMEN_PLACES = {
    "mem_laser_rifle_desc_details": (
        "found on [From.From.GetName], a lifeless planetoid",
        "found on a lifeless planetoid",
    ),
    "mem_mecha_desc_short": (
        "found on [From.From.GetName]",
        "found on a world of long-dead civilizations",
    ),
    "mem_psionic_debris_desc_short": ("found on [From.From.GetName]", "found among alien ruins"),
    "mem_datacore_desc_short": (
        "within a satellite orbiting [From.From.From.GetName]",
        "within an ancient satellite",
    ),
    "mem_lichen_sample_desc_short": ("found on [From.From.GetName]", "found on a living asteroid"),
    "mem_holo_projector_desc_short": (
        "in orbit of [From.From.GetName]",
        "in orbit of a disguised planet",
    ),
}


def fix_specimen_places(layers: Layers) -> Made:
    """A replace/ file, as fix 10's. Each line is the winning text with only the
    name swapped, so a reworded line is skipped, not overwritten."""
    texts, replaced = _english_texts(layers)
    lines: dict[str, str] = {}
    notes: list[str] = []
    for key, (old, new) in SPECIMEN_PLACES.items():
        if key in replaced:
            raise FixError(f"{key} is in a replace/ file now. Check it again.")
        found = texts.get(key)
        if not found or old not in found[0][1]:
            notes.append(f"{key}: doesn't say {old!r} now. Skipped.")
            continue
        lines[key] = found[0][1].replace(old, new)
        notes.append(f"{key}: {new!r}")
    if not lines:
        raise FixError("No specimen text names its planet through From now.")
    body = "".join(f' {k}:0 "{v}"\n' for k, v in lines.items())
    path = f"localisation/english/replace/{TAIL}_specimens_l_english.yml"
    return {path: BOM + b"l_english:\n" + body.encode()}, notes


# 37. Stellar AI's Archaeostudies Faculty drops More Arcologies' Archeotech Preserve


BUILDINGS = "common/buildings"
FACULTY = "building_archaeostudies_faculty"


def fix_faculty(layers: Layers) -> Made:
    """A copy of Stellar AI's faculty, in a file that sorts last, with each
    block More Arcologies changed from the game's. Only while Stellar AI's
    copy of that block is still the game's, so neither mod's change is lost."""
    found = _last_definition(layers, BUILDINGS, FACULTY)
    if found is None or found[0] != STELLAR_AI:
        raise FixError(f"{FACULTY} doesn't come from Stellar AI now.")
    _, data, entry = found
    theirs = _layer_definition(layers, MORE_ARCOLOGIES, BUILDINGS, FACULTY)
    if theirs is None:
        raise FixError(f"More Arcologies has no {FACULTY} now.")
    game = _game_entry(layers, BUILDINGS, FACULTY)
    mods = "Stellar AI and More Arcologies"
    edits, taken = _block_edits((data, entry), theirs, game, FACULTY, mods)
    if not edits:
        raise FixError(f"More Arcologies' {FACULTY} is the game's now.")
    body = _mended(data, entry, edits)
    path = _last_file(layers, BUILDINGS, "faculty")
    note = f"{FACULTY}, from Stellar AI: gets More Arcologies' {', '.join(taken)}"
    return {path: _copy(layers, data, entry, body)}, [note]


def _block_edits(
    base: tuple[bytes, Entry],
    other: tuple[bytes, Entry],
    game: tuple[bytes, Entry],
    key: str,
    mods: str,
) -> tuple[list[tuple[int, int, bytes]], list[str]]:
    """Edits that give `base`, one mod's copy of the game's `key`, each block
    `other` changed from the game's or added to it, and those blocks' names.
    Only while `base`'s copy of that block is still the game's, so neither mod's
    change is lost."""
    data, entry = base
    other_data, other_entry = other
    game_data, game_entry = game
    ours, original = children(data, entry), children(game_data, game_entry)
    keys = [c.key for c in original]
    order = f"{key}'s copies don't have the game's blocks in its order now."
    if [c.key for c in ours] != keys:
        raise FixError(order)
    edits: list[tuple[int, int, bytes]] = []
    taken: list[str] = []
    at = 0  # the game's next block
    for theirs in children(other_data, other_entry):
        block = other_data[theirs.start : theirs.end]
        if at < len(keys) and theirs.key == keys[at]:
            own, before = ours[at], original[at]
            at += 1
            if _clause(other_data, theirs) == _clause(game_data, before):
                continue
            if _clause(data, own) != _clause(game_data, before):
                raise FixError(f"{mods} both change {key}'s {theirs.key.decode()}.")
            edits.append((own.start, own.end, block))
        elif theirs.key in keys or not ours:
            raise FixError(order)
        elif at:  # a block the game lacks, after the one it follows
            after = ours[at - 1]
            edits.append((after.end, after.end, b"\n\n" + _indent(data, after) + block))
        else:
            first = ours[0]
            edits.append((first.start, first.start, block + b"\n\n" + _indent(data, first)))
        taken.append(theirs.key.decode())
    if at != len(keys):
        raise FixError(order)
    return edits, taken


def _layer_definition(
    layers: Layers, layer: str, folder: str, key: str
) -> tuple[bytes, Entry] | None:
    """`layer`'s last definition of `key` in `folder`, in the files the game reads."""
    found: tuple[bytes, Entry] | None = None
    for owner, path in layers.ordered(folder):
        if owner != layer:
            continue
        data = layers.read(owner, path)
        for entry in scan(data):
            if entry.key == key.encode() and entry.block:
                found = (data, entry)
    return found


# 38. More Events Mod's Ancestors' Grudge picks leaders the game won't give its relic traits


GRUDGE_PICKS = "common/inline_scripts/mem_ancestors_grudge/random_leader.txt"


def fix_grudge_picks(layers: Layers) -> Made:
    """A copy of the story's leader picks, at their own path: an inline script is
    replaced as a whole file. Each pick leaves out leaders the game won't give a
    normal trait, as fix 26's, so the relic's trait sticks."""
    _check_normal_trait_rule(layers)
    if not layers.has(MORE_EVENTS, GRUDGE_PICKS):
        raise FixError(f"More Events Mod has no {GRUDGE_PICKS} now.")
    _expect_winner(layers, GRUDGE_PICKS, MORE_EVENTS, "More Events Mod")
    data = layers.read(MORE_EVENTS, GRUDGE_PICKS)
    blocks = [b for e in scan(data) if e.block for b in (e, *_blocks(data, e))]
    edits = _normal_trait_edits(data, blocks)
    if not edits:
        raise FixError("The Ancestors' Grudge picks only leaders who can take normal traits now.")
    note = (
        f"{GRUDGE_PICKS.rpartition('/')[2]}: {len(edits)} leader picks leave out a gestalt's "
        f"councilors and an autocracy's ruler and heir, who can't take normal traits "
        f"({NORMAL_TRAIT})"
    )
    return {GRUDGE_PICKS: _edit(data, edits).replace(b"\r\n", b"\n")}, [note]


# 40. More Events Mod's Astral Tales offers an autocracy's ruler a trait the game won't give


ASTRAL_RULER = "mem_astral_tales.8"  # a 33% chance of Substance Abuser for the ruler


def fix_astral_ruler(layers: Layers) -> Made:
    """A copy of the event, in a file that sorts first. The check before the
    ruler's trait roll leaves out a ruler the game won't give a normal trait, so
    the option offers no risk that can't happen."""
    _check_normal_trait_rule(layers)
    data, entry = _event_entry(layers, ASTRAL_RULER)
    edits: list[tuple[int, int, bytes]] = []
    for block in _blocks(data, entry):
        inner = children(data, block)
        limit = next((c for c in inner if c.key == b"limit" and c.block), None)
        if limit is None or not any(_gives_ruler_trait(data, c) for c in inner):
            continue
        for ruler in children(data, limit):
            checks = children(data, ruler)
            if ruler.key != b"ruler" or not checks:
                continue
            if any(c.key == NORMAL_TRAIT_CHECK for c in checks):
                continue
            indent = data[data.rfind(b"\n", 0, checks[0].start) + 1 : checks[0].start]
            at = ruler.inside[0]
            edits.append((at, at, b"\n" + indent + NORMAL_TRAIT_CHECK + b" = yes"))
    if not edits:
        raise FixError(f"{ASTRAL_RULER} gives the ruler a trait only when they can take one now.")
    namespace = ASTRAL_RULER.rpartition(".")[0]
    body = _copy(layers, data, entry, _mended(data, entry, edits))
    note = (
        f"{ASTRAL_RULER}: the ruler's trait roll leaves out an autocracy's ruler, who "
        f"can't take normal traits ({NORMAL_TRAIT})"
    )
    text = f"namespace = {namespace}\n\n".encode() + body
    return {_first_file(layers, "events", "astral_tales"): text}, [note]


def _gives_ruler_trait(data: bytes, entry: Entry) -> bool:
    """`entry` has a `ruler = { … }` block, at any depth, that adds a trait."""
    blocks = [entry, *_blocks(data, entry)] if entry.block else []
    return any(
        c.key == b"add_trait"
        for ruler in blocks
        if ruler.key == b"ruler"
        for b in (ruler, *_blocks(data, ruler))
        for c in children(data, b)
    )


# 41. Planetary Diversity's and Stellar AI's Gaia Seeders each drop the other's change


GAIA_SEEDERS = (
    "building_gaiaseeders_pc_gaia",
    "building_gaiaseeders_2",
    "building_gaiaseeders_3",
    "building_gaiaseeders_4",
)


def fix_gaia_seeders(layers: Layers) -> Made:
    """Copies of Planetary Diversity's Gaia Seeders, in a file that sorts last,
    with each block Stellar AI changed from the game's or added: its AI-only
    guard against building into an exotic gas deficit. As fix 37's, only while
    Planetary Diversity's copy of that block is still the game's. Either mod
    may win a seeder: which one depends only on how their file names sort."""
    bodies: list[bytes] = []
    header: dict[str, str] = {}
    notes: list[str] = []
    for name in GAIA_SEEDERS:
        found = _last_definition(layers, BUILDINGS, name)
        if found is None or found[0] not in (PLANETARY_DIVERSITY, STELLAR_AI):
            either = "Planetary Diversity or Stellar AI"
            notes.append(f"{name} doesn't come from {either} now. Skipped.")
            continue
        ours = _layer_definition(layers, PLANETARY_DIVERSITY, BUILDINGS, name)
        theirs = _layer_definition(layers, STELLAR_AI, BUILDINGS, name)
        if ours is None or theirs is None:
            mod = "Planetary Diversity" if ours is None else "Stellar AI"
            notes.append(f"{mod} has no {name} now. Skipped.")
            continue
        data, entry = ours
        mods = "Planetary Diversity and Stellar AI"
        try:
            game = _game_entry(layers, BUILDINGS, name)
            edits, taken = _block_edits((data, entry), theirs, game, name, mods)
            if not edits:
                raise FixError(f"Stellar AI's {name} is the game's now.")
            body = _mended(data, entry, edits)
            variables = _copied_variables(layers, data, entry, body)
        except FixError as error:
            notes.append(f"{error} Skipped.")
            continue
        if any(header.get(n, value) != value for n, value in variables):
            notes.append(f"{name} uses a variable another seeder defines differently. Skipped.")
            continue
        header.update(variables)
        bodies.append(body)
        notes.append(f"{name}, from Planetary Diversity: gets Stellar AI's {', '.join(taken)}")
    if not bodies:
        raise FixError(" ".join(notes))
    top = "".join(f"{n} = {value}\n" for n, value in sorted(header.items()))
    text = ((top + "\n" if top else "").encode() + b"\n\n".join(bodies)).replace(b"\r\n", b"\n")
    return {_last_file(layers, BUILDINGS, "gaia_seeders"): text + b"\n"}, notes


# 42. Planetary Diversity's Volcanic Climate Mods misses its ash and magma worlds


CYBORG_TRAITS = "common/traits/10_species_traits_cyborg.txt"
VOLCANIC_MODS = "trait_cyborg_climate_adjustment_volcanic"
PD_VOLCANIC = "pd_is_volcanic"
# 4.5.3: "Cybernetic empires can now take Volcanic Climate Mods, a fourth Climate
# Mods trait that adapts a species to Volcanic Worlds." Planetary Diversity ships a
# whole copy of the game's file. Its copy of the trait is bound to pc_volcanic alone,
# and its copies of the other three may lack it as an opposite.
_PLANET_CLASS = re.compile(rb"is_planet_class\s*=\s*(\w+)")


def fix_volcanic_climate_mods(layers: Layers) -> Made:
    """Volcanic Climate Mods, and each of its opposites in use without it as an
    opposite, with it added, in a file that sorts first and one that sorts last.
    The trait is Planetary Diversity's copy, or the game's while it has none. It
    also covers Planetary Diversity's other volcanic worlds, as its copies of the
    other three cover its other worlds of their climates."""
    traits = layers.defined("common/traits")
    if not layers.has(PLANETARY_DIVERSITY, CYBORG_TRAITS):
        raise FixError(f"Planetary Diversity has no {CYBORG_TRAITS} now.")
    source = traits[VOLCANIC_MODS][0] if VOLCANIC_MODS in traits else GAME
    if source not in (GAME, PLANETARY_DIVERSITY):
        raise FixError(f"{VOLCANIC_MODS} is in use now, from {_trait_mod(source)}.")
    if source == GAME:
        trait_data, trait_entry = _game_entry(layers, "common/traits", VOLCANIC_MODS)
    else:
        trait_data = layers.read(*traits[VOLCANIC_MODS])
        trait_entry = next(
            e for e in scan(trait_data) if e.key == VOLCANIC_MODS.encode() and e.block
        )
    edits: list[tuple[int, int, bytes]] = []
    notes: list[str] = []
    extra = _pd_volcanic_classes(
        layers, _block_words(trait_data, trait_entry, b"bound_to_planet_classes")
    )
    if extra:
        classes = _child(trait_data, trait_entry, b"bound_to_planet_classes")
        modifier = _child(trait_data, trait_entry, b"modifier")
        lines = [f"{c}_habitability = @cyborg_hab_preference_volcanic" for c in extra]
        edits += [
            _append_lines(trait_data, classes, extra),
            _append_lines(trait_data, modifier, lines),
        ]
        notes.append(
            f"{VOLCANIC_MODS}, from {_trait_mod(source)}: also on {', '.join(extra)}, "
            f"Planetary Diversity's {PD_VOLCANIC}"
        )
    elif source == GAME:
        notes.append(f"{VOLCANIC_MODS}, from the game")
    bodies: list[bytes] = []
    header: dict[str, str] = {}
    if edits or source == GAME:  # Planetary Diversity's own copy is in use as it is
        bodies.append(_mended(trait_data, trait_entry, edits))
        header.update(_copied_variables(layers, trait_data, trait_entry, bodies[0]))
    for name in _block_words(trait_data, trait_entry, b"opposites"):
        if name not in traits:
            notes.append(f"{name} isn't in use. Skipped.")
            continue
        layer, path = traits[name]
        data = layers.read(layer, path)
        entry = next(e for e in scan(data) if e.key == name.encode() and e.block)
        if VOLCANIC_MODS in _block_words(data, entry, b"opposites"):
            continue
        opposites = _child(data, entry, b"opposites")
        body = _mended(data, entry, [_append_lines(data, opposites, [f'"{VOLCANIC_MODS}"'])])
        variables = _copied_variables(layers, data, entry, body)
        if any(header.get(n, value) != value for n, value in variables):
            raise FixError(f"{name} uses a variable another copied trait defines differently.")
        header.update(variables)
        bodies.append(body)
        notes.append(f"{name}, from {_trait_mod(layer)}: {VOLCANIC_MODS} added to its opposites")
    if not bodies:
        raise FixError(
            f"{VOLCANIC_MODS} is in use now, from {_trait_mod(source)}, "
            "on every volcanic world it has, and its opposites list it."
        )
    top = "".join(f"{n} = {value}\n" for n, value in sorted(header.items()))
    text = ((top + "\n" if top else "").encode() + b"\n\n".join(bodies)).replace(b"\r\n", b"\n")
    return _trait_files(layers, "volcanic_climate_mods", text + b"\n"), notes


def _trait_mod(layer: str) -> str:
    return "the game" if layer == GAME else TRAIT_MODS.get(layer, layer)


def _pd_volcanic_classes(layers: Layers, bound: list[str]) -> list[str]:
    """The planet classes Planetary Diversity's volcanic check counts, beyond
    `bound`, that a mod in use defines. Empty if the check is gone."""
    found = layers.defined("common/scripted_triggers").get(PD_VOLCANIC)
    if found is None or found[0] != PLANETARY_DIVERSITY:
        return []
    data = layers.read(*found)
    entry = next(e for e in scan(data) if e.key == PD_VOLCANIC.encode() and e.block)
    defined = layers.defined("common/planet_classes")
    named = _PLANET_CLASS.findall(_COMMENT.sub(b"", data[entry.start : entry.end]))
    return [
        c.decode()
        for c in dict.fromkeys(named)
        if c.decode() not in bound and c.decode() in defined
    ]


def _child(data: bytes, entry: Entry, key: bytes) -> Entry:
    found = next((c for c in children(data, entry) if c.key == key and c.block), None)
    if found is None:
        raise FixError(f"{entry.key.decode()} has no {key.decode()} block now.")
    return found


def _block_words(data: bytes, entry: Entry, key: bytes) -> list[str]:
    """The bare words in `entry`'s `key` block, quotes taken off."""
    found = next((c for c in children(data, entry) if c.key == key and c.block), None)
    if found is None:
        return []
    start, end = found.inside
    words = _COMMENT.sub(b"", data[start:end]).split()
    return [w.strip(b'"').decode() for w in words]


def _append_lines(data: bytes, block: Entry, lines: list[str]) -> tuple[int, int, bytes]:
    """An edit adding `lines` after a block's last line, at its first line's indent."""
    start, end = block.inside
    last = data[start:end].rstrip()
    first = data[start:end].lstrip(b"\r\n")
    indent = first[: len(first) - len(first.lstrip(b" \t"))]
    at = start + len(last)
    eol = b"\r\n" if b"\r\n" in data[start:end] else b"\n"
    return at, at, b"".join(eol + indent + line.encode() for line in lines)


# 43. Real Space's star classes predate 4.5.3's four-star classes


STAR_CLASSES = "common/star_classes"
QUATERNARY = ("sc_quaternary_1", "sc_crisis_quaternary_1")
# 4.5.3 adds a four-star class and its crisis class for its new Stewart's Resolve
# system. Real Space's whole copy of the game's 00_star_classes.txt lacks both, so
# each of the game's is_quaternary_star checks logs them as unknown at load.
_PLANET_KEY = re.compile(rb"\bkey\s*=\s*(\w+)")


def fix_quaternary_stars(layers: Layers) -> Made:
    """The game's four-star classes the playset lacks, unchanged, in a file of
    their own. Neither spawns on its own: one has spawn_odds 0, crisis classes
    have none. Only the game's Stewart's Resolve uses them: fix 48 adds it."""
    defined = layers.defined(STAR_CLASSES)
    missing = [name for name in QUATERNARY if name not in defined]
    if not missing:
        raise FixError("Every four-star class is in use now.")
    planets = layers.defined("common/planet_classes")
    bodies: list[bytes] = []
    for name in missing:
        data, entry = _game_entry(layers, STAR_CLASSES, name)
        body = data[entry.start : entry.end]
        unknown = sorted({k.decode() for k in _PLANET_KEY.findall(body)} - set(planets))
        if unknown:
            raise FixError(f"{name} names planet classes nothing defines: {', '.join(unknown)}.")
        bodies.append(_copy(layers, data, entry, body))
    text = b"# The game's 4.5.3 four-star classes, which Real Space's star classes lack\n"
    text += _joined(bodies)
    return {f"{STAR_CLASSES}/{TAIL}_quaternary_stars.txt": text}, [
        f"{name}, from the game" for name in missing
    ]


# 44. Starbase Extended's starbase trigger counts the game's arkships


TRIGGERS = "common/scripted_triggers"
STARBASE_COMPONENTS, ARKSHIPS = "ship_uses_starbase_components", "is_arkship_ship"
# ACoT's sizes in Starbase Extended's copy of the game's trigger, 21 since 1.3.7,
# each log at every one of the trigger's 61 uses without ACoT. 1.3.6 also named the
# game's tier-3 arkships, so they were offered the game's starbase combat computers,
# which lack every arkship action. 1.3.7 dropped them. The arkship check stays in
# case they come back.
_SHIP_SIZE = re.compile(rb"\bis_ship_size\s*=\s*(\w+)")


def fix_starbase_components(layers: Layers) -> Made:
    """Starbase Extended's ship_uses_starbase_components, with each line in its
    OR naming one of the game's arkships, or a ship size nothing defines, taken
    out, in a file that sorts last."""
    found = _last_definition(layers, TRIGGERS, STARBASE_COMPONENTS)
    if found is None or found[0] != STARBASE_EXTENDED:
        raise FixError(f"Starbase Extended's {STARBASE_COMPONENTS} isn't the one in use now.")
    _, data, entry = found
    game_data, game_entry = _game_entry(layers, TRIGGERS, ARKSHIPS)
    game_body = _COMMENT.sub(b"", game_data[game_entry.start : game_entry.end])
    arkships = set(_SHIP_SIZE.findall(game_body))
    if not arkships:
        raise FixError(f"The game's {ARKSHIPS} names no ship sizes now.")
    sizes = layers.defined("common/ship_sizes")
    edits: list[tuple[int, int, bytes]] = []
    notes: list[str] = []
    undefined: list[str] = []
    for line in children(data, _child(data, entry, b"OR")):
        name = data[line.value : line.end].strip()
        if line.key != b"is_ship_size":
            continue
        if name in arkships:
            notes.append(f"{name.decode()}, from the game, taken out")
        elif name.decode() not in sizes:
            undefined.append(name.decode())
        else:
            continue
        start, end = data.rfind(b"\n", 0, line.start) + 1, data.find(b"\n", line.end) + 1
        if data[start : line.start].strip() or data[line.end : end].strip():
            start, end = line.start, line.end  # not alone on its line
        edits.append((start, end, b""))
    if undefined:
        notes.append(f"{len(undefined)} sizes nothing defines taken out: {', '.join(undefined)}")
    if not edits:
        raise FixError(
            f"Starbase Extended's {STARBASE_COMPONENTS} names none of the game's arkships, "
            "and no size that nothing defines."
        )
    text = b"# Starbase Extended's trigger, without the game's arkships or undefined sizes\n"
    text += _copy(layers, data, entry, _mended(data, entry, edits))
    return {_last_file(layers, TRIGGERS, "starbase_components"): text}, notes


# 45. The game's Megacorp triggers, by the names 4.6 renamed


# 4.6 renamed these two scripted triggers, without a line in its notes. Real Space's
# Caravaneer home system and Diverse Rooms' prescripted empires still use the old ones.
RENAMED_TRIGGERS = {
    "has_megacorp": "has_megacorp_dlc",
    "has_not_megacorp": "has_not_megacorp_dlc",
}
MEGACORP_FOLDERS = ("common", "events", "prescripted_countries")
MEGACORP_MODS = {REAL_SPACE: "Real Space", DIVERSE_ROOMS: "Diverse Rooms"}


def _old_names_used(
    layers: Layers, old_names: Iterable[str], folders: Iterable[str]
) -> dict[str, set[str]]:
    """Each of `old_names` a mod's files in `folders` use, outside comments, to those mods."""
    names = rb"\b(" + b"|".join(re.escape(n.encode()) for n in old_names) + rb")\b"
    used: dict[str, set[str]] = {}
    for folder in folders:
        for layer, path in layers.ordered(folder):
            if layer == GAME:
                continue
            for found in re.findall(names, _COMMENT.sub(b"", layers.read(layer, path))):
                used.setdefault(found.decode(), set()).add(layer)
    return used


def fix_megacorp_triggers(layers: Layers) -> Made:
    """Each old name a mod still uses, as a scripted trigger that calls the
    game's new one. The game's names only, so no mod's work is shipped."""
    defined = layers.defined(TRIGGERS)
    used = _old_names_used(layers, RENAMED_TRIGGERS, MEGACORP_FOLDERS)
    blocks: list[str] = []
    notes: list[str] = []
    for old, new in RENAMED_TRIGGERS.items():
        if old not in used or old in defined:
            continue
        if new not in defined:
            raise FixError(f"{new} isn't defined any more.")
        blocks.append(f"{old} = {{\n\t{new} = yes\n}}\n")
        mods = sorted(MEGACORP_MODS.get(layer, layer) for layer in used[old])
        notes.append(f"{old} calls {new}, for {', '.join(mods)}")
    if not blocks:
        raise FixError("No mod uses a Megacorp trigger's old name now, or it's defined.")
    text = "# Names 4.6 renamed, which some mods still use.\n" + "\n".join(blocks)
    return {f"{TRIGGERS}/{TAIL}_megacorp.txt": text.encode()}, notes


# 46. Real Space's shader file predates 4.6's effects


SHADER = "gfx/FX/pdxmesh.shader"
# Real Space ships the game's 4.5 pdxmesh.shader whole, with its own effects at
# the end. 4.6's Unbidden ships and anchor stations use an effect it lacks, so
# they load with no model. A shader file replaces the game's as a whole file.
_EFFECT = re.compile(rb"^Effect[ \t]+(\w+)\s*\{", re.M)
_SHADER_NAME = re.compile(rb'\b(?:VertexShader|PixelShader)\s*=\s*"(\w+)"')
_MAIN_CODE = re.compile(rb"\bMainCode\s+(\w+)")
_INCLUDES = re.compile(rb"^Includes\s*=\s*\{([^}]*)\}", re.M)


def _effects(data: bytes) -> dict[bytes, tuple[int, int]]:
    """Each top-level Effect block in a shader file, by name, to where it starts and ends."""
    found: dict[bytes, tuple[int, int]] = {}
    for match in _EFFECT.finditer(data):
        depth, at = 0, match.end() - 1
        while at < len(data):
            depth += {ord("{"): 1, ord("}"): -1}.get(data[at], 0)
            at += 1
            if depth == 0:
                break
        if depth:
            raise FixError(f"Effect {match.group(1).decode()} has no end in {SHADER}.")
        found[match.group(1)] = (match.start(), at)
    return found


def _shader_code(layers: Layers, data: bytes) -> set[bytes]:
    """The MainCode names a shader file can use: its own, and its includes'."""
    names = set(_MAIN_CODE.findall(data))
    includes = _INCLUDES.search(data)
    for name in re.findall(rb'"([^"]+)"', includes.group(1) if includes else b""):
        path = f"gfx/FX/{name.decode()}"
        try:
            names.update(_MAIN_CODE.findall(layers.read(layers.winner(path), path)))
        except LayerError:
            raise FixError(f"{SHADER} includes {path}, which nothing has.") from None
    return names


def fix_shader_effects(layers: Layers) -> Made:
    """Real Space's whole shader file, with each of the game's effects it lacks
    added at its end, unchanged. Real Space's own effects stay."""
    _expect_winner(layers, SHADER, REAL_SPACE, "Real Space")
    data, game = layers.read(REAL_SPACE, SHADER), layers.read(GAME, SHADER)
    own, games = _effects(data), _effects(game)
    missing = [name for name in games if name not in own]
    if not missing:
        raise FixError("Real Space's shader file has every effect the game's has now.")
    code = _shader_code(layers, data)
    eol = b"\r\n" if b"\r\n" in data else b"\n"
    added: list[bytes] = []
    for name in missing:
        start, end = games[name]
        body = game[start:end]
        named = set(_SHADER_NAME.findall(_COMMENT.sub(b"", body)))
        unknown = sorted(n.decode() for n in named - code)
        if unknown:
            raise FixError(
                f"The game's {name.decode()} uses {', '.join(unknown)}, "
                "which Real Space's file lacks."
            )
        added.append(body.replace(b"\r\n", b"\n").replace(b"\n", eol))
    comment = b"# The game's effects Real Space's copy lacks, added by the Cold Steel Mix patch"
    text = data.rstrip() + eol + eol + comment + eol + (eol + eol).join(added) + eol
    names = ", ".join(sorted(n.decode() for n in missing))
    return {SHADER: text}, [f"{len(missing)} of the game's effects added: {names}"]


# 47. Real Space's Scion Fallen Empires predate 4.6's Absolute ethics


# With Willpower, 4.6 gives each Scion origin's Fallen Empire an Absolute ethic,
# in an `if` at the start of its create_country effect. Real Space ships whole
# copies of the game's federations_initializers.txt from before 4.6. When a
# system is defined twice, the game keeps the first and rejects every system
# after the second copy in its file, so the fix replaces Real Space's file.
SHIFT_ETHIC = b"shift_ethic"


def _descendants(data: bytes, entry: Entry, key: bytes) -> list[Entry]:
    """Every block called `key` anywhere inside `entry`, outermost first."""
    found: list[Entry] = []
    for child in children(data, entry):
        if not child.block:
            continue
        if child.key == key:
            found.append(child)
        found.extend(_descendants(data, child, key))
    return found


def _country_flags(data: bytes, effect: Entry) -> set[bytes]:
    return {
        data[c.value : c.end].strip()
        for c in children(data, effect)
        if c.key == b"set_country_flag" and not c.block
    }


def _line_indent(data: bytes, at: int) -> bytes:
    return data[data.rfind(b"\n", 0, at) + 1 : at]


def _ethic_shifts(data: bytes, entry: Entry) -> list[tuple[set[bytes], bytes]]:
    """Each create_country effect in a game system that shifts an ethic: its
    country flags, and its `if` blocks with shift_ethic, one line each, indent
    taken off after the first line."""
    found: list[tuple[set[bytes], bytes]] = []
    for country in _descendants(data, entry, b"create_country"):
        for effect in (c for c in children(data, country) if c.key == b"effect" and c.block):
            shifts = [
                c
                for c in children(data, effect)
                if c.key == b"if" and c.block and SHIFT_ETHIC in data[c.start : c.end]
            ]
            if not shifts:
                continue
            lines: list[bytes] = []
            for shift in shifts:
                indent = _line_indent(data, shift.start)
                text = data[shift.start : shift.end].replace(b"\r\n", b"\n")
                lines.extend(line.removeprefix(indent) for line in text.split(b"\n"))
            found.append((_country_flags(data, effect), b"\n".join(lines)))
    return found


def fix_scion_ethics(layers: Layers) -> Made:
    """Each Real Space file holding a game system whose Fallen Empire gets an
    ethic shift, whole at its own path, with the game's `if` added at the start
    of the matching country's effect. A copy of a system in another file would
    make the game reject every system after Real Space's copy in its file."""
    defined = layers.defined(INITIALIZERS)
    edits: dict[str, list[tuple[int, int, bytes]]] = {}  # Real Space's file -> its edits
    notes: list[str] = []
    for path in layers.paths(GAME, INITIALIZERS):
        game = layers.read(GAME, path)
        for entry in scan(game):
            if not entry.block or SHIFT_ETHIC not in game[entry.start : entry.end]:
                continue
            name = entry.key.decode()
            layer, rs_path = defined.get(name, ("", ""))
            if layer != REAL_SPACE or layers.winner(rs_path) != REAL_SPACE:
                continue
            data = layers.read(REAL_SPACE, rs_path)
            rs = next(e for e in scan(data) if e.key == entry.key and e.block)
            eol = b"\r\n" if b"\r\n" in data else b"\n"
            found = 0
            for flags, shift in _ethic_shifts(game, entry):
                for country in _descendants(data, rs, b"create_country"):
                    effect = next(
                        (c for c in children(data, country) if c.key == b"effect" and c.block), None
                    )
                    if effect is None or not flags & _country_flags(data, effect):
                        continue
                    if SHIFT_ETHIC in data[effect.start : effect.end]:
                        continue
                    first = children(data, effect)[0]  # it has set_country_flag at least
                    indent = _line_indent(data, first.start)
                    text = shift.replace(b"\n", eol + indent)
                    edits.setdefault(rs_path, []).append(
                        (first.start, first.start, text + eol + indent)
                    )
                    found += 1
            if found:
                notes.append(f"{name}: the game's ethic shift added")
    if not edits:
        raise FixError("No system Real Space wins lacks one of the game's ethic shifts now.")
    files = {path: _edit(layers.read(REAL_SPACE, path), found) for path, found in edits.items()}
    return files, [*notes, *(f"Real Space's {path}, whole" for path in files)]


# 48. Stewart's Resolve, 4.5.3's four-star system, which Real Space's files lack


STEWARTS_RESOLVE = "stewarts_resolve_system"
TRINARY = "is_trinary"
# Real Space ships a whole copy of the game's special_system_initializers.txt from
# before 4.5.3, so the system never spawns. Fix 43 gives it its star class. Its
# star sizes and orbits are within those Real Space's own trinary systems use.
# Real Space's Dyson sphere and ring world block multiple-star systems with its
# own is_trinary, which counts three stars at most. Its Dyson swarm checks the
# game's is_trinary_star, which is left alone: the game's other uses rely on it.
_SYSTEM_PLANET = re.compile(rb"\bclass\s*=\s*\"?(pc_\w+)")
_DEPOSIT = re.compile(rb"\badd_deposit\s*=\s*(\w+)")


def _trinary_quaternary(layers: Layers) -> tuple[dict[str, bytes], str]:
    """Real Space's is_trinary, with the game's four-star check added, in a file
    that sorts last: scripted triggers go to the last file by name."""
    found = _last_definition(layers, TRIGGERS, TRINARY)
    if found is None or found[0] != REAL_SPACE:
        return {}, f"Real Space's {TRINARY} isn't the one in use now. Skipped."
    _, data, entry = found
    if b"is_quaternary_star" in data[entry.start : entry.end]:
        return {}, f"Real Space's {TRINARY} counts four stars now. Skipped."
    if "is_quaternary_star" not in layers.defined(TRIGGERS):
        raise FixError("Nothing defines is_quaternary_star now.")
    edit = _append_lines(data, _child(data, entry, b"OR"), ["is_quaternary_star = yes"])
    text = b"# Real Space's trigger, which also counts the game's four-star systems\n"
    text += _copy(layers, data, entry, _mended(data, entry, [edit]))
    return {
        _last_file(layers, TRIGGERS, "trinary"): text
    }, f"Real Space's {TRINARY} counts four stars"


def fix_stewarts_resolve(layers: Layers) -> Made:
    """The game's system, unchanged, in a file of its own. Its star class is
    the playset's, or the game's that fix 43 adds."""
    if STEWARTS_RESOLVE in layers.defined(INITIALIZERS):
        raise FixError(f"{STEWARTS_RESOLVE} is in use now.")
    data, entry = _game_entry(layers, INITIALIZERS, STEWARTS_RESOLVE)
    body = data[entry.start : entry.end]
    star = (value_of(data, entry, b"class") or b"").strip(b'"').decode()
    if star not in layers.defined(STAR_CLASSES) and star not in QUATERNARY:
        raise FixError(
            f"{STEWARTS_RESOLVE}'s star class {star} isn't defined, nor added by fix 43."
        )
    for folder, names in (
        ("common/planet_classes", _SYSTEM_PLANET.findall(body)),
        ("common/deposits", _DEPOSIT.findall(body)),
    ):
        unknown = sorted({n.decode() for n in names} - set(layers.defined(folder)))
        if unknown:
            raise FixError(f"{STEWARTS_RESOLVE} names {', '.join(unknown)}, which nothing defines.")
    text = b"# The game's 4.5.3 Stewart's Resolve, which Real Space's systems lack\n"
    text += _copy(layers, data, entry, body)
    files = {f"{INITIALIZERS}/{TAIL}_stewarts_resolve.txt": text}
    trinary, note = _trinary_quaternary(layers)
    return files | trinary, [f"{STEWARTS_RESOLVE}, from the game", note]


# 49. Real Space's Dyson Swarm lists Dyson Sphere systems


DYSON_SWARM, SWARM_FILTER = "dyson_swarm_1", b"tooltip_system_filter"
# 4.6.1: "Systems with Dyson Sphere are no longer listed in the potential systems to
# build Dyson Swarms in." Real Space's copy of the game's whole file, from 4.5.2,
# lacks this line in its filter. Its own star checks stay.
SWARM_FILTER_LINES = (b"system_has_dyson_sphere",)


def fix_dyson_swarm_filter(layers: Layers) -> Made:
    """Real Space's first Dyson Swarm, in a file that sorts last, with each of
    SWARM_FILTER_LINES its tooltip filter lacks, from the game's filter."""
    found = _last_definition(layers, MEGASTRUCTURES, DYSON_SWARM)
    if found is None or found[0] != REAL_SPACE:
        raise FixError(f"{DYSON_SWARM} doesn't come from Real Space now.")
    _, data, entry = found
    game_data, game_entry = _game_entry(layers, MEGASTRUCTURES, DYSON_SWARM)
    game_filter = _child(game_data, game_entry, SWARM_FILTER)
    edits, names = _lacked_blocks(
        data, _child(data, entry, SWARM_FILTER), game_data, game_filter, SWARM_FILTER_LINES, b"\n"
    )
    if not edits:
        raise FixError(
            f"Real Space's {DYSON_SWARM} filter has the game's "
            f"{', '.join(k.decode() for k in SWARM_FILTER_LINES)}, or the game's lacks it, now."
        )
    text = b"# Real Space's Dyson Swarm, which lists no Dyson Sphere system, as in 4.6.1\n"
    text += _copy(layers, data, entry, _mended(data, entry, edits))
    return {_last_file(layers, MEGASTRUCTURES, "dyson_swarm"): text}, [
        f"{DYSON_SWARM}, from Real Space: its {SWARM_FILTER.decode()} gets the game's "
        f"{', '.join(names)}"
    ]


# 50. More Events Mod's Surveyor probe gives pirates the game's first-contact story


SURVEYOR_CONTACT = "mem_surveyor.3"  # on_first_contact with its probe. Fires story.7
# The game fires its story.7 from action.635 only for a normal empire. Each of its
# options needs an ethic or a civic, so a pirate who meets the probe gets none, and
# the game logs "has no valid options". Only the call is wrapped: the event's flag
# also lets the probe contact other country types later, as More Events Mod chose.
FIRST_CONTACT_STORY = b"story.7"
NORMAL_COUNTRY = b"is_country_type = default"


def fix_surveyor_contact(layers: Layers) -> Made:
    """A copy of the event, in a file that sorts first, whose call to the game's
    first-contact story is wrapped in an `if` for normal empires, as the game's
    own call is."""
    data, entry = _event_entry(layers, SURVEYOR_CONTACT)
    calls = [
        c
        for c in _descendants(data, entry, b"country_event")
        if value_of(data, c, b"id") == FIRST_CONTACT_STORY
    ]
    if not calls:
        raise FixError(f"{SURVEYOR_CONTACT} doesn't fire {FIRST_CONTACT_STORY.decode()} now.")
    trigger = next((c for c in children(data, entry) if c.key == b"trigger" and c.block), None)
    if trigger and any(c.key == b"is_country_type" for c in children(data, trigger)):
        raise FixError(f"{SURVEYOR_CONTACT} starts only for one country type now.")
    edits: list[tuple[int, int, bytes]] = []
    for call in calls:
        before = _COMMENT.sub(b"", data[entry.start : call.start])
        if b"is_country_type" in before.rpartition(b"option")[2]:
            continue  # already checked in its option
        indent = _line_indent(data, call.start)
        opening = b"if = {\n" + indent + b"\tlimit = { " + NORMAL_COUNTRY + b" }\n" + indent + b"\t"
        call_text = data[call.start : call.end].replace(b"\n", b"\n\t")
        edits.append((call.start, call.end, opening + call_text + b"\n" + indent + b"}"))
    if not edits:
        story = FIRST_CONTACT_STORY.decode()
        raise FixError(f"{SURVEYOR_CONTACT} fires {story} only for one country type now.")
    namespace = SURVEYOR_CONTACT.rpartition(".")[0]
    body = _copy(layers, data, entry, _mended(data, entry, edits))
    note = f"{SURVEYOR_CONTACT}: fires {FIRST_CONTACT_STORY.decode()} only for normal empires"
    text = f"namespace = {namespace}\n\n".encode() + body
    return {_first_file(layers, "events", "surveyor"): text}, [note]


# 51. The game's Racket species effect, by the name 4.6.2 renamed


EFFECTS = "common/scripted_effects"
# 4.6.2 split create_ratling_species_effect into a Ketling effect and
# create_racket_species_effect, and the game's own Caravaneer system calls the new
# name where it called the old. Real Space's whole copy of that file still calls the
# old one, which nothing defines now, so the Racket fleet gets no species.
RENAMED_EFFECTS = {"create_ratling_species_effect": "create_racket_species_effect"}
RENAMED_EFFECT_FOLDERS = ("common", "events")
RACKET_MODS = {REAL_SPACE: "Real Space"}


def fix_racket_species(layers: Layers) -> Made:
    """Each old effect name a mod still uses, as a scripted effect that calls
    the game's new one, as fix 45 does for triggers. The game's names only."""
    defined = layers.defined(EFFECTS)
    used = _old_names_used(layers, RENAMED_EFFECTS, RENAMED_EFFECT_FOLDERS)
    blocks: list[str] = []
    notes: list[str] = []
    for old, new in RENAMED_EFFECTS.items():
        if old not in used or old in defined:
            continue
        if new not in defined:
            raise FixError(f"{new} isn't defined any more.")
        blocks.append(f"{old} = {{\n\t{new} = yes\n}}\n")
        mods = sorted(RACKET_MODS.get(layer, layer) for layer in used[old])
        notes.append(f"{old} calls {new}, for {', '.join(mods)}")
    if not blocks:
        raise FixError("No mod uses an effect's name from before 4.6.2 now, or it's defined.")
    text = "# Effect names 4.6.2 renamed, which some mods still use.\n" + "\n".join(blocks)
    return {f"{EFFECTS}/{TAIL}_racket.txt": text.encode()}, notes


# 52. More Arcologies' hive and machine city districts lack 4.6.2's gestalt housing


DISTRICTS = "common/districts"
URBAN_DISTRICTS = "common/districts/00_urban_districts.txt"
# 4.6.2: "The housing techline now grants the appropriate (300 instead of 200) amount
# of housing for gestalt empires." It raised tech_housing_2's bonus on the hive and
# machine city districts. More Arcologies ships the game's whole file from 4.6.1,
# with its own names added to district_city only, so its other copies keep the old
# housing. A district it changes beyond the housing is left to it.
_HOUSING_TECH = re.compile(rb"\bhas_technology\s*=\s*\"?(tech_housing_\w+)")


def _housing_blocks(data: bytes, entry: Entry) -> dict[bytes, Entry]:
    """Each triggered_planet_modifier in `entry` whose potential checks one
    housing tech, by that tech."""
    found: dict[bytes, Entry] = {}
    for child in children(data, entry):
        if child.key != b"triggered_planet_modifier" or not child.block:
            continue
        potential = next(
            (c for c in children(data, child) if c.key == b"potential" and c.block), None
        )
        if potential is None:
            continue
        techs = _HOUSING_TECH.findall(_COMMENT.sub(b"", data[potential.start : potential.end]))
        if len(techs) == 1:
            found[techs[0]] = child
    return found


def _plain(text: bytes) -> bytes:
    """`text` without comments, its words joined by single spaces."""
    return b" ".join(_COMMENT.sub(b"", text).split())


def fix_gestalt_housing(layers: Layers) -> Made:
    """The game's copy of each urban district whose More Arcologies copy differs
    from it only in a housing tech bonus, in a file that sorts last: districts go
    to the last definition."""
    if URBAN_DISTRICTS not in layers.paths(GAME, DISTRICTS):
        raise FixError(f"The game has no {URBAN_DISTRICTS} any more.")
    game_data = layers.read(GAME, URBAN_DISTRICTS)
    copies: list[bytes] = []
    notes: list[str] = []
    left: list[str] = []
    for game_entry in scan(game_data):
        game_blocks = _housing_blocks(game_data, game_entry) if game_entry.block else {}
        found = _last_definition(layers, DISTRICTS, game_entry.key.decode())
        if not game_blocks or found is None or found[0] != MORE_ARCOLOGIES:
            continue
        _, data, entry = found
        name = game_entry.key.decode()
        blocks = _housing_blocks(data, entry)
        lagging = sorted(
            tech
            for tech, block in blocks.items()
            if tech in game_blocks
            and _plain(data[block.start : block.end])
            != _plain(game_data[game_blocks[tech].start : game_blocks[tech].end])
        )
        if not lagging:
            continue
        edits = [
            (
                blocks[t].start,
                blocks[t].end,
                game_data[game_blocks[t].start : game_blocks[t].end],
            )
            for t in lagging
        ]
        game_text = game_data[game_entry.start : game_entry.end]
        if _plain(_mended(data, entry, edits)) != _plain(game_text):
            left.append(name)  # More Arcologies changes more than the housing
            continue
        copies.append(_copy(layers, game_data, game_entry, game_text))
        techs = ", ".join(t.decode() for t in lagging)
        notes.append(f"{name}, from the game: More Arcologies' lacks its {techs} housing")
    if not copies:
        raise FixError(
            "More Arcologies' urban districts have the game's housing, or change more than it, now."
        )
    notes += [f"{name} left to More Arcologies: it changes more than the housing" for name in left]
    text = b"# The game's urban districts, with 4.6.2's gestalt housing\n" + _joined(copies)
    return {_last_file(layers, DISTRICTS, "gestalt_housing"): text}, notes


# 54. More Events Mod's War Zone rift gives four of its rewards to the rift


RIFT_EVENT = b"astral_rift_event"
_REWARD = re.compile(rb"astral_thread_\w+_reward")
# The game's astral_thread_*_reward effects give a country astral threads. A rift
# event's `after` block runs in the rift's scope, so the game's own rift events
# call them inside `explorer = { }`, the country exploring it. Four of More Events
# Mod's War Zone events call one straight in `after`, where it does nothing. 4.6.2
# logs each call at game start.


def fix_rift_rewards(layers: Layers) -> Made:
    """A copy of each More Events Mod rift event whose `after` block calls an
    astral thread reward in the rift's scope, in a file that sorts first, with
    the call moved into `explorer = { }`, as the game's own rift events do."""
    wanted: list[str] = []
    for path in layers.paths(MORE_EVENTS, "events"):
        data = layers.read(MORE_EVENTS, path)
        if b"astral_thread_" in data:
            wanted += [
                (value_of(data, e, b"id") or b"").decode()
                for e in scan(data)
                if e.key == RIFT_EVENT and e.block and _rift_rewards(data, e)
            ]
    copies: list[bytes] = []
    namespaces: list[str] = []
    notes: list[str] = []
    for event_id in dict.fromkeys(wanted):
        try:
            data, entry = _event_entry(layers, event_id)
        except FixError as why:
            notes.append(f"{why} Skipped.")
            continue
        edits: list[tuple[int, int, bytes]] = []
        for call in _rift_rewards(data, entry):
            indent = _line_indent(data, call.start)
            moved = b"explorer = {\n" + indent + b"\t" + data[call.start : call.end]
            edits.append((call.start, call.end, moved + b"\n" + indent + b"}"))
        if not edits:
            continue
        copies.append(_copy(layers, data, entry, _mended(data, entry, edits)))
        namespaces.append(event_id.rpartition(".")[0])
        rewards = ", ".join(sorted({c.key.decode() for c in _rift_rewards(data, entry)}))
        notes.append(f"{event_id}: {rewards} goes to the explorer")
    if not copies:
        raise FixError("No More Events Mod rift event gives a reward to the rift itself now.")
    top = "".join(f"namespace = {n}\n" for n in dict.fromkeys(namespaces))
    text = f"{top}\n".encode() + _joined(copies)
    return {_first_file(layers, "events", "rift_rewards"): text}, notes


def _rift_rewards(data: bytes, entry: Entry) -> list[Entry]:
    """The astral thread rewards `entry`'s `after` blocks call in the rift's scope."""
    return [
        call
        for after in children(data, entry)
        if after.key == b"after" and after.block
        for call in children(data, after)
        if _REWARD.fullmatch(call.key)
    ]


# The playset's problems the patch leaves to the mods' authors, for the Workshop
# page. Each is a mod's own bug, too big to copy or soon to be fixed upstream.
# Drop a line once its mod has fixed it.
LEFT_TO_AUTHORS: tuple[str, ...] = ()


# The headings the Workshop page lists the fixes under, in order, by fix number.
# A fix in none of them is listed last, under "Other".
FIX_GROUPS: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("Species and traits", (18, 19, 27, 42)),
    ("Planets and buildings", (37, 41, 52)),
    ("Events and stories", (6, 11, 12, 26, 38, 40, 50, 54)),
    ("Galaxy and systems", (5, 28, 43, 45, 47, 48, 49, 51)),
    ("Ships and starbases", (2, 3, 16, 29, 30, 31, 32, 33, 34, 44)),
    ("Graphics and camera", (1, 4, 46)),
    ("Text and translations", (7, 10, 25, 36)),
)


# Mods a fix's written files need loaded before the patch, beyond those it patches:
# fix 30 ships UI Overhaul Dynamic's window. They join the patch's dependencies.
NEEDS: dict[int, tuple[str, ...]] = {30: (UI_OVERHAUL,)}


# Each fix: its row in the report, what it does for the player (shown on the Workshop
# page), how it's made, and the mods it patches.
FIXES: tuple[tuple[int, str, Callable[[Layers], Made], tuple[str, ...]], ...] = (
    (
        1,
        (
            "Newer-style Dyson spheres, quantum catapults, Starlit systems, Voidspawn storms, "
            "and the Inquisitor style's ring worlds and city planet, have models again, at "
            "System Scale's size"
        ),
        fix_system_scale_assets,
        (SYSTEM_SCALE,),
    ),
    (
        2,
        "The Starlit Starbase design gets 12 of its 13 guns in Starbase Extended's citadel",
        fix_starlit_slots,
        (STARBASE_EXTENDED,),
    ),
    (
        3,
        "Two Starbase Extended starbase sizes get their build-block radius and formation priority",
        fix_nsc_variables,
        (STARBASE_EXTENDED,),
    ),
    (
        4,
        "The system view uses System Scale's own 8 zoom steps, in place of Cinematic Camera's "
        "13: planet sizes match them again, and entering a system no longer breaks the view",
        fix_planet_scales,
        (SYSTEM_SCALE, CINEMATIC_CAMERA),
    ),
    (
        5,
        (
            "Sol starts from Planetary Diversity and More Events Mod get their neighbour "
            "systems with Real Space"
        ),
        fix_sol_neighbours,
        (REAL_SPACE, PLANETARY_DIVERSITY, MORE_EVENTS),
    ),
    (
        6,
        "A More Events Mod anomaly recognises Planetary Diversity's ocean worlds again",
        fix_pd_trigger,
        (PLANETARY_DIVERSITY, MORE_EVENTS),
    ),
    (
        7,
        "Missing names and tooltips",
        fix_text,
        (REAL_SPACE, SHIPS_IN_SCALING, STARBASE_EXTENDED),
    ),
    (
        10,
        "Planetary Diversity's bureaucrat unity bonus and necro world tooltips name the jobs again",
        fix_pd_bureaucrats,
        (PLANETARY_DIVERSITY, ASCENSION_WORLDS),
    ),
    (
        11,
        "More Events Mod's Ziaskehorn dig site is made when it's discovered",
        fix_ziaskehorn,
        (MORE_EVENTS,),
    ),
    (
        12,
        "More Events Mod's glacier AI leader with Iron Fist keeps the trait, as a commander",
        fix_glacier_leader,
        (MORE_EVENTS,),
    ),
    (
        16,
        "Space fauna's Large Mega Bombard gets its 4.5.2 range, at Ships in Scaling's scale",
        fix_mutation_ranges,
        (SHIPS_IN_SCALING,),
    ),
    (
        18,
        (
            "Unemployment Benefits and the Shroud-Warped leader's psionic unity count once per "
            "pop again, not once per species trait, as in 4.5.2"
        ),
        fix_trait_categories,
        (PLANETARY_DIVERSITY, ASCENSION_WORLDS, MORE_EVENTS),
    ),
    (
        19,
        (
            "Lithoid Budding gets its full bonus on a Massive Crater and, with Ascension Worlds, "
            "consecrated worlds and worlds being detoxified can't be terraformed, as in 4.5.2"
        ),
        fix_ascension_worlds,
        (PLANETARY_DIVERSITY, ASCENSION_WORLDS),
    ),
    (
        25,
        (
            "Planetary Diversity's, Ascension Worlds' and More Arcologies' translations: broken "
            "lines are mended, so the game reads them"
        ),
        fix_broken_text,
        (PLANETARY_DIVERSITY, ASCENSION_WORLDS, MORE_ARCOLOGIES),
    ),
    (
        26,
        (
            "More Events Mod's Under the Blanket story gives its leader their trait: it no "
            "longer picks an autocracy's ruler or heir, and Fallen Empires don't start it"
        ),
        fix_under_blanket,
        (MORE_EVENTS,),
    ),
    (
        27,
        (
            "The AI values the Aquatic trait for species with Wet Climate Mods, as in 4.5.2, "
            "with Planetary Diversity's Aquatic trait"
        ),
        fix_aquatic,
        (PLANETARY_DIVERSITY,),
    ),
    (
        28,
        (
            "Nomadic empires can build a Hyper Relay at their own waystation before surveying "
            "the whole system, as in 4.5.2, with Smarter Hyper Relays"
        ),
        fix_hyper_relay,
        (SHRIMPAI,),
    ),
    (
        29,
        (
            "Starbase Extended's Asteroid Mining, Space Foundry and Space Factory get their "
            "bonuses from Mining Experts and Chain Manufacturing"
        ),
        fix_sbx_bonus_buildings,
        (STARBASE_EXTENDED,),
    ),
    (
        30,
        (
            "Starbase Extended's starbase window is UI Overhaul Dynamic's 4.5 window again, "
            "with room for every slot, and Upgrade away from Dismantle"
        ),
        fix_starbase_view,
        (STARBASE_EXTENDED,),
    ),
    (
        31,
        (
            "Starbases explode, light up and sound as in 4.5 with Starbase Extended, and every "
            "starbase model has the attach points its sections need"
        ),
        fix_starbase_models,
        (STARBASE_EXTENDED,),
    ),
    (
        32,
        (
            "Starbase Extended's modules and buildings keep all their conditions, its buildings "
            "work at arkships, and its orbital ring hangar bay has 4.5's hangars and bio-ship "
            "upkeep"
        ),
        fix_sbx_checks,
        (STARBASE_EXTENDED,),
    ),
    (
        33,
        "Starbase Extended's orbital ring shield and armour modules have a section",
        fix_ring_sections,
        (STARBASE_EXTENDED,),
    ),
    (
        34,
        (
            "Starbase Extended's starbase sizes count, and show on the map, as 4.5's do. "
            "Its Stronghold and HQ as the Citadel"
        ),
        fix_starbase_sizes,
        (STARBASE_EXTENDED,),
    ),
    (
        36,
        (
            "More Events Mod's specimens in the Grand Archive say where they were found, "
            "in place of a blank planet name"
        ),
        fix_specimen_places,
        (MORE_EVENTS,),
    ),
    (
        37,
        (
            "The Archaeostudies Faculty gets its Relic World bonuses on More Arcologies' "
            "Archeotech Preserve planets, with Stellar AI"
        ),
        fix_faculty,
        (STELLAR_AI, MORE_ARCOLOGIES),
    ),
    (
        38,
        (
            "More Events Mod's Ancestors' Grudge gives a relic's leader their trait: it no "
            "longer picks a gestalt's councilor or an autocracy's heir"
        ),
        fix_grudge_picks,
        (MORE_EVENTS,),
    ),
    (
        40,
        (
            "More Events Mod's Astral Tales no longer offers an autocracy's ruler a chance "
            "of Substance Abuser that the game won't give them"
        ),
        fix_astral_ruler,
        (MORE_EVENTS,),
    ),
    (
        41,
        ("Gaia Seeders keep Planetary Diversity's gaia worlds and Stellar AI's exotic gas guard"),
        fix_gaia_seeders,
        (PLANETARY_DIVERSITY, STELLAR_AI),
    ),
    (
        42,
        (
            "Volcanic Climate Mods adapts cybernetic species to Planetary Diversity's ash and "
            "magma worlds too, as its other Climate Mods cover its worlds of their climates"
        ),
        fix_volcanic_climate_mods,
        (PLANETARY_DIVERSITY,),
    ),
    (
        43,
        (
            "4.5.3's four-star star classes exist with Real Space, so the game's checks for "
            "them no longer log errors"
        ),
        fix_quaternary_stars,
        (REAL_SPACE,),
    ),
    (
        44,
        ("Starbase Extended's ACoT ship sizes no longer log errors without ACoT"),
        fix_starbase_components,
        (STARBASE_EXTENDED,),
    ),
    (
        45,
        (
            "The Caravaneers' home system can spawn again with Real Space, and Diverse Rooms' "
            "prescripted empires are offered as they should be: both check for Megacorp by its "
            "name before 4.6"
        ),
        fix_megacorp_triggers,
        (REAL_SPACE, DIVERSE_ROOMS),
    ),
    (
        46,
        (
            "The Unbidden's ships and anchor stations have models again with Real Space: its "
            "shader file gets 4.6's effects"
        ),
        fix_shader_effects,
        (REAL_SPACE,),
    ),
    (
        47,
        "Real Space's two Scion Fallen Empires get their Absolute ethic with Willpower, as in 4.6",
        fix_scion_ethics,
        (REAL_SPACE,),
    ),
    (
        48,
        (
            "4.5.3's Stewart's Resolve, a four-star system, can spawn with Real Space, and Real "
            "Space's Dyson spheres and ring worlds can't be built there, as in the game"
        ),
        fix_stewarts_resolve,
        (REAL_SPACE,),
    ),
    (
        49,
        "Real Space's Dyson Swarm no longer lists systems with a Dyson Sphere as places to "
        "build one, as in 4.6.1",
        fix_dyson_swarm_filter,
        (REAL_SPACE,),
    ),
    (
        50,
        "More Events Mod's Surveyor probe no longer starts the game's first-contact story for "
        "pirates, who have no option to pick in it",
        fix_surveyor_contact,
        (MORE_EVENTS,),
    ),
    (
        51,
        "The Caravaneers' third fleet, the Racket, gets its species with Real Space, which "
        "calls the game's species effect by its name before 4.6.2",
        fix_racket_species,
        (REAL_SPACE,),
    ),
    (
        52,
        "Hive and machine city districts get 4.6.2's housing from the housing techs with More "
        "Arcologies: 300 for gestalt empires, not 200",
        fix_gestalt_housing,
        (MORE_ARCOLOGIES,),
    ),
    (
        54,
        "More Events Mod's War Zone astral rift gives all its astral thread rewards: four of its "
        "steps gave them to the rift, not to the empire exploring it",
        fix_rift_rewards,
        (MORE_EVENTS,),
    ),
)
